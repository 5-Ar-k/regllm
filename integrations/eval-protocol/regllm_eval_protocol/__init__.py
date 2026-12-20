"""regllm-eval-protocol: score Eval Protocol rows with regllm's grader.

A community integration by esploro-group, not an official Eval Protocol or
Fireworks package. ``records_to_rows`` is the ``dataset_adapter`` that turns
regllm records (read by ``input_dataset``) into ``EvaluationRow`` objects;
``grade_row`` sets ``row.evaluation_result`` from ``regllm.graders.grade``.
The pure helpers (``row_payload``, ``score_payload``) need only regllm.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from regllm.environments import record_from_json, record_json, response_text, score_metrics
from regllm.schema import Record

__all__ = ["grade_row", "records_to_rows", "row_payload", "score_payload"]


def row_payload(record: Record) -> dict[str, Any]:
    """The ``EvaluationRow`` fields for one record, as plain data.

    The full record (citations and provenance hashes included) is the row's
    ``ground_truth``, so the grade can be traced to its sources.
    """
    return {
        "messages": [dict(m) for m in record.messages],
        "ground_truth": record_json(record),
        "input_metadata": {
            "row_id": record.id,
            "dataset_info": {"task": record.task, "citations": list(record.citations)},
        },
    }


def score_payload(ground_truth: str | Mapping[str, Any], reply: Any) -> dict[str, float]:
    """``{"score", "citation", "grounding", "verdict"}`` for a reply to a row."""
    return score_metrics(record_from_json(ground_truth), response_text(reply))


def records_to_rows(data: Sequence[Mapping[str, Any]], split: str | None = "eval") -> list:
    """``dataset_adapter``: regllm record dicts to ``EvaluationRow`` objects.

    Keeps only ``split`` (the held-out split by default; ``None`` keeps all).
    """
    from eval_protocol.models import EvaluationRow

    records = [Record.from_dict(dict(d)) for d in data]
    if split is not None:
        records = [r for r in records if r.split == split]
    return [EvaluationRow(**row_payload(r)) for r in records]


def grade_row(row):
    """Set ``row.evaluation_result`` from the last assistant message; returns the row."""
    from eval_protocol.models import EvaluateResult, MetricResult

    message = row.last_assistant_message()
    reply = message.content if message is not None else ""
    metrics = score_payload(row.ground_truth, reply)
    row.evaluation_result = EvaluateResult(
        score=metrics["score"],
        reason="regllm.graders.grade: verdict, citation and grounding against the record",
        metrics={
            name: MetricResult(score=value, reason=f"regllm {name} component")
            for name, value in metrics.items()
            if name != "score"
        },
    )
    return row
