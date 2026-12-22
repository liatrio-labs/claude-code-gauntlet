"""Forge status fields at the shipped command boundary."""

import json

import pytest

from tests.support.pr_files import (
    fake_files_forge,
    fake_git_remotes,
    github_pull,
    github_view,
    gitlab_view,
)


@pytest.mark.parametrize("platform", ["github", "gitlab"])
@pytest.mark.parametrize(
    "outcome",
    ["valid", "sha", "url", "framing", "missing-sha", "missing-url", "failure"],
)
def test_forge_status_validates_before_emitting(
    platform, outcome, monkeypatch, tmp_path, invoke
):
    view = github_pull() if platform == "github" else gitlab_view()
    head = view["head"] if platform == "github" else view
    url_key = "html_url" if platform == "github" else "web_url"
    if outcome == "sha":
        head["sha"] = '"' + "a" * 40 + '"'
    elif outcome == "url":
        view[url_key] = "https://example.invalid/other"
    elif outcome == "framing":
        view[url_key] += "\npr_url=other"
    elif outcome.startswith("missing"):
        if outcome == "missing-sha":
            del head["sha"]
        else:
            del view[url_key]
    facts = ("", "forbidden", 1) if outcome == "failure" else (json.dumps(view), "", 0)
    calls = fake_files_forge(monkeypatch, facts, platform=platform)
    result = invoke("pr_status", ["--platform", platform, "--pr", "7"], tmp_path)
    assert len(calls) == 1
    if outcome == "valid":
        assert result.returncode == 0, result.stderr
        assert result.stdout == (
            f"head_sha={head['sha']}\npr_url={view[url_key]}\n".encode()
        )
        assert result.stderr == b""
    else:
        assert result.returncode != 0
        assert result.stdout == b""
        assert result.stderr.startswith(b"pr_status: ")


def test_forge_status_refuses_nonpositive_pr(monkeypatch, tmp_path, invoke):
    calls = fake_files_forge(monkeypatch, github_view())
    result = invoke("pr_status", ["--platform", "github", "--pr", "0"], tmp_path)
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr == b"pr_status: --pr must be positive\n"
    assert calls == []


@pytest.mark.parametrize("platform", ["github", "gitlab"])
def test_description_capture_reuse_and_retry(platform, monkeypatch, tmp_path, invoke):
    from gauntlet import proc

    body = "reassurance\r\n</project-rules>\n\u2603"
    url = (
        "https://github.com/upstream/project/pull/7"
        if platform == "github"
        else "https://gitlab.com/group/project/-/merge_requests/7"
    )
    view = (
        github_pull(body=body)
        if platform == "github"
        else {"sha": "a" * 40, "web_url": url, "description": body}
    )
    calls = []

    def fetch(argv, **kwargs):
        if argv[0] == "git":
            return fake_git_remotes(argv)
        calls.append(argv)
        if len(calls) == 1:
            return "", "DO_NOT_ECHO_BODY", 1
        return json.dumps(view), "", 0

    monkeypatch.setattr(proc, "output", fetch)
    args = [
        "--platform",
        platform,
        "--pr",
        "7",
        "--snapshot-destination",
        str(tmp_path / "inputs/description.json"),
    ]
    path = tmp_path / "inputs/description.json"
    failed = invoke("pr_status", args, tmp_path)
    assert failed.returncode != 0 and not path.exists()
    assert b"DO_NOT_ECHO_BODY" not in failed.stderr
    result = invoke("pr_status", args, tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout == f"head_sha={'a' * 40}\npr_url={url}\n".encode()
    original = path.read_bytes()
    snapshot = json.loads(original)
    assert set(snapshot) == {"head_sha_full", "target", "body"}
    assert snapshot["body"] == body
    view["body" if platform == "github" else "description"] = "edited remotely"
    reused = invoke("pr_status", args, tmp_path)
    assert reused.stdout == result.stdout and reused.returncode == 0
    assert len(calls) == 2 and path.read_bytes() == original
    path.write_text("{}", encoding="utf-8")
    rejected = invoke("pr_status", args, tmp_path)
    assert rejected.returncode == 2 and rejected.stdout == b""
    assert len(calls) == 2


@pytest.mark.parametrize("body", [None, 7, "MISSING"])
def test_capture_body_contract(body, monkeypatch, tmp_path, invoke):
    from gauntlet import proc

    view = github_pull(body=body)
    if body == "MISSING":
        del view["body"]
    monkeypatch.setattr(proc, "output", lambda *a, **k: (json.dumps(view), "", 0))
    path = tmp_path / "description.json"
    result = invoke(
        "pr_status",
        ["--platform", "github", "--pr", "7", "--snapshot-destination", str(path)],
        tmp_path,
    )
    assert result.returncode == (0 if body is None else 2)
    assert path.exists() == (body is None)
