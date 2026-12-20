# Push exported files into your Azure tenant

regllm writes the files. You upload them to your Azure AI Foundry resource and
start the job with the OpenAI SDK, the portal or the Azure CLI. Each export
directory has a `README.md` with the full steps for that target.

Vendor facts on this page were checked against Microsoft documentation in
December 2026. Items we could not confirm are marked **unverified**.

## Choose a training type and region first

Foundry offers four training types
([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)):

| Training type | Where training runs | Data residency |
| --- | --- | --- |
| Standard | In your Foundry resource's region | Microsoft states it provides data residency guarantees |
| Data zone | Within a data zone. Only the US data zone was supported when we checked | Within the zone |
| Global | Wherever capacity is; data and weights are copied to that region | No residency guarantee |
| Developer | Wherever capacity is | No residency guarantee |

| Jurisdiction | Azure region exists | Fine-tuning available there |
| --- | --- | --- |
| UAE | UAE North | Global training only, and only for some open-weight models (no GPT models listed) |
| Saudi Arabia | Saudi Arabia East was shown as preview / coming soon | Check your vendor's region list |
| India | Central India, South India, West India and others | Global training lists South India |
| Brazil | Brazil South | Global training |
| Japan | Japan East, Japan West | Global training lists Japan East |
| Singapore | Southeast Asia | Global training |
| EU | Many, for example Sweden Central, West Europe, Germany West Central | Global training in several EU regions |
| UK | UK South, UK West | Global training lists UK South |

Sources: [Azure regions list](https://learn.microsoft.com/azure/reliability/regions-list),
[fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview).
The page lists Standard (data-resident) training regions separately and we
could not confirm them: **unverified**. If you need in-region training, check
the Standard training region list for your model before you start. Model
availability differs by region.

## Which target to export

| Goal | Target | Files |
| --- | --- | --- |
| Supervised fine-tuning | `azure-foundry-sft` | `train.jsonl`, `validation.jsonl` (OpenAI chat format) |
| Preference tuning (DPO) | `azure-foundry-dpo` | `train.jsonl`, `validation.jsonl` |
| Reinforcement fine-tuning with regllm's grader | `azure-foundry-rft` | `train.jsonl`, `validation.jsonl`, `grader.json`, `grader_score_model.json` |

## 1. Upload with the OpenAI SDK (as in the export README)

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://<resource>.openai.azure.com/openai/v1/",
    api_key=os.environ["AZURE_OPENAI_API_KEY"],  # or your standard secret source
)
train = client.files.create(file=open("train.jsonl", "rb"), purpose="fine-tune")
valid = client.files.create(file=open("validation.jsonl", "rb"), purpose="fine-tune")
```

### Alternative: stage in Blob Storage first

If your policy is that data lands in your own storage account first:

```bash
az storage blob upload --account-name <account> --container-name regllm \
  --name train.jsonl --file export/azure-sft/train.jsonl --auth-mode login
```

Azure documents a files import operation that takes a blob SAS URL as
`content_url` ([Files - Import](https://learn.microsoft.com/rest/api/azureopenai/files/import?view=rest-azureopenai-2024-10-21),
API version 2024-10-21). Whether this works with the `/openai/v1/` endpoint
used above is **unverified**.

## 2. Train

Supervised (from the export README):

```python
job = client.fine_tuning.jobs.create(
    model="gpt-4.1-mini",  # any SFT-capable model in your region
    training_file=train.id,
    validation_file=valid.id,
)
```

Reinforcement fine-tuning with the regllm grader:

```python
import json

grader = json.load(open("grader.json"))
client.fine_tuning.alpha.graders.validate(grader=grader)
job = client.fine_tuning.jobs.create(
    model="o4-mini",  # an RFT-capable model in your region
    training_file=train.id,
    validation_file=valid.id,
    extra_body={"method": {"type": "reinforcement", "reinforcement": {"grader": grader}}},
)
```

`grader.json` is a `python` grader. It runs inside Foundry without network
access and gives the same score as `regllm eval`.
`grader_score_model.json` is an alternative in which a model judges the
answer; it is not deterministic.

The portal (Build > Fine-tune) and the `azd ai finetuning` extension are also
described in the export README. We did not run them.

## 3. Evaluate

Deploy the tuned model, run it on the eval records, save its answers as
`{"id": "<regllm id>", "answer": "..."}` lines, then:

```bash
regllm eval predictions.jsonl --records out/records
```
