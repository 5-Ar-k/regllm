# Push exported files into your Google Cloud project

regllm writes the files. You copy them to Cloud Storage and start a Vertex AI
tuning job with `gcloud`, the `google-genai` SDK or the console. Each export
directory has a `README.md` with the full steps for that target.

Vendor facts on this page were checked against Google Cloud documentation in
December 2026. Items we could not confirm are marked **unverified**.

## Choose a location first

| Fact | Source |
| --- | --- |
| Gemini 3.x tuning runs on the `us` and `eu` multi-region endpoints only | [Gemini supervised tuning](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/gemini-supervised-tuning) |
| Gemini 2.5 and earlier: tune in `us-central1` | Same page |
| "During tuning, computation could be offloaded to other `US` or `EU` regions" | Same page |
| Google Cloud has regions in Saudi Arabia (me-central2, Dammam, with its own access terms), India (asia-south1, asia-south2), Brazil (southamerica-east1), Japan (asia-northeast1, asia-northeast2), Singapore (asia-southeast1), the EU (several) and the UK (europe-west2). We found no UAE region on the list; check your vendor's region list | [Regions and zones](https://docs.cloud.google.com/compute/docs/regions-zones) |

**What this means for data residency.** EU firms can keep tuning in the `eu`
multi-region. Firms elsewhere can keep their buckets in-country, but Gemini
tuning itself runs in the US or EU. If that is not allowed, train an
open-weight model on your own compute in your region; see
[deploy-on-prem.md](deploy-on-prem.md).

## Which target to export

| Goal | Target | Files |
| --- | --- | --- |
| Supervised tuning | `vertex-gemini` | `train.jsonl`, `validation.jsonl` |
| Preference tuning | `vertex-gemini-preference` | `train.jsonl`, `validation.jsonl` |
| Reinforcement tuning (pre-GA) | `vertex-gemini-rlft` | `train.jsonl`, `validation.jsonl`, `reward.py`, `cloud_run/` |

## 1. Upload the data

```bash
regllm export out/records --to vertex-gemini -o export/vertex-sft
gcloud storage buckets create gs://<bucket> --location=<location>
gcloud storage cp export/vertex-sft/train.jsonl export/vertex-sft/validation.jsonl gs://<bucket>/regllm/
```

## 2. Supervised tuning

With `gcloud` ([reference](https://docs.cloud.google.com/sdk/gcloud/reference/ai/tuning-jobs/create)):

```bash
gcloud ai tuning-jobs create --region=us-central1 \
  --source-model=<gemini-2.5-model> \
  --training-dataset-uri=gs://<bucket>/regllm/train.jsonl \
  --validation-dataset-uri=gs://<bucket>/regllm/validation.jsonl \
  --tuned-model-display-name=regllm-gemini
```

Whether `gcloud ai tuning-jobs create` accepts the `us` / `eu` multi-region
locations used by Gemini 3.x is **unverified**. For those models, use the
`google-genai` SDK call in the export README with the location the tuning page
gives, or the REST endpoint
`https://aiplatform.<us|eu>.rep.googleapis.com/v1/projects/<project>/locations/<us|eu>/tuningJobs`.

Preference tuning uses the same SDK call with `method="PREFERENCE_TUNING"`
(see the export README).

## 3. Reinforcement tuning (pre-GA)

Google documents the data and reward contracts but not the job API field
names, so the export README uses the console: Vertex AI > Tuning > Create
tuned model > Reinforcement learning. Upload `reward.py` as a code execution
reward, or deploy the reward as a private Cloud Run service:

```bash
gcloud run deploy regllm-reward --source export/vertex-rlft/cloud_run \
  --region <region> --no-allow-unauthenticated
```

The export README says to grant the Secure Fine Tuning Service Agent
`roles/run.invoker` on the service. We have not checked that step against
Google's documentation: **unverified**.

## 4. Evaluate

Call the tuned endpoint on the eval records, save its answers as
`{"id": "<regllm id>", "answer": "..."}` lines, then:

```bash
regllm eval predictions.jsonl --records out/records
```
