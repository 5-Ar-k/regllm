"""The reward every regllm Tinker route shares, without importing tinker-cookbook."""

from __future__ import annotations

from regllm.environments import score_metrics
from regllm.schema import Record


def score_reply(record: Record, reply: str) -> tuple[float, dict[str, float]]:
    """Return ``(reward, metrics)`` for a reply; the reward is ``grade(...).score``."""
    metrics = score_metrics(record, reply)
    return metrics["score"], metrics
