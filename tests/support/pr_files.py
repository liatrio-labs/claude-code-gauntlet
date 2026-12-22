"""Exact forge responses for changed-file CLI tests."""

import json
from pathlib import Path

from gauntlet import proc

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def gitlab_view(**fields):
    payload = json.loads((FIXTURES / "glab_mr_view.json").read_text(encoding="utf-8"))
    payload.update(fields)
    return payload


def github_pull(state="open", draft=False, **fields):
    """A REST pull request, trimmed to the fields the scripts read."""
    return {
        "state": "closed" if state == "merged" else state,
        "merged": state == "merged",
        "draft": draft,
        "html_url": "https://github.com/upstream/project/pull/7",
        "head": {"sha": "a" * 40},
        "title": "Synthetic",
        "body": "synthetic",
        **fields,
    }


def fake_git_remotes(command, url="https://github.com/upstream/project.git"):
    """Answer the two git reads that find which repository a bare number means."""
    if command == ["git", "remote", "-v"]:
        return f"origin\t{url} (fetch)\n", "", 0
    assert command[:3] == ["git", "config", "--get-regexp"], command
    return "", "", 1


def fake_files_forge(
    monkeypatch,
    facts,
    listing=('"src/code"\n', "", 0),
    platform="github",
    endpoint=None,
    hostname="github.com",
):
    calls = []
    view = (
        ["gh", "api", "--hostname", "github.com", "repos/upstream/project/pulls/7"]
        if platform == "github"
        else ["glab", "mr", "view", "7", "--output", "json"]
    )
    files = (
        [
            "gh",
            "api",
            "--hostname",
            hostname,
            "repos/upstream/project/pulls/7/files?per_page=100",
            "--paginate",
            "--jq",
            ".[].filename | @json",
        ]
        if platform == "github"
        else [
            "glab",
            "api",
            (endpoint or "projects/cdr-group%2Fprobe/merge_requests/1/diffs")
            + "?per_page=100",
            "--paginate",
            "--output",
            "ndjson",
        ]
    )

    def output(argv, **kwargs):
        if argv[0] == "git":
            if platform == "github":
                return fake_git_remotes(argv)
            return fake_git_remotes(argv, json.loads(facts[0])["web_url"])
        expected = view if not calls else files
        assert argv == expected
        assert kwargs["timeout"] == (30 if not calls else 180)
        calls.append(argv)
        response = facts if len(calls) == 1 else listing
        if isinstance(response, Exception):
            raise response
        return response

    monkeypatch.delenv("GH_REPO", raising=False)
    monkeypatch.setattr(proc, "output", output)
    return calls


def github_view(state="open", draft=False, **fields):
    return json.dumps(github_pull(state, draft, **fields)), "", 0
