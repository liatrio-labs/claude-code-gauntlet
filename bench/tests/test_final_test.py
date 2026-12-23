"""The findings and the committed final-test data agree with each other."""

import pytest

from bench import final_test

RESULTS, COMMENTS = final_test.load(), final_test.load_comments()
TABLES = final_test.tables(RESULTS, COMMENTS)


@pytest.mark.parametrize("title", TABLES)
def test_the_findings_match_the_committed_data(title):
    findings = final_test.REPO_ROOT / "docs" / "findings.md"
    assert f"\n\n{TABLES[title]}\n\n" in findings.read_text(encoding="utf-8")


def test_every_result_follows_from_the_comments():
    for pr in RESULTS["pull_requests"]:
        for name, review in pr["reviews"].items():
            mine = [
                c
                for c in COMMENTS
                if (c["pull_request"], c["reviewer"]) == (pr["url"], name)
            ]
            both = [
                c
                for c in mine
                if {c.get("claim_sol"), c.get("claim_opus")} <= set(final_test.FALSE)
            ]
            assert (len(mine), len(both)) == (
                review["comments"],
                review["false_claims"],
            )
            for judge in ("found_sol", "found_opus"):
                assert sorted({i for c in mine for i in c[judge]}) == review[judge]


def test_one_pull_request_can_be_read_with_its_comments(capsys):
    url = "https://github.com/cline/cline/pull/5955"
    assert final_test.main(["--pr", url]) == 0
    shown = capsys.readouterr().out
    assert "0. [low] WAITING_FOR_COMPLETION hang is emitted" in shown
    assert "main judge: bugs [" in shown
    for comment in COMMENTS:
        assert shown.count(comment["text"]) == (comment["pull_request"] == url)
