"""Eval Protocol evaluation of a model on regllm's held-out split.

Run explicitly with pytest (the file name keeps it out of default collection)::

    REGLLM_RECORDS=out/records.jsonl REGLLM_EP_MODEL=<litellm model id> \
        pytest integrations/eval-protocol/eval_regllm.py

Each eval-split record is sent once to ``REGLLM_EP_MODEL`` (any model id that
Eval Protocol's ``SingleTurnRolloutProcessor`` accepts through litellm) and the
reply is scored by ``regllm.graders.grade``. Set ``REGLLM_EP_THRESHOLD`` to fail
the run below a mean score.
"""

import os

import pytest

pytest.importorskip("eval_protocol")
MODEL = os.environ.get("REGLLM_EP_MODEL")
if not MODEL:
    pytest.skip("set REGLLM_EP_MODEL to a model id to run this evaluation", allow_module_level=True)

from eval_protocol.models import EvaluationRow  # noqa: E402
from eval_protocol.pytest import SingleTurnRolloutProcessor, evaluation_test  # noqa: E402
from regllm_eval_protocol import grade_row, records_to_rows  # noqa: E402

from regllm.environments import records_file  # noqa: E402

RECORDS = str(records_file(os.environ.get("REGLLM_RECORDS", "out")))
THRESHOLD = os.environ.get("REGLLM_EP_THRESHOLD")


@evaluation_test(
    input_dataset=[RECORDS],
    dataset_adapter=records_to_rows,
    completion_params=[{"model": MODEL, "temperature": 0.0, "max_tokens": 1024}],
    rollout_processor=SingleTurnRolloutProcessor(),
    passed_threshold=float(THRESHOLD) if THRESHOLD else None,
    mode="pointwise",
)
def test_regllm_eval(row: EvaluationRow) -> EvaluationRow:
    return grade_row(row)
