"""Forge targets, URL policies and semantic review requests."""

from __future__ import annotations

import json
import os
import re
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from ipaddress import IPv6Address
from typing import ClassVar, Literal, Protocol
from urllib.parse import urlsplit

from gauntlet import proc
from gauntlet.jsjson import JS_MAX_SAFE_INTEGER

Platform = Literal["github", "gitlab"]


@dataclass(frozen=True, slots=True)
class ReviewTarget:
    owner: str
    repo: str
    number: int | str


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


class _ForgeAdapter:
    platform: ClassVar[Platform]
    _tool: ClassVar[str]
    _header_flag: ClassVar[str]

    def _api_prefix(self) -> list[str]:
        return [self._tool, "api"]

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

    def _api_prefix(self) -> list[str]:
        return [self._tool, "api", *(["--hostname", self.host] if self.host else [])]

    def pr_view(
        self, number: int, *, capture_description: bool = False
    ) -> tuple[str, str, int]:
        return proc.output(
            [
                self._tool,
                "pr",
                "view",
                str(number),
                "--json",
                "state,isDraft,url,headRefOid"
                + (",body" if capture_description else ""),
            ],
            timeout=_FETCH_TIMEOUT_SECONDS,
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

    def diff(self, target: ReviewTarget) -> tuple[str, str, int]:
        repo = f"{target.owner}/{target.repo}"
        if self.host:
            repo = f"{self.host}/{repo}"
        return proc.output(
            [
                self._tool,
                "pr",
                "diff",
                str(target.number),
                "--repo",
                repo,
            ]
        )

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


class GitLab(_ForgeAdapter):
    platform: ClassVar[Platform] = "gitlab"
    _tool: ClassVar[str] = "glab"
    _header_flag: ClassVar[str] = "--header"

    def pr_view(
        self, number: int, *, capture_description: bool = False
    ) -> tuple[str, str, int]:
        return proc.output(
            [self._tool, "mr", "view", str(number), "--output", "json"],
            timeout=_FETCH_TIMEOUT_SECONDS,
        )

    def file_names(self, target: ReviewTarget) -> tuple[str, str, int]:
        return proc.output(
            [
                self._tool,
                "api",
                f"projects/{gitlab_project_id(target.owner, target.repo)}/merge_requests/{target.number}/diffs?per_page=100",
                "--paginate",
                "--output",
                "ndjson",
            ],
            timeout=_LIST_TIMEOUT_SECONDS,
        )

    def diff(self, target: ReviewTarget) -> tuple[str, str, int]:
        # Plain glab mr diff, never --raw or --repo: tests/fixtures/glab_diff/
        # records both output shapes, which parse_diff distinguishes per file.
        return proc.output([self._tool, "mr", "diff", str(target.number)])

    def review_entries(self, target: ReviewTarget) -> JsonFetch:
        # GitLab pages notes at 20 and the summary is posted first, so an
        # unpaginated read loses the summary past 20 notes.
        project = gitlab_project_id(target.owner, target.repo)
        return _review_entries(
            [
                self._tool,
                "api",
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
                self._tool,
                "api",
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
                self._tool,
                "api",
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
    return GitHub(host=host) if platform == "github" else GitLab()
