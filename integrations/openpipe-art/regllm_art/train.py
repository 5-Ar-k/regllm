"""Train on regllm records with OpenPipe ART (GRPO), rewarded by regllm's grader.

Each rollout asks the model one record's prompt, appends its reply to an
``art.Trajectory`` and sets ``reward = grade(record, reply).score``, with the
citation, grounding and verdict components in ``metrics``. Groups of rollouts
per record go to ``backend.train``.

Backends:

* ``--backend serverless`` (default): W&B Training (Serverless RL). Needs a W&B
  account and ``WANDB_API_KEY``.
* ``--backend local``: ART's ``LocalBackend`` on your own GPU (install ART's
  backend extra).

Usage::

    python -m regllm_art.train out --base-model Qwen/Qwen3.8-27B --steps 20
"""

from __future__ import annotations

import argparse
import asyncio
import random
from collections.abc import Sequence

import art

from regllm.environments import load_split
from regllm.schema import Record
from regllm_art import prompt_messages, score_reply


def trajectory_for(record: Record, choice) -> art.Trajectory:
    """Build the scored trajectory for one completion choice."""
    reply = choice.message.content or ""
    reward, metrics = score_reply(record, reply)
    return art.Trajectory(
        messages_and_choices=[*prompt_messages(record), choice],
        reward=reward,
        metrics=metrics,
        metadata={"record_id": record.id, "task": record.task},
    )


async def rollout(model: art.Model, record: Record, max_tokens: int = 512) -> art.Trajectory:
    client = model.openai_client()
    completion = await client.chat.completions.create(
        model=model.get_inference_name(),
        messages=prompt_messages(record),
        max_completion_tokens=max_tokens,
    )
    return trajectory_for(record, completion.choices[0])


async def train(args: argparse.Namespace) -> None:
    train_records = load_split(args.records, "train")
    eval_records = load_split(args.records, "eval")
    if not train_records:
        raise SystemExit(f"no train records in {args.records}")

    model = art.TrainableModel(name=args.name, project=args.project, base_model=args.base_model)
    if args.backend == "serverless":
        from art.serverless.backend import ServerlessBackend

        backend = ServerlessBackend()
    else:
        from art.local import LocalBackend

        backend = LocalBackend()
    await model.register(backend)

    rng = random.Random(args.seed)
    for step in range(await model.get_step(), args.steps):
        if eval_records and args.eval_every and step % args.eval_every == 0:
            val = await art.gather_trajectory_groups(
                art.TrajectoryGroup([rollout(model, r, args.max_tokens)]) for r in eval_records
            )
            await model.log(val, split="val")
        batch = rng.sample(train_records, min(args.groups_per_step, len(train_records)))
        groups = await art.gather_trajectory_groups(
            art.TrajectoryGroup(rollout(model, r, args.max_tokens) for _ in range(args.group_size))
            for r in batch
        )
        result = await backend.train(model, groups, learning_rate=args.learning_rate)
        await model.log(groups, metrics=result.metrics, step=result.step, split="train")


def main(argv: Sequence[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m regllm_art.train")
    p.add_argument("records", help="regllm build output directory or records.jsonl")
    p.add_argument("--base-model", default="Qwen/Qwen3.8-27B")
    p.add_argument("--project", default="regllm")
    p.add_argument("--name", default="regllm-001")
    p.add_argument("--backend", choices=("serverless", "local"), default="serverless")
    p.add_argument("--steps", type=int, default=20)
    p.add_argument("--groups-per-step", type=int, default=8)
    p.add_argument("--group-size", type=int, default=8)
    p.add_argument("--learning-rate", type=float, default=5e-6)
    p.add_argument("--max-tokens", type=int, default=512)
    p.add_argument("--eval-every", type=int, default=5)
    p.add_argument("--seed", type=int, default=0)
    asyncio.run(train(p.parse_args(argv)))


if __name__ == "__main__":
    main()
