"""The findings show the final test's tables exactly as its data gives them."""

import pytest

from bench import final_test

RESULTS = final_test.load()


@pytest.mark.parametrize("title", final_test.tables(RESULTS))
def test_the_findings_match_the_committed_data(title):
    findings = final_test.RESULTS.parents[2] / "docs" / "findings.md"
    table = final_test.tables(RESULTS)[title]
    assert f"\n\n{table}\n\n" in findings.read_text(encoding="utf-8")
