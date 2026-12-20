"""A native tinker-cookbook RL environment scored by regllm's grader.

``RegllmEnv`` is a single-turn ``tinker_cookbook.rl.types.Env``. It renders the
record's own prompt, parses the policy's reply with the renderer and returns
``StepResult(reward=grade(record, reply).score)``. The citation, grounding and
verdict components go into ``metrics``. ``RegllmDatasetBuilder`` is an
``RLDatasetBuilder`` you can pass as ``dataset_builder`` to
``tinker_cookbook.rl.train.Config``. The train split is used for training and
the eval split for testing.

Importing this module needs tinker-cookbook. The scoring itself is
:func:`score_reply`, which does not.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

import chz
import tinker
from tinker_cookbook import renderers
from tinker_cookbook.rl.types import (
    Action,
    ActionExtra,
    Env,
    EnvGroupBuilder,
    Metrics,
    Observation,
    RLDataset,
    RLDatasetBuilder,
    StepResult,
    Trajectory,
)
from tinker_cookbook.tokenizer_utils import get_tokenizer

from regllm.environments import load_split
from regllm.schema import Record
from regllm_tinker.scoring import score_reply

__all__ = ["RegllmDataset", "RegllmDatasetBuilder", "RegllmEnv", "RegllmGroupBuilder"]


class RegllmEnv(Env):
    """One record, one reply, one deterministic reward."""

    def __init__(self, record: Record, renderer: renderers.Renderer):
        self.record = record
        self.renderer = renderer

    @property
    def stop_condition(self):
        return self.renderer.get_stop_sequences()

    async def initial_observation(self) -> tuple[Observation, object]:
        convo = [dict(m) for m in self.record.messages]
        return self.renderer.build_generation_prompt(convo), self.stop_condition

    async def step(self, action: Action, *, extra: ActionExtra | None = None) -> StepResult:
        message, _termination = self.renderer.parse_response(action)
        reward, metrics = score_reply(self.record, renderers.get_text_content(message))
        return StepResult(
            reward=reward,
            episode_done=True,
            next_observation=tinker.ModelInput.empty(),
            next_stop_condition=self.stop_condition,
            metrics=metrics,
        )


@dataclass(frozen=True)
class RegllmGroupBuilder(EnvGroupBuilder):
    """``group_size`` rollouts of the same record (for GRPO-style advantages)."""

    record: Record
    renderer: renderers.Renderer
    group_size: int

    async def make_envs(self) -> Sequence[Env]:
        return [RegllmEnv(self.record, self.renderer) for _ in range(self.group_size)]

    async def compute_group_rewards(
        self, trajectory_group: list[Trajectory], env_group: Sequence[Env]
    ) -> list[tuple[float, Metrics]]:
        return [(0.0, {}) for _ in trajectory_group]

    def logging_tags(self) -> list[str]:
        return ["regllm", self.record.task]


class RegllmDataset(RLDataset):
    def __init__(
        self,
        records: Sequence[Record],
        batch_size: int,
        group_size: int,
        renderer: renderers.Renderer,
        seed: int | None = 0,
    ):
        self.records = list(records)
        if seed is not None:
            random.Random(seed).shuffle(self.records)
        self.batch_size = batch_size
        self.group_size = group_size
        self.renderer = renderer

    def get_batch(self, index: int) -> Sequence[EnvGroupBuilder]:
        chunk = self.records[index * self.batch_size : (index + 1) * self.batch_size]
        return [RegllmGroupBuilder(r, self.renderer, self.group_size) for r in chunk]

    def __len__(self) -> int:
        return math.ceil(len(self.records) / self.batch_size)


@chz.chz
class RegllmDatasetBuilder(RLDatasetBuilder):
    """Train on the ``train`` split; test on the ``eval`` split with one rollout each."""

    records_path: str
    batch_size: int
    group_size: int
    model_name_for_tokenizer: str
    renderer_name: str
    seed: int = 0

    async def __call__(self) -> tuple[RegllmDataset, RegllmDataset | None]:
        tokenizer = get_tokenizer(self.model_name_for_tokenizer)
        renderer = renderers.get_renderer(self.renderer_name, tokenizer=tokenizer)
        train = load_split(self.records_path, "train")
        if not train:
            raise ValueError(f"no train records in {self.records_path}")
        evals = load_split(self.records_path, "eval")
        train_ds = RegllmDataset(train, self.batch_size, self.group_size, renderer, self.seed)
        test_ds = (
            RegllmDataset(evals, max(1, len(evals)), 1, renderer, seed=None) if evals else None
        )
        return train_ds, test_ds
