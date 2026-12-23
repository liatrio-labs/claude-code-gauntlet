"""Forge targets, URL policies and semantic review requests."""

from __future__ import annotations

import json
import os
import re
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from ipaddress import IPv6Address
from typing import ClassVar, Literal, Protocol
from urllib.parse import urlsplit

from gauntlet import proc
from gauntlet.jsjson import JS_MAX_SAFE_INTEGER

Platform = Literal["github", "gitlab"]
PullState = Literal["open", "closed", "merged"]


@dataclass(frozen=True, slots=True)
class ReviewTarget:
    owner: str
    repo: str
    number: int | str
    web_origin: str | None = field(default=None, compare=False)


@dataclass(frozen=True, slots=True)
class Remote:
    hostname: str | None
    path: str
    scheme: str | None


@dataclass(frozen=True, slots=True)
class RepoSlug:
    owner: str
    repo: str


@dataclass(frozen=True, slots=True)
class ParsedPrUrl:
    owner: str
    repo: str
    number: int
    web_origin: str


@dataclass(frozen=True, slots=True)
class PullView:
    """One PR/MR as either forge reports it. A field the response lacks, or holds in
    the wrong type, is None, and the caller that needs it refuses. Only GitLab counts
    changes, and an explicitly empty description is an empty string."""

    state: PullState | None
    draft: bool | None
    url: str | None
    head_sha: str | None
    title: str | None
    body: str | None
    changes_count: str | None
    base_branch: str | None = None


@dataclass(frozen=True, slots=True)
class PlatformDetection:
    platform: Platform | None
    host: str | None


@dataclass(frozen=True, slots=True)
class JsonFetch:
    payload: object
    error: str | None


@dataclass(frozen=True, slots=True)
class Poster:
    login: str | None
    error: str | None


@dataclass(frozen=True, slots=True)
class PullRefs:
    head: str
    base: str


@dataclass(frozen=True, slots=True)
class PostRequest:
    platform: Platform
    endpoint: str
    method: Literal["POST", "PUT"]
    headers: tuple[str, ...]
    payload: Mapping[str, object]


@dataclass(frozen=True, slots=True)
class PostResult:
    response: object
    error: str | None
    warning: str | None


class Forge(Protocol):
    @property
    def platform(self) -> Platform: ...

    def poster(self) -> Poster: ...
    def ensure_available(self) -> None: ...
    def diff(self, target: ReviewTarget) -> tuple[str, str, int]: ...
    def review_entries(self, target: ReviewTarget) -> JsonFetch: ...
    def submit(self, request: PostRequest) -> PostResult: ...


_DNS_LABEL_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
_SSH_HOST_PATTERN = r"(?:[A-Za-z0-9.-]+|\[[0-9A-Fa-f:.]+\])"
_SSH_URL_RE = re.compile(
    rf"ssh://(?P<authority>(?:[A-Za-z0-9._-]+@)?{_SSH_HOST_PATTERN}(?::[0-9]+)?)"
    r"(?:/(?P<path>[A-Za-z0-9._~+/-]*))?"
)
_SCP_REMOTE_RE = re.compile(
    rf"(?P<authority>(?:[A-Za-z0-9._-]+@)?{_SSH_HOST_PATTERN}):"
    r"(?P<path>[A-Za-z0-9._~+/-]*)"
)
_FETCH_TIMEOUT_SECONDS = 30
_LIST_TIMEOUT_SECONDS = 180
_SCP_PATH_RE = re.compile(r"[^@/]+@[^:/]+:(.+)$")
_URL_PATH_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*://(?:[^@/]+@)?[^/]+/(.+)$")
_PR_PATHS = {
    "github": re.compile(r"^/([^/]+)/([^/]+)/pull/([1-9][0-9]*)/?$"),
    "gitlab": re.compile(r"^/(.+)/([^/]+)/-/merge_requests/([1-9][0-9]*)/?$"),
}


def _remote_hostname(authority: str) -> str | None:
    # urlsplit discards tabs/newlines, so inspect the original web authority first.
    if any(ord(char) < 32 or char.isspace() for char in authority):
        return None
    host_port = authority.rsplit("@", 1)[-1]
    try:
        parsed = urlsplit(f"ssh://{authority}")
        hostname = parsed.hostname
        port = parsed.port
        if not hostname:
            return None
        _validated_host(host_port, hostname, port)
        if host_port.startswith("["):
            # Python 3.10 urlsplit accepts arbitrary bracketed text;
            # validate the IPv6 literal ourselves.
            IPv6Address(hostname)
    except ValueError:
        return None
    host_text = (
        host_port[1 : host_port.find("]")]
        if host_port.startswith("[")
        else host_port.partition(":")[0]
    )
    if not host_text.isascii() or host_text.lower() != hostname:
        return None
    return hostname.lower()


def _normalize_remote_path(path: str) -> str:
    # Never strip to empty: "/" and ".git" stay as written.
    if path.endswith("/") and len(path) > 1:
        path = path[:-1]
    if path.endswith(".git") and len(path) > 4:
        path = path[:-4]
    return path


def parse_remote(url: str) -> Remote | None:
    match = _SCP_PATH_RE.match(url) or _URL_PATH_RE.match(url)
    path = _normalize_remote_path(match.group(1)) if match else ""
    unknown = Remote(None, path, None) if path else None
    # Git scans the remainder for "@[" and percent-decodes ssh:// URLs, so a prefix
    # match would trust a host git does not use.
    ssh_match = _SSH_URL_RE.fullmatch(url)
    scp_match = _SCP_REMOTE_RE.fullmatch(url) if "://" not in url else None
    recognized = ssh_match or scp_match
    if recognized is not None:
        # A drive path stays local even if its suffix resembles SCP syntax.
        if not ssh_match and re.match(r"^[A-Za-z]:", url):
            return unknown
        authority = recognized.group("authority")
        path = _normalize_remote_path(recognized.group("path") or "")
        return Remote(_remote_hostname(authority), path, "ssh" if ssh_match else None)
    if "://" in url:
        scheme, tail = url.split("://", 1)
        is_web = scheme in {"http", "https"}
        is_ssh = scheme.lower() == "ssh"
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9+.-]*", scheme) or is_ssh:
            return unknown
        delimiter = r"[/?#]" if is_web else r"/"
        authority = re.split(delimiter, tail, maxsplit=1)[0]
        return Remote(
            _remote_hostname(authority),
            path,
            scheme,
        )
    return unknown


def remote_slug(remote: Remote | None) -> RepoSlug | None:
    # A rejected host can still leave enough path to identify a repository.
    if remote is None:
        return None
    owner, sep, repo = remote.path.strip("/").partition("/")
    return RepoSlug(owner, repo) if sep and owner and repo else None


def detect_platform(remote: Remote | None) -> PlatformDetection:
    if remote is None or remote.hostname is None:
        return PlatformDetection(None, None)
    host = remote.hostname
    platform: Platform | None = None
    if ":" not in host and remote.scheme in {None, "http", "https", "ssh"}:
        if host == "github.com" or host.endswith(".github.com"):
            platform = "github"
        elif host == "gitlab.com" or host.endswith(".gitlab.com"):
            platform = "gitlab"
    return PlatformDetection(platform, host)


def _validated_host(host_port: str, hostname: str, port: int | None) -> str:
    if host_port.startswith("["):
        close = host_port.find("]")
        suffix = host_port[close + 1 :]
        if close < 0 or (suffix and not re.fullmatch(r":[0-9]+", suffix)):
            raise ValueError("URL has an invalid IPv6 host or port")
        if not re.fullmatch(r"[0-9A-Fa-f:.]{2,45}", hostname):
            raise ValueError("URL has an invalid IPv6 host")
        host = f"[{hostname.lower()}]"
    else:
        if host_port.count(":") > 1:
            raise ValueError("IPv6 hosts must be bracketed")
        if ":" in host_port and not host_port.rpartition(":")[2]:
            raise ValueError("URL has an empty port")
        host = hostname.lower()
        if len(host) > 253 or not all(
            _DNS_LABEL_RE.fullmatch(label) for label in host.split(".")
        ):
            raise ValueError("URL has an invalid DNS host")
    if port is not None and not 1 <= port <= 65535:
        raise ValueError("URL port must be between 1 and 65535")
    return host


def _web_origin(url: str) -> tuple[str, str]:
    try:
        parsed = urlsplit(url)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise ValueError(f"unparseable URL: {exc}") from exc
    if parsed.scheme not in {"http", "https"} or not hostname:
        raise ValueError("URL must use http(s) and include a host")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("URL must not contain user information")
    host = _validated_host(parsed.netloc, hostname, port)
    port_suffix = f":{port}" if port is not None else ""
    return f"{parsed.scheme.lower()}://{host}{port_suffix}", parsed.path


def parse_web_origin(value: str) -> str:
    origin, path = _web_origin(value)
    parsed = urlsplit(value)
    if path not in {"", "/"} or parsed.query or parsed.fragment:
        raise ValueError(
            "web_origin must be an http(s) origin without a path, query or fragment"
        )
    return origin


def gh_hostname(web_origin: str) -> str:
    hostname = urlsplit(web_origin).hostname
    if hostname is None:
        raise ValueError("web origin must include a host")
    return hostname.lower()


def parse_pr_url(platform: Platform, url: str) -> ParsedPrUrl:
    origin, path = _web_origin(url)
    match = _PR_PATHS[platform].fullmatch(path)
    if not match:
        target = "PR" if platform == "github" else "MR"
        raise ValueError(f"URL path does not match a {platform} {target} URL")
    owner, repo, number_text = match.groups()
    if (
        len(number_text) > len(str(JS_MAX_SAFE_INTEGER))
        or int(number_text) > JS_MAX_SAFE_INTEGER
    ):
        raise ValueError("PR/MR number must be a positive safe integer")
    number = int(number_text)
    return ParsedPrUrl(owner, repo, number, origin)


def parse_pull_ref(platform: Platform, value: str) -> int | ParsedPrUrl:
    """Read a PR/MR number or full URL. Only a URL names its own repository and host."""
    if re.fullmatch(r"[0-9]+", value, re.ASCII):
        digits = value.lstrip("0")
        if not digits:
            raise ValueError("--pr must be positive")
        # Compare lengths first: int() refuses very long text with its own message.
        if len(digits) > 16 or int(digits) > JS_MAX_SAFE_INTEGER:
            raise ValueError("--pr is too large")
        return int(digits)
    return parse_pr_url(platform, value)


def gitlab_project_id(owner: str, repo: str) -> str:
    return f"{owner}/{repo}".replace("/", "%2F")


def github_review_request(
    target: ReviewTarget, payload: Mapping[str, object]
) -> PostRequest:
    return PostRequest(
        "github",
        f"repos/{target.owner}/{target.repo}/pulls/{target.number}/reviews",
        "POST",
        ("Accept: application/vnd.github+json",),
        payload,
    )


def _gitlab_request(
    target: ReviewTarget,
    surface: Literal["notes", "discussions"],
    payload: Mapping[str, object],
) -> PostRequest:
    project = gitlab_project_id(target.owner, target.repo)
    return PostRequest(
        "gitlab",
        f"projects/{project}/merge_requests/{target.number}/{surface}",
        "POST",
        ("Content-Type: application/json",),
        payload,
    )


def gitlab_note_request(
    target: ReviewTarget, payload: Mapping[str, object]
) -> PostRequest:
    return _gitlab_request(target, "notes", payload)


def gitlab_discussion_request(
    target: ReviewTarget, payload: Mapping[str, object]
) -> PostRequest:
    return _gitlab_request(target, "discussions", payload)


class ForgeUnavailable(RuntimeError):
    """The selected forge CLI is absent."""


def _ensure_available(tool: str) -> None:
    if proc.which(tool) is None:
        raise ForgeUnavailable(
            f"'{tool}' CLI tool not found. "
            "Install it and ensure it is authenticated before running this script."
        )


def origin_remote(
    *, timeout: float | None = None, errors: Literal["strict", "replace"] = "strict"
) -> Remote | None:
    stdout, _, status = proc.output(
        ["git", "remote", "get-url", "origin"], timeout=timeout, errors=errors
    )
    if status != 0:
        return None
    remote = parse_remote(stdout.strip())
    if remote is None:
        return None
    # Extract the slug from the stripped URL to preserve its bytes. For the host,
    # remove only Git's newline so stray whitespace or controls make the host unknown.
    original = parse_remote(stdout.removesuffix("\n").removesuffix("\r"))
    return replace(remote, hostname=original.hostname if original else None)


def _parse_pages(text: str) -> list[object] | None:
    """Flatten concatenated pages while preserving a valid prefix before bad JSON."""
    text = text.strip()
    decoder = json.JSONDecoder()
    items: list[object] = []
    index = 0
    while index < len(text):
        while index < len(text) and text[index] in " \t\r\n":
            index += 1
        if index >= len(text):
            break
        try:
            doc: object
            doc, index = decoder.raw_decode(text, index)
        except (ValueError, RecursionError):
            return items if items else None
        if isinstance(doc, list):
            items.extend(doc)
        else:
            items.append(doc)
    return items


def _review_entries(command: Sequence[str], label: str) -> JsonFetch:
    try:
        stdout, stderr, status = proc.output(
            command, timeout=_FETCH_TIMEOUT_SECONDS, errors="replace"
        )
    except proc.TimeoutExpired:
        stdout, stderr, status = "", f"timed out after {_FETCH_TIMEOUT_SECONDS}s", -1
    except OSError as exc:
        stdout, stderr, status = "", str(exc), -1
    if status != 0:
        detail = (stderr.strip() or stdout.strip())[:300]
        return JsonFetch([], f"{label}: fetch failed (exit {status}): {detail}")
    items = _parse_pages(stdout)
    if items is None:
        return JsonFetch([], f"{label}: response was not JSON: {stdout.strip()[:120]}")
    return JsonFetch(items, None)


def _text(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _body(payload: Mapping[str, object], key: str) -> str | None:
    # An empty description is null on both forges; a missing one is a bad response.
    return "" if key in payload and payload[key] is None else _text(payload.get(key))


def _fetch_object(command: Sequence[str]) -> dict[str, object]:
    stdout, stderr, status = proc.output(command, timeout=_FETCH_TIMEOUT_SECONDS)
    if status:
        raise ValueError(stderr.strip() or f"forge exited {status}")
    try:
        payload: object = json.loads(stdout)
    except RecursionError:
        raise ValueError("view response is nested too deeply") from None
    if not isinstance(payload, dict):
        raise ValueError("view response must be an object")
    return payload


def _submit(
    api_prefix: Sequence[str], header_flag: str, request: PostRequest
) -> PostResult:
    command = [*api_prefix, "--method", request.method]
    for header in request.headers:
        command.extend([header_flag, header])
    command.append(request.endpoint)
    fd, path = tempfile.mkstemp(suffix=".json")
    try:
        # newline="" preserves LF bytes on Windows as well as POSIX.
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            json.dump(dict(request.payload), stream, ensure_ascii=False)
        command.extend(["--input", path])
        stdout, stderr, status = proc.output(command)
        if status != 0:
            return PostResult(
                None,
                f"API call failed (exit {status}).\n"
                f"Command: {' '.join(command)}\n"
                f"stderr: {stderr.strip()}",
                None,
            )
        if not stdout.strip():
            return PostResult({}, None, None)
        try:
            response: object = json.loads(stdout)
            return PostResult(response, None, None)
        except json.JSONDecodeError:
            return PostResult(
                {"raw": stdout},
                None,
                f"Could not parse API response as JSON: {stdout[:200]}",
            )
    finally:
        os.unlink(path)


def git_remotes() -> dict[str, Remote]:
    listing, _, status = proc.output(["git", "remote", "-v"], errors="replace")
    remotes: dict[str, Remote] = {}
    for line in listing.splitlines() if status == 0 else ():
        name, _, rest = line.partition("\t")
        remote = parse_remote(rest.removesuffix(" (fetch)"))
        if rest.endswith(" (fetch)") and remote is not None:
            remotes[name] = remote
    return remotes


def _require_known_host(platform: Platform, web_origin: str) -> str:
    """Refuse a URL whose host this machine has no reason to send a token to.

    Both CLIs send a token from the environment to whatever host they are given, and
    the URL can come from whoever asked for the review.
    """
    host = gh_hostname(web_origin)
    default, variables = (
        ("github.com", ("GH_HOST",))
        if platform == "github"
        else ("gitlab.com", ("GITLAB_HOST", "GL_HOST"))
    )
    known = {default}
    for variable in variables:
        value = os.environ.get(variable, "")
        known.add(urlsplit(value if "//" in value else f"//{value}").hostname or "")
    if host not in known:
        # A remote on the other forge's own site must not receive this forge's token.
        known.update(
            remote.hostname or ""
            for remote in git_remotes().values()
            if detect_platform(remote).platform in (None, platform)
        )
    if host not in known:
        raise ValueError(
            f"{host} is not a host of this checkout's git remotes; "
            f"set {variables[0]} to allow it"
        )
    return host


_GH_REMOTE_ORDER = {"upstream": 0, "github": 1, "origin": 2}


def _gh_api_host(host: str | None) -> tuple[bool, str | None]:
    """Say whether gh can use a remote's host, and which --hostname it needs."""
    if host is None or "." not in host:
        # An SSH alias: gh falls back to its default host.
        return True, None
    if host == "github.com" or host.endswith(".github.com"):
        return True, "github.com"
    *_, status = proc.output(
        ["gh", "auth", "token", "--hostname", host], timeout=_FETCH_TIMEOUT_SECONDS
    )
    return status == 0, host


def _gh_repository() -> tuple[str, str | None]:
    """Choose the repository a bare PR number means, by the rules ``gh pr`` applies.

    ``gh api`` fills ``{owner}/{repo}`` from the first remote, but it ignores the
    default set by ``gh repo set-default`` and sends the request to gh's default host.
    """
    fallback = "{owner}/{repo}", None
    if os.environ.get("GH_REPO"):
        parts = os.environ["GH_REPO"].split("/")
        # gh api drops the host from HOST/OWNER/REPO.
        return "/".join(parts[-2:]), parts[0] if len(parts) == 3 else None
    try:
        remotes = git_remotes()
        config, _, _ = proc.output(
            ["git", "config", "--get-regexp", r"^remote\..*\.gh-resolved$"],
            errors="replace",
        )
    except OSError:
        return fallback
    chosen = {
        key.removeprefix("remote.").removesuffix(".gh-resolved"): value
        for key, _, value in (line.partition(" ") for line in config.splitlines())
    }
    usable: list[tuple[str, str, str | None]] = []
    for name in sorted(remotes, key=lambda name: _GH_REMOTE_ORDER.get(name, 3)):
        remote = remotes[name]
        slug = remote_slug(remote)
        if slug is None or "/" in slug.repo:
            continue
        works, host = _gh_api_host(remote.hostname)
        if works:
            usable.append((name, f"{slug.owner}/{slug.repo}", host))
    for name, repository, host in usable:
        if name in chosen:
            return (repository if chosen[name] == "base" else chosen[name]), host
    return usable[0][1:] if usable else fallback


class _ForgeAdapter:
    platform: ClassVar[Platform]
    _tool: ClassVar[str]
    _header_flag: ClassVar[str]
    _noun: ClassVar[str]
    _head_ref: ClassVar[str]
    host: str | None

    def _api_prefix(self) -> list[str]:
        raise NotImplementedError

    def poster(self) -> Poster:
        pin = os.environ.get("CODE_GAUNTLET_POSTER")
        if pin:
            return Poster(pin, None)
        field = "login" if self.platform == "github" else "username"
        label = f"{self.platform} /user"
        try:
            stdout, stderr, status = proc.output(
                [*self._api_prefix(), "user"],
                timeout=_FETCH_TIMEOUT_SECONDS,
                errors="replace",
            )
        except (OSError, proc.TimeoutExpired) as exc:
            detail = f"{label}: {exc}"
        else:
            if status != 0:
                reason = (stderr.strip() or stdout.strip())[:300]
                detail = f"{label}: fetch failed (exit {status}): {reason}"
            else:
                try:
                    payload: object = json.loads(stdout)
                except (ValueError, RecursionError):
                    detail = f"{label}: response was not JSON: {stdout.strip()[:120]}"
                else:
                    login = payload.get(field) if isinstance(payload, dict) else None
                    if isinstance(login, str) and login:
                        return Poster(login, None)
                    detail = f"{label}: response has no {field}"
        return Poster(
            None,
            f"could not resolve posting identity ({detail}); "
            "set CODE_GAUNTLET_POSTER to the account used to post reviews",
        )

    def _diff_command(self, target: ReviewTarget) -> list[str]:
        raise NotImplementedError

    def diff(self, target: ReviewTarget) -> tuple[str, str, int]:
        return proc.output(self._diff_command(target))

    def diff_bytes(self, target: ReviewTarget) -> proc.CompletedProcess[bytes]:
        """The diff as served, for saving: source need not be UTF-8."""
        return proc.run_bytes(self._diff_command(target))

    def checkout(self, reference: str) -> tuple[str, str, int]:
        return proc.output([self._tool, self._noun, "checkout", reference])

    def head_ref(self, number: int) -> str:
        return self._head_ref.format(number)

    def ensure_available(self) -> None:
        _ensure_available(self._tool)

    def submit(self, request: PostRequest) -> PostResult:
        if request.platform != self.platform:
            raise ValueError("Request platform does not match forge platform")
        return _submit(self._api_prefix(), self._header_flag, request)


@dataclass(frozen=True, slots=True, kw_only=True)
class GitHub(_ForgeAdapter):
    host: str | None = None
    platform: ClassVar[Platform] = "github"
    _tool: ClassVar[str] = "gh"
    _header_flag: ClassVar[str] = "-H"
    _noun: ClassVar[str] = "pr"
    _head_ref: ClassVar[str] = "refs/pull/{}/head"

    def _api_prefix(self) -> list[str]:
        return [self._tool, "api", *(["--hostname", self.host] if self.host else [])]

    def pull(self, ref: int | ParsedPrUrl) -> PullView:
        if isinstance(ref, int):
            repository, host = _gh_repository()
            number = ref
        else:
            repository, host = (
                f"{ref.owner}/{ref.repo}",
                _require_known_host("github", ref.web_origin),
            )
            number = ref.number
        payload = _fetch_object(
            [
                *replace(self, host=self.host or host)._api_prefix(),
                f"repos/{repository}/pulls/{number}",
            ]
        )
        state = _text(payload.get("state"))
        draft, head = payload.get("draft"), payload.get("head")
        base = payload.get("base")
        states: dict[str | None, PullState] = {
            "open": "open",
            "closed": "merged" if payload.get("merged") is True else "closed",
        }
        return PullView(
            state=states.get(state),
            draft=draft if isinstance(draft, bool) else None,
            url=_text(payload.get("html_url")),
            head_sha=_text(head.get("sha")) if isinstance(head, dict) else None,
            title=_text(payload.get("title")),
            body=_body(payload, "body"),
            changes_count=None,
            base_branch=_text(base.get("ref")) if isinstance(base, dict) else None,
        )

    def file_names(self, target: ReviewTarget) -> tuple[str, str, int]:
        return proc.output(
            [
                *self._api_prefix(),
                f"repos/{target.owner}/{target.repo}/pulls/{target.number}/files?per_page=100",
                "--paginate",
                "--jq",
                ".[].filename | @json",
            ],
            timeout=_LIST_TIMEOUT_SECONDS,
        )

    def _diff_command(self, target: ReviewTarget) -> list[str]:
        return [
            *self._api_prefix(),
            self._header_flag,
            "Accept: application/vnd.github.v3.diff",
            f"repos/{target.owner}/{target.repo}/pulls/{target.number}",
        ]

    def pull_refs(self, target: ReviewTarget) -> PullRefs | None:
        stdout, _, status = proc.output(
            [
                *self._api_prefix(),
                f"repos/{target.owner}/{target.repo}/pulls/{target.number}",
            ]
        )
        if status != 0:
            return None
        try:
            pull = json.loads(stdout)
            head, base = pull["head"]["sha"], pull["base"]["sha"]
        except (ValueError, KeyError, TypeError, RecursionError):
            return None
        if not (isinstance(head, str) and head and isinstance(base, str) and base):
            return None
        return PullRefs(head, base)

    def is_ancestor(self, target: ReviewTarget, sha: str, head: str) -> bool:
        stdout, _, status = proc.output(
            [
                *self._api_prefix(),
                f"repos/{target.owner}/{target.repo}/compare/{sha}...{head}",
                "--jq",
                ".status",
            ]
        )
        return status == 0 and stdout.strip() == "ahead"

    def diff_at(
        self, target: ReviewTarget, base: str, sha: str
    ) -> tuple[str, str, int]:
        return proc.output(
            [
                *self._api_prefix(),
                self._header_flag,
                "Accept: application/vnd.github.diff",
                f"repos/{target.owner}/{target.repo}/compare/{base}...{sha}",
            ]
        )

    def review_entries(self, target: ReviewTarget) -> JsonFetch:
        return _review_entries(
            [
                *self._api_prefix(),
                "--paginate",
                f"repos/{target.owner}/{target.repo}/pulls/{target.number}/reviews",
            ],
            "github reviews",
        )


@dataclass(kw_only=True)
class GitLab(_ForgeAdapter):
    host: str | None = None
    # Only a checkout that does not already point glab at the host needs --hostname:
    # glab may keep its login under a name with a port, which --hostname refuses.
    name_host: bool = False
    platform: ClassVar[Platform] = "gitlab"
    _tool: ClassVar[str] = "glab"
    _header_flag: ClassVar[str] = "--header"
    _noun: ClassVar[str] = "mr"
    _head_ref: ClassVar[str] = "refs/merge-requests/{}/head"

    def _api_prefix(self) -> list[str]:
        named = ["--hostname", self.host] if self.name_host and self.host else []
        return [self._tool, "api", *named]

    def pull(self, ref: int | ParsedPrUrl) -> PullView:
        if isinstance(ref, int):
            command = [self._tool, "mr", "view", str(ref), "--output", "json"]
        else:
            host = _require_known_host("gitlab", ref.web_origin)
            project = gitlab_project_id(ref.owner, ref.repo)
            command = [
                *make_forge("gitlab", host)._api_prefix(),
                f"projects/{project}/merge_requests/{ref.number}",
            ]
        payload = _fetch_object(command)
        states: dict[str | None, PullState] = {
            "opened": "open",
            "closed": "closed",
            "merged": "merged",
            "locked": "open",
        }
        draft = payload.get("draft", payload.get("work_in_progress"))
        return PullView(
            state=states.get(_text(payload.get("state"))),
            draft=draft if isinstance(draft, bool) else None,
            url=_text(payload.get("web_url")),
            head_sha=_text(payload.get("sha")),
            title=_text(payload.get("title")),
            body=_body(payload, "description"),
            changes_count=_text(payload.get("changes_count")),
            base_branch=_text(payload.get("target_branch")),
        )

    def file_names(self, target: ReviewTarget) -> tuple[str, str, int]:
        return proc.output(
            [
                *self._api_prefix(),
                f"projects/{gitlab_project_id(target.owner, target.repo)}/merge_requests/{target.number}/diffs?per_page=100",
                "--paginate",
                "--output",
                "ndjson",
            ],
            timeout=_LIST_TIMEOUT_SECONDS,
        )

    def _diff_command(self, target: ReviewTarget) -> list[str]:
        # Plain glab mr diff, never --raw or --repo: tests/fixtures/glab_diff/
        # records both output shapes, which parse_diff distinguishes per file.
        # A bare number means whichever remote glab picks, so name the project in full
        # unless the checkout has only that one.
        merge_request = str(target.number)
        if self.host and {
            (remote.hostname, remote.path.strip("/"))
            for remote in git_remotes().values()
        } != {(self.host, f"{target.owner}/{target.repo}")}:
            merge_request = (
                f"{target.web_origin or f'https://{self.host}'}"
                f"/{target.owner}/{target.repo}"
                f"/-/merge_requests/{target.number}"
            )
        return [self._tool, "mr", "diff", merge_request]

    def review_entries(self, target: ReviewTarget) -> JsonFetch:
        # GitLab pages notes at 20 and the summary is posted first, so an
        # unpaginated read loses the summary past 20 notes.
        project = gitlab_project_id(target.owner, target.repo)
        return _review_entries(
            [
                *self._api_prefix(),
                "--paginate",
                f"projects/{project}/merge_requests/{target.number}/notes",
            ],
            "gitlab notes",
        )

    def diff_at(self, target: ReviewTarget, version: object) -> tuple[str, str, int]:
        """One MR version's diff, in glab's plain shape."""
        project = gitlab_project_id(target.owner, target.repo)
        stdout, stderr, status = proc.output(
            [
                *self._api_prefix(),
                f"projects/{project}/merge_requests/{target.number}/versions/{version}",
            ]
        )
        if status != 0:
            return "", stderr, status
        try:
            files = json.loads(stdout)["diffs"]
            text = "".join(
                f"--- {file['old_path']}\n+++ {file['new_path']}\n"
                + file["diff"].removesuffix("\n")
                + "\n"
                for file in files
                # A line break in a path would read as another file's header.
                if len(f"{file['old_path']}{file['new_path']}".splitlines()) == 1
            )
        except (
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
            RecursionError,
        ) as exc:
            return "", f"unreadable MR version: {exc!r}", 1
        return text, "", 0

    def diff_refs(self, target: ReviewTarget) -> JsonFetch:
        project = gitlab_project_id(target.owner, target.repo)
        stdout, stderr, status = proc.output(
            [
                *self._api_prefix(),
                f"projects/{project}/merge_requests/{target.number}/versions",
            ]
        )
        if status != 0:
            return JsonFetch(
                None,
                f"Failed to fetch MR versions (exit {status}): {stderr.strip()}\n"
                "Ensure glab is authenticated and the MR IID is correct.",
            )
        try:
            payload: object = json.loads(stdout)
        except json.JSONDecodeError:
            return JsonFetch(
                None, f"Could not parse MR versions response: {stdout[:200]}"
            )
        return JsonFetch(payload, None)


def make_forge(platform: Platform, host: str | None = None) -> GitHub | GitLab:
    if platform == "github":
        return GitHub(host=host)
    return GitLab(
        host=host,
        name_host=host is not None
        and {remote.hostname for remote in git_remotes().values()} != {host},
    )
