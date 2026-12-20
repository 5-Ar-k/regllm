# regllm with Eval Protocol

A community integration by esploro-group. Not an official Eval Protocol or
Fireworks package.

[Eval Protocol](https://github.com/eval-protocol/python-sdk) runs evaluations as
pytest tests. You decorate a test with `@evaluation_test`. The test receives an
`EvaluationRow` and sets its `evaluation_result`, a score from 0 to 1. Fireworks
documents Eval Protocol for evaluators used with its Training API.

This package grades with `regllm.graders.grade`:

- `records_to_rows` is a `dataset_adapter`. It reads regllm records and keeps the
  `eval` split. Each row's `ground_truth` is the full record, citations and
  provenance hashes included.
- `grade_row` scores the last assistant message. It sets `score`, and adds
  `citation`, `grounding` and `verdict` as metrics.

## Try it locally

No account, credentials or GPU are needed. From a checkout of this repository:

```bash
uv run --locked python -I -m pytest tests/test_environments_smoke.py -v -k eval_protocol
```

This builds the example corpus, scores it with fake policies through this
integration's reward path and checks every reward against
`regllm.graders.grade`. If Eval Protocol is installed in the same environment, it also
runs through Eval Protocol's own types.

## Run

```bash
uv pip install eval-protocol \
    "git+https://github.com/esploro-group/regllm#subdirectory=integrations/eval-protocol"
# or, from a checkout of this repository
uv pip install eval-protocol -e . -e integrations/eval-protocol

regllm build examples/corpus -o out
REGLLM_RECORDS=out REGLLM_EP_MODEL=<litellm model id> \
    pytest integrations/eval-protocol/eval_regllm.py
```

`REGLLM_EP_MODEL` can be any model id that Eval Protocol's
`SingleTurnRolloutProcessor` accepts. Calling a hosted model needs that
provider's API key. Set `REGLLM_EP_THRESHOLD=0.6` to make the test fail below
that mean score.

The file is named `eval_regllm.py`, not `test_*.py`, so a normal `pytest` run
does not call a model by accident. The test is also skipped unless
`REGLLM_EP_MODEL` is set.

To reuse the grader in your own evaluation test:

```python
from regllm_eval_protocol import grade_row, records_to_rows

@evaluation_test(input_dataset=["out/records.jsonl"], dataset_adapter=records_to_rows, ...)
def test_mine(row):
    return grade_row(row)
```
