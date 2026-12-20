# Push exported files into your AWS account

regllm writes the files. You upload them and start the job with the AWS CLI
or SDK, under your own IAM roles. Each export directory also has a
`README.md` with the full steps for that target.

Vendor facts on this page were checked against AWS documentation in December
2026. Items we could not confirm are marked **unverified**.

## Choose a region first

| Fact | Source |
| --- | --- |
| Bedrock model customization (fine-tuning) is offered only in **us-east-1** and **us-west-2**, depending on the model | [Supported models and Regions for model customization](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-model-supported.html) |
| Bedrock reinforcement fine-tuning: Nova 2 Lite in us-east-1; gpt-oss-20B and Qwen3 32B in us-west-2 | [Reinforcement fine-tuning](https://docs.aws.amazon.com/bedrock/latest/userguide/reinforcement-fine-tuning.html) |
| AWS has Regions in the UAE (me-central-1), India (ap-south-1, ap-south-2), Brazil (sa-east-1), Japan (ap-northeast-1, ap-northeast-3), Singapore (ap-southeast-1), the EU (several) and the UK (eu-west-2). We found no AWS Region in Saudi Arabia on the list; check your vendor's region list | [AWS Regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html) |

**What this means for data residency.** You can run regllm and keep the files
in an S3 bucket in your own jurisdiction. Training on Bedrock means the data
is used in a US region. If your rules do not allow that, train on your own
compute in your region instead; see [deploy-on-prem.md](deploy-on-prem.md).
Whether Amazon SageMaker AI Nova recipes run in your region is **unverified**;
check your vendor's region list.

## Which target to export

| Goal | Target | Files |
| --- | --- | --- |
| Supervised fine-tuning of Nova (and Llama 3.2/3.3) | `bedrock-nova` | `sft_train.jsonl`, `sft_validation.jsonl`, `dpo_*.jsonl`, `lambda_grader/` |
| Supervised fine-tuning of Llama 3.1 or Titan | `bedrock-prompt-completion` | `train.jsonl`, `validation.jsonl` |
| Reinforcement fine-tuning with regllm's grader | `bedrock-rft` (needs at least 100 training records) | `train.jsonl`, `validation.jsonl`, `lambda_grader/` |

## 1. Upload the data

```bash
regllm export out/records --to bedrock-nova -o export/nova
aws s3 cp export/nova/sft_train.jsonl s3://<bucket>/regllm/sft_train.jsonl
aws s3 cp export/nova/sft_validation.jsonl s3://<bucket>/regllm/sft_validation.jsonl
```

Keep `export/nova/provenance.jsonl` with your records of the job.

## 2. Supervised fine-tuning

```bash
aws bedrock create-model-customization-job --region us-east-1 \
  --job-name regllm-nova-sft --custom-model-name regllm-nova-lite \
  --role-arn arn:aws:iam::<account>:role/<bedrock-customization-role> \
  --base-model-identifier amazon.nova-lite-v1:0:300k \
  --customization-type FINE_TUNING \
  --training-data-config '{"s3Uri": "s3://<bucket>/regllm/sft_train.jsonl"}' \
  --validation-data-config 'validators=[{s3Uri=s3://<bucket>/regllm/sft_validation.jsonl}]' \
  --output-data-config s3Uri=s3://<bucket>/regllm/output/ \
  --hyper-parameters epochCount=2

aws bedrock get-model-customization-job --job-identifier <job-arn>
```

Flags are from the [AWS CLI reference](https://docs.aws.amazon.com/cli/latest/reference/bedrock/create-model-customization-job.html).
The reference shows only the JSON form for `--training-data-config`, so this
page uses JSON there.

## 3. Reinforcement fine-tuning with the regllm grader

Deploy the generated reward Lambda in your account:

```bash
regllm export out/records --to bedrock-rft -o export/rft
cd export/rft/lambda_grader && zip -r ../grader.zip . && cd -
aws lambda create-function --function-name regllm-grader --runtime python3.12 \
  --handler handler.lambda_handler --zip-file fileb://export/rft/grader.zip \
  --timeout 900 --role arn:aws:iam::<account>:role/<lambda-execution-role>
```

`handler.py` is deterministic and makes no network calls. It needs only the
basic Lambda execution role.

Let Bedrock call it. AWS documents that the **model customization service
role** needs `lambda:InvokeFunction` on the reward function
([RFT access and security](https://docs.aws.amazon.com/bedrock/latest/userguide/rft-access-security.html)):

```json
{"Effect": "Allow", "Action": ["lambda:InvokeFunction"],
 "Resource": ["arn:aws:lambda:us-east-1:<account>:function:regllm-grader"]}
```

Start the job (Nova 2 Lite, us-east-1):

```bash
aws s3 cp export/rft/train.jsonl s3://<bucket>/regllm/rft_train.jsonl
aws bedrock create-model-customization-job --region us-east-1 \
  --job-name regllm-rft --custom-model-name regllm-nova-rft \
  --role-arn arn:aws:iam::<account>:role/<bedrock-customization-role> \
  --base-model-identifier amazon.nova-2-lite-v1:0:256k \
  --customization-type REINFORCEMENT_FINE_TUNING \
  --training-data-config '{"s3Uri": "s3://<bucket>/regllm/rft_train.jsonl"}' \
  --output-data-config s3Uri=s3://<bucket>/regllm/output/ \
  --customization-config '{"rftConfig": {"graderConfig": {"lambdaGrader": {"lambdaArn": "arn:aws:lambda:us-east-1:<account>:function:regllm-grader"}}}}'
```

The export's `README.md` shows the same call in Python (boto3), and the
OpenAI-compatible route for gpt-oss-20B and Qwen3 32B in us-west-2.

**Optional model-judged grader.** `rlaif_handler.py` asks a Bedrock model to
score each answer. Deploy it with `--handler rlaif_handler.lambda_handler` and
`--environment Variables={JUDGE_MODEL_ID=<bedrock-model-id>}`. Its execution
role then also needs `bedrock:InvokeModel`. It is not deterministic. See
[security-review.md](security-review.md#grader-limits).

## Network controls

| Control | Source |
| --- | --- |
| Reach Bedrock through an interface VPC endpoint (`com.amazonaws.<region>.bedrock`, `bedrock-runtime` and others) | [Interface VPC endpoints](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html) |
| Run a customization job inside your VPC with `--vpc-config` (subnets and security groups); AWS recommends an S3 VPC endpoint for the data | [Model customization access and security](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-model-job-access-security.html) |

## 4. Evaluate

Run the custom model on the eval records, save its answers as
`{"id": "<regllm id>", "answer": "..."}` lines, then score locally:

```bash
regllm eval predictions.jsonl --records out/records
```
