"""SFT data for tinker-cookbook's ``FromConversationFileBuilder``.

The builder reads JSONL where every line has a ``messages`` list of
``{"role", "content"}`` dicts. Each regllm record becomes its prompt plus the
reference answer as the assistant turn. Citations and the record id travel
alongside under ``regllm`` (the builder ignores extra keys).
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from regllm.schema import Record


def conversation(record: Record) -> dict[str, Any]:
    """One conversation row: prompt turns plus the reference as the assistant turn."""
    messages = [dict(m) for m in record.messages]
    messages.append({"role": "assistant", "content": record.reference})
    return {
        "messages": messages,
        "regllm": {"record_id": record.id, "citations": list(record.citations)},
    }


def write_conversations(records: Iterable[Record], path: str | Path) -> int:
    """Write conversation JSONL; returns the number of lines written."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(conversation(record), ensure_ascii=False) + "\n")
            count += 1
    return count


def dataset_builder(
    file_path: str,
    model_name: str,
    renderer_name: str,
    max_length: int | None = 4096,
    batch_size: int = 32,
):
    """Return a ``FromConversationFileBuilder`` for a file from :func:`write_conversations`.

    Use it as ``dataset_builder`` in ``tinker_cookbook.supervised.train.Config``
    (see the cookbook's ``recipes/sl_basic.py``). Needs tinker-cookbook installed.
    """
    from tinker_cookbook.renderers import TrainOnWhat
    from tinker_cookbook.supervised.data import FromConversationFileBuilder
    from tinker_cookbook.supervised.types import ChatDatasetBuilderCommonConfig

    common = ChatDatasetBuilderCommonConfig(
        model_name_for_tokenizer=model_name,
        renderer_name=renderer_name,
        max_length=max_length,
        batch_size=batch_size,
        train_on_what=TrainOnWhat.ALL_ASSISTANT_MESSAGES,
    )
    return FromConversationFileBuilder(common_config=common, file_path=file_path)
