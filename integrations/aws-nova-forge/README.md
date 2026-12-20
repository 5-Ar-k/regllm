# regllm on AWS Nova Forge multi-turn RL (SageMaker HyperPod)

A community integration by esploro-group. It is not an AWS sample and AWS
does not endorse it.

[aws-samples/sample-nova-multi-turn-rl-infra](https://github.com/aws-samples/sample-nova-multi-turn-rl-infra)
deploys Nova Forge multi-turn reinforcement fine-tuning on SageMaker HyperPod.
It lets you bring your own reward environment. That environment is a verifiers
environment in `custom-environments/<env-id>/` with a `load_environment()`
function. `bundle.py` builds that directory from your regllm records. The reward
is `regllm.graders.grade`, the same deterministic score regllm gives on every
other platform.

## What `bundle.py` produces

```
<sample checkout>/
  custom-environments/regllm-env/
    pyproject.toml              hatchling; packages regllm_env and regllm
    regllm_env/regllm_env.py    def load_environment(**kwargs): the verifiers SingleTurnEnv
    regllm_env/__init__.py      re-exports load_environment
    regllm_env/data/records.jsonl
    regllm/                     a copy of the regllm package, so no GitHub access is needed
  training-data.jsonl           train split: {"id", "metadata": {"prompt", "answer", "task", "info"}}
  eval-data.jsonl               eval split, same format
```

This layout follows the sample's `custom-environments/my-custom-env` and the
checks the Nova Forge SDK runs before upload:

- `pyproject.toml` is present.
- `def load_environment` sits in a non-dunder `.py` file inside the
  `<env_id with - replaced by _>/` folder.

The SDK installs the directory with
`pip install -e ./regllm-env --find-links wheelhouse` and supplies `verifiers`
itself. `load_environment()` is called with no arguments, so it reads the
bundled records.

Each `info` holds the record id, the citations and the full record JSON. A reward
can therefore always be traced back to the provisions and source hashes it was
graded against.

## Try it locally

No account, credentials or GPU are needed. From a checkout of this repository:

```bash
uv run --locked python -I -m pytest tests/test_environments_smoke.py -v -k nova_forge
```

This builds the example corpus and bundles it. It then loads the bundled
environment module the way the reward workers do, with no arguments. Finally it
scores the `training-data.jsonl` rows with fake policies and checks every
reward against `regllm.graders.grade`.

## Steps

```bash
# 1. Records
regllm build examples/corpus -o out

# 2. The environment and training data, written into your clone of the sample
git clone https://github.com/aws-samples/sample-nova-multi-turn-rl-infra
python integrations/aws-nova-forge/bundle.py out --dest sample-nova-multi-turn-rl-infra

# 3. In sample-nova-multi-turn-rl-infra/cdk.json set:
#      "use_custom_env": "true", "custom_env_id": "regllm-env"
#    plus the required project_tag and sdk_resource_prefix (see the sample's README)
cd sample-nova-multi-turn-rl-infra
cdk deploy --require-approval never

# 4. Upload the training data. The upload starts the pipeline.
aws s3 cp training-data.jsonl s3://BUCKET_NAME/training-data/training-data.jsonl
```

After training, deploy or download the model and score it on the held-out
split with `regllm eval`.

You need an AWS account with Nova Forge access and HyperPod quota
(`ml.p5.48xlarge` by default). Deployment and training cost money, and none of
it runs from this repository.

## Lambda-based RFT (Bedrock and SageMaker AI)

Bedrock reinforcement fine-tuning and SageMaker AI's Nova RL score rollouts
with a reward Lambda instead of a verifiers environment:
`[{id, messages, metadata}]` in, `[{id, aggregate_reward_score, metrics_list}]`
out. regllm's Bedrock grader Lambda (from the export integration) implements
that contract with the same `grade` function. Use it for those services. This
directory covers only the HyperPod bring-your-own-environment path.

## Not yet verified

We checked the layout against the sample at commit `5a60e86` and against the
`amzn-nova-forge` 1.4.11 validator and data schema. We also installed the bundle
with plain `pip` and loaded it with verifiers 0.1.9.

We have not run a real deployment. The starter kit ships its own verifiers
build, and we have not seen it.
