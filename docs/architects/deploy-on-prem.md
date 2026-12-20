# Train on your own hardware

Use this route when data may not leave your network or jurisdiction, or when
no managed tuning service runs in your region. regllm writes files for
open-source trainers. Everything runs on GPUs you control, with no cloud
account.

## Which target to export

| Trainer | Target | Files |
| --- | --- | --- |
| Hugging Face TRL, supervised | `trl-sft` | `train.jsonl`, `eval.jsonl` (`messages`) |
| TRL, preference (DPO) | `trl-dpo` | `prompt` / `chosen` / `rejected` rows. Also accepted by NeMo Customizer DPO |
| TRL, reinforcement (GRPO) with regllm's reward | `trl-grpo` | prompts plus `reward.py` |
| Axolotl or Unsloth | `axolotl` | chat JSONL, `axolotl.yml`, Unsloth snippet |
| Evaluation in MLflow | `mlflow` | eval rows plus an MLflow scorer |

## Steps

1. **Build and export on any machine in your network.** No network is
   needed (see [install-offline.md](install-offline.md) for installing
   without internet access).

   ```bash
   regllm build <your-corpus> -o out/records
   regllm export out/records --to trl-grpo -o export/trl-grpo
   ```

2. **Copy the export directory to the training cluster** with your usual
   transfer tool. Keep `provenance.jsonl` with it.

3. **Make the base model available locally.** Copy the weights from your
   internal model store to a local path and pass that path as `model=`.
   On air-gapped machines set these `huggingface_hub` variables
   ([reference](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables)):

   | Variable | Effect |
   | --- | --- |
   | `HF_HUB_OFFLINE=1` | No HTTP calls to the Hugging Face Hub; only cached or local files are used |
   | `HF_HUB_DISABLE_TELEMETRY=1` | Turns off Hugging Face library telemetry |
   | `HF_HOME=/path` | Where the cache and token live |

4. **Train.** The export README has the code. For GRPO with the regllm
   reward:

   ```python
   from datasets import load_dataset
   from trl import GRPOConfig, GRPOTrainer
   from reward import regllm_reward  # export/trl-grpo/reward.py

   data = load_dataset("json", data_files={"train": "train.jsonl"})["train"]
   GRPOTrainer(
       model="/models/<your-base-model>",
       reward_funcs=regllm_reward,
       train_dataset=data,
       args=GRPOConfig(output_dir="regllm-grpo"),
   ).train()
   ```

   For Axolotl: `cd export/axolotl && axolotl train axolotl.yml`.

   `reward.py` is standard-library Python with no network calls. It gives the
   same score as `regllm eval`.

5. **Evaluate.** Generate answers for the eval records, save them as
   `{"id": "<regllm id>", "answer": "..."}` lines, then run
   `regllm eval predictions.jsonl --records out/records`.

## Notes

- regllm does not pin or install TRL, Axolotl, PyTorch or CUDA. Mirror those
  through your usual ML platform process.
- The same TRL files work on managed platforms that run your own training
  code, such as Databricks AI Runtime. See [integrations.md](../integrations.md).
