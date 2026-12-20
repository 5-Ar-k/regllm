# regllm on Thinking Machines Tinker

A community integration by esploro-group. Not an official Thinking Machines
package.

Tinker runs your training loop on its hosted GPUs, and
[tinker-cookbook](https://github.com/thinking-machines-lab/tinker-cookbook) holds
the recipes. regllm gives you four ways in. All of them start from
`regllm build`.

| Route | Reward | What you run |
| --- | --- | --- |
| Verifiable RL, native `Env` | `regllm.graders.grade` (deterministic) | `python -m regllm_tinker.train_rl` |
| Verifiable RL, via verifiers | `regllm.graders.grade` (deterministic) | the cookbook's `recipes.verifiers_rl.train` with `vf_env_id=regllm-env` |
| SFT | n/a (reference answers) | `FromConversationFileBuilder` on `sft_train.jsonl` |
| Rubric RL (draft) | a grader LLM scores rubric items | the cookbook's `recipes.rubric.train` on `rubric_train.jsonl` |

You need a Tinker account and `TINKER_API_KEY` to train. Nothing here calls
Tinker on its own.

## Install

In the environment where tinker-cookbook is installed:

```bash
uv pip install "git+https://github.com/esploro-group/regllm#subdirectory=integrations/tinker"
# or, from a checkout of this repository
uv pip install -e . -e integrations/tinker
```

## Try it locally

No account, credentials or GPU are needed. From a checkout of this repository:

```bash
uv run --locked python -I -m pytest tests/test_environments_smoke.py -v -k tinker
```

This builds the example corpus, scores it with fake policies through this
integration's reward path and checks every reward against
`regllm.graders.grade`. If tinker-cookbook is installed in the same environment, it also
runs through tinker-cookbook's own types.

## 1. Build records

```bash
regllm build examples/corpus -o out
```

## 2a. Verifiable RL with the native Env

`regllm_tinker.env.RegllmEnv` is a single-turn cookbook `Env`. Its
`step()` returns `StepResult(reward=grade(record, reply).score)`, and the
citation, grounding and verdict scores go into `metrics`.
`RegllmDatasetBuilder` trains on the `train` split and tests on the `eval` split.

```bash
python -m regllm_tinker.train_rl records_path=out model_name=Qwen/Qwen3.5-4B \
    group_size=8 groups_per_batch=32 max_tokens=512
```

## 2b. Verifiable RL through the verifiers environment

```bash
uv pip install "git+https://github.com/esploro-group/regllm#subdirectory=integrations/verifiers"
python -m tinker_cookbook.recipes.verifiers_rl.train \
    vf_env_id=regllm-env vf_env_args='{"records_path": "out"}'
python -m tinker_cookbook.recipes.verifiers_rl.evaluate \
    vf_env_id=regllm-env vf_env_args='{"records_path": "out"}'
```

tinker-cookbook's `verifiers` extra pins `verifiers>=0.1.9,<0.1.10`. regllm-env
is tested against verifiers 0.1.9.

## 2c. SFT

```bash
regllm-tinker export out -o tinker_data
```

This writes `sft_train.jsonl` and `sft_eval.jsonl`. Each line is
`{"messages": [...]}`: the prompt turns followed by the reference answer as the
assistant turn. To use it as the dataset in any supervised cookbook recipe (see
`tinker_cookbook/recipes/sl_basic.py`):

```python
from regllm_tinker.sft import dataset_builder

dataset = dataset_builder(
    "tinker_data/sft_train.jsonl",
    model_name="Qwen/Qwen3.5-4B",
    renderer_name="qwen3_5",
)
# This is tinker_cookbook.supervised.data.FromConversationFileBuilder(...)
```

## 2d. Rubric RL (draft)

`regllm-tinker export` also writes `rubric_train.jsonl` and `rubric_test.jsonl`
in the cookbook's `RubricBasedDatapoint` format, `{convo, rubric_items}`. Each
record gets these rubric items:

- a verdict item, for compliance checks only
- a citation item
- a grounding item that includes the reference answer

```bash
python -m tinker_cookbook.recipes.rubric.train \
    train_jsonl_path=tinker_data/rubric_train.jsonl \
    test_jsonl_path=tinker_data/rubric_test.jsonl
```

A grader LLM produces these rewards, so they are not the deterministic regllm
score. Check the trained model with `regllm eval`, which uses the deterministic
grader.

## Other services that run Tinker-style loops

Together AI's post-training and Microsoft Foundry's Programmed Training
(preview) both describe Tinker-compatible Python training loops. We have not run
regllm on either service, so [docs/environments.md](../../docs/environments.md)
lists them as Planned.
