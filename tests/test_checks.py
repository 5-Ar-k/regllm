import dataclasses

from regllm.checks import run_checks
from regllm.generate import TemplateGenerator
from tests.conftest import make_provision


def _records(provision):
    return TemplateGenerator().generate([provision])


def test_template_records_pass(provision):
    report = run_checks(_records(provision), [provision])
    assert report.total > 0
    assert not report.failed


def test_placeholder_rejected(provision):
    (r, *_) = _records(provision)
    bad = dataclasses.replace(r, reference="Scenario: [detailed scenario description]")
    report = run_checks([bad], [provision])
    assert report.failure_counts()["no_placeholders"] == 1


def test_unknown_citation_rejected(provision):
    (r, *_) = _records(provision)
    other = make_provision(provision_id="OTHER 1")
    report = run_checks([r], [other])
    assert "citations_known" in report.failure_counts()


def test_stale_provenance_rejected(provision):
    (r, *_) = _records(provision)
    changed = make_provision(text=provision.text + " A firm shall also notify the regulator.")
    report = run_checks([r], [changed])
    assert "provenance" in report.failure_counts()


def test_ungrounded_answer_rejected(provision):
    (r, *_) = _records(provision)
    bad = dataclasses.replace(
        r, reference="Quarterly capital buffers depend on volatility forecasts and leverage."
    )
    report = run_checks([bad], [provision])
    assert "grounded" in report.failure_counts()


def test_without_provisions_only_structural_checks(provision):
    report = run_checks(_records(provision), [])
    assert not report.failed
