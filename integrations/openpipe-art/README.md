# regllm on OpenPipe ART and W&B Training (Serverless RL)

A community integration by esploro-group. Not an official OpenPipe, CoreWeave or
W&B package.

[ART](https://github.com/OpenPipe/ART) is an open-source GRPO trainer for agents.
Your code runs the rollouts and sets each trajectory's reward. ART can train on
a local GPU or on W&B Training (Serverless RL), the hosted service ART now
offers.

This package provides that rollout for regllm records:

- `regllm_art.train.rollout(model, record)` sends the record's own prompt to the
  model.
- It returns an `art.Trajectory` with
  `reward = regllm.graders.grade(record, reply).score`.
- The citation, grounding and verdict components go in `metrics`, and the
  record id goes in `metadata`.

Every score is deterministic and matches what regllm reports on other
platforms. RULER, ART's LLM judge, is not used.

## Install

ART needs Python 3.12 or later.

```bash
uv pip install "openpipe-art" \
    "git+https://github.com/esploro-group/regllm#subdirectory=integrations/openpipe-art"
# or, from a checkout of this repository
uv pip install openpipe-art -e . -e integrations/openpipe-art
```

## Try it locally

No account, credentials or GPU are needed. From a checkout of this repository:

```bash
uv run --locked python -I -m pytest tests/test_environments_smoke.py -v -k openpipe_art
```

This builds the example corpus, scores it with fake policies through this
integration's reward path and checks every reward against
`regllm.graders.grade`. If ART is installed in the same environment, it also
runs through ART's own types.

## Train

```bash
regllm build examples/corpus -o out

# Hosted: W&B Training (Serverless RL). Needs a W&B account.
export WANDB_API_KEY=...
python -m regllm_art.train out --base-model Qwen/Qwen3.8-27B --steps 20

# Local GPU: install ART's backend extra first (see ART's README)
python -m regllm_art.train out --backend local --base-model Qwen/Qwen2.5-7B-Instruct
```

Each step samples `--groups-per-step` training records and runs `--group-size`
rollouts of each. It then calls `backend.train(model, groups, learning_rate=...)`.
Every `--eval-every` steps it rolls out the eval split once and logs it as
`val`.

The loop follows ART's `examples/just-the-facts` training script. After
training, score the checkpoint on the held-out split with `regllm eval`.

To use the reward in your own ART loop:

```python
from regllm_art import prompt_messages, score_reply

reward, metrics = score_reply(record, reply_text)
```
