from regllm.graders import WEIGHTS, grade
from regllm.schema import Record


def _rec(task, reference, citations=("17 CFR 240.10b-5",)):
    return Record(
        id="t",
        task=task,
        messages=[{"role": "user", "content": "q"}],
        reference=reference,
        citations=list(citations),
        provenance={c: "sha256:" + "0" * 64 for c in citations},
    )


def test_weights_sum_to_one():
    assert abs(sum(WEIGHTS.values()) - 1) < 1e-9


def test_perfect_compliance_answer_scores_one():
    r = _rec(
        "compliance_check", "Yes. 17 CFR 240.10b-5 states: it is unlawful to employ any device"
    )
    g = grade(r, "Yes. 17 CFR 240.10b-5 states: it is unlawful to employ any device")
    assert g.verdict == 1.0 and g.citation == 1.0 and g.score == 1.0


def test_wrong_verdict_loses_verdict_share():
    r = _rec("compliance_check", "No. 17 CFR 240.10b-5 states: it is unlawful to employ any device")
    g = grade(r, "Yes. 17 CFR 240.10b-5 states: it is unlawful to employ any device")
    assert g.verdict == 0.0
    assert g.score <= WEIGHTS["citation"] + WEIGHTS["grounding"]


def test_qa_without_citation_scores_below_with_citation():
    r = _rec("qa", "17 CFR 240.10b-5 requires: no manipulative or deceptive device")
    with_c = grade(r, "17 CFR 240.10b-5: no manipulative or deceptive device")
    without = grade(r, "No manipulative or deceptive device is allowed")
    assert with_c.verdict is None
    assert with_c.score > without.score
    assert without.citation == 0.0


def test_empty_answer_scores_zero():
    assert grade(_rec("qa", "17 CFR 240.10b-5 requires disclosure"), "").score == 0.0
