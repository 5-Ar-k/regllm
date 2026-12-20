"""RL on regllm records with tinker-cookbook, rewarded by regllm's grader.

Run (needs tinker-cookbook installed and ``TINKER_API_KEY`` set)::

    python -m regllm_tinker.train_rl records_path=out model_name=Qwen/Qwen3.5-4B

Arguments use the cookbook's ``key=value`` CLI (chz). It follows the cookbook's
``recipes/rubric/train.py`` layout: a small ``CLIConfig`` converted into
``tinker_cookbook.rl.train.Config``.
"""

from __future__ import annotations

import asyncio
from datetime import datetime

import chz
from tinker_cookbook import cli_utils, model_info
from tinker_cookbook.rl import train

from regllm_tinker.env import RegllmDatasetBuilder


@chz.chz
class CLIConfig:
    records_path: str = "out"
    model_name: str = "Qwen/Qwen3.5-4B"
    renderer_name: str | None = None
    lora_rank: int = 32
    group_size: int = 8
    groups_per_batch: int = 32
    learning_rate: float = 1e-5
    max_tokens: int = 512
    eval_every: int = 5
    save_every: int = 10
    max_steps: int | None = None
    seed: int = 0
    log_path: str | None = None
    wandb_project: str | None = None
    wandb_name: str | None = None
    behavior_if_log_dir_exists: cli_utils.LogdirBehavior = "ask"


def build_config(cli: CLIConfig) -> train.Config:
    renderer_name = cli.renderer_name or model_info.get_recommended_renderer_name(cli.model_name)
    run_name = (
        f"regllm-{cli.model_name.replace('/', '-')}-{cli.group_size}group-"
        f"{datetime.now().strftime('%Y-%m-%d-%H-%M')}"
    )
    return train.Config(
        learning_rate=cli.learning_rate,
        dataset_builder=RegllmDatasetBuilder(
            records_path=cli.records_path,
            batch_size=cli.groups_per_batch,
            group_size=cli.group_size,
            model_name_for_tokenizer=cli.model_name,
            renderer_name=renderer_name,
            seed=cli.seed,
        ),
        model_name=cli.model_name,
        recipe_name="regllm_rl",
        renderer_name=renderer_name,
        lora_rank=cli.lora_rank,
        max_tokens=cli.max_tokens,
        eval_every=cli.eval_every,
        save_every=cli.save_every,
        max_steps=cli.max_steps,
        log_path=cli.log_path or cli_utils.runs_path("regllm_rl", run_name),
        wandb_project=cli.wandb_project,
        wandb_name=cli.wandb_name or run_name,
    )


async def cli_main(cli: CLIConfig) -> None:
    config = build_config(cli)
    cli_utils.check_log_dir(config.log_path, behavior_if_exists=cli.behavior_if_log_dir_exists)
    await train.main(config)


if __name__ == "__main__":
    asyncio.run(cli_main(chz.entrypoint(CLIConfig)))
