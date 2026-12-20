"""regllm-art: OpenPipe ART rollouts over regllm records, rewarded by regllm's grader.

A community integration by esploro-group, not an official OpenPipe or
CoreWeave package. :func:`score_reply` and :func:`prompt_messages` need only
regllm; :mod:`regllm_art.train` needs ``openpipe-art``.
"""

from __future__ import annotations

from typing import Any

from regllm.environments import score_metrics
from regllm.schema import Record

__all__ = ["prompt_messages", "score_reply"]


def prompt_messages(record: Record) -> list[dict[str, Any]]:
    """The record's own prompt turns, as OpenAI chat messages."""
    return [dict(m) for m in record.messages]


def score_reply(record: Record, reply: str) -> tuple[float, dict[str, float]]:
    """``(reward, metrics)``: the reward is ``regllm.graders.grade(record, reply).score``."""
    metrics = score_metrics(record, reply)
    return metrics["score"], metrics
