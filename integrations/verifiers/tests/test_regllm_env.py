import contextlib
import inspect

import pytest
from regllm_env import (
    ENV_ID,
    RECORDS_ENV_VAR,
    build_rows,
    make_reward_funcs,
    resolve_records_path,
)

from regllm.environments import RecordIndex, load_split, record_from_json
from regllm.graders import grade

REPLIES = [
    None,  # the reference answer itself
    "No. This is not permitted.",
    "Yes. It is fine.",
    "I do not know.",
    "",
]


def _reply(record, reply):
    return record.reference if reply is None else reply


def test_env_id_maps_to_module_name():
    # verifiers.load_environment imports env_id.replace("-", "_")
    assert ENV_ID.replace("-", "_") == "regllm_env"


def test_rows_preserve_citations_and_split(records_dir):
    for split in ("train", "eval"):
        records = load_split(records_dir, split)
        rows = build_rows(records)
        assert len(rows) == len(records)
        for record, row in zip(records, rows, strict=True):
            assert row["info"]["citations"] == record.citations
            assert row["info"]["split"] == split
            assert row["info"]["record_id"] == record.id
            assert row["prompt"] == record.messages
            assert row["answer"] == record.reference
            rebuilt = record_from_json(row["info"]["record"])
            assert rebuilt.provenance == record.provenance


def test_train_and_eval_rows_cite_disjoint_provisions(records_dir):
    cites = {
        split: {
            c
            for row in build_rows(load_split(records_dir, split))
            for c in row["info"]["citations"]
        }
        for split in ("train", "eval")
    }
    assert cites["train"] and cites["eval"]
    assert not cites["train"] & cites["eval"]


def test_reward_weights_score_only():
    funcs = make_reward_funcs(RecordIndex([]))
    names = [f.__name__ for f, _ in funcs]
    assert names == ["regllm_score", "citation", "grounding", "verdict"]
    assert [w for _, w in funcs] == [1.0, 0.0, 0.0, 0.0]


@pytest.mark.parametrize("reply", REPLIES)
def test_rewards_equal_grade(records_dir, reply):
    records = load_split(records_dir, "all")
    funcs = dict((f.__name__, f) for f, _ in make_reward_funcs(RecordIndex(records)))
    for record, row in zip(records, build_rows(records), strict=True):
        text = _reply(record, reply)
        g = grade(record, text)
        completion = [{"role": "assistant", "content": text}]
        kwargs = {"prompt": row["prompt"], "info": row["info"], "answer": row["answer"]}
        assert funcs["regllm_score"](completion, **kwargs) == g.score
        assert funcs["citation"](completion, **kwargs) == g.citation
        assert funcs["grounding"](completion, **kwargs) == g.grounding
        assert funcs["verdict"](completion, **kwargs) == (g.verdict or 0.0)


def test_rewards_find_record_without_info(records_dir):
    records = load_split(records_dir, "train")
    score = make_reward_funcs(RecordIndex(records))[0][0]
    record = records[0]
    completion = [{"role": "assistant", "content": record.reference}]
    assert (
        score(completion, prompt=record.messages, info={}) == grade(record, record.reference).score
    )


def test_resolve_records_path_order(tmp_path, monkeypatch):
    monkeypatch.delenv(RECORDS_ENV_VAR, raising=False)
    with pytest.raises(ValueError, match="records_path"):
        resolve_records_path()
    monkeypatch.setenv(RECORDS_ENV_VAR, str(tmp_path / "env"))
    assert resolve_records_path() == tmp_path / "env"
    assert resolve_records_path(tmp_path / "arg") == tmp_path / "arg"


def test_with_verifiers_library(records_dir):
    """Loads and scores through the real library when it is installed."""
    vf = pytest.importorskip("verifiers")
    if not hasattr(vf, "load_environment"):
        # A bare integrations/verifiers directory on sys.path imports as an empty
        # namespace package; newer verifiers builds without the classic API too.
        pytest.skip("the classic verifiers API (load_environment) is not installed")
    pytest.importorskip("datasets")
    import asyncio

    env = vf.load_environment(ENV_ID, records_path=str(records_dir))
    assert isinstance(env, vf.SingleTurnEnv)
    assert len(env.dataset) == len(load_split(records_dir, "train"))
    assert len(env.eval_dataset) == len(load_split(records_dir, "eval"))

    row = env.dataset[0]
    record = record_from_json(row["info"]["record"])
    state = {
        "prompt": row["prompt"],
        "completion": [{"role": "assistant", "content": "Yes."}],
        "answer": row["answer"],
        "task": row["task"],
        "info": row["info"],
        "example_id": 0,
        "timing": {"generation_ms": 0, "scoring_ms": 0, "total_ms": 0},
        "trajectory": [],
        "responses": [],
    }
    params = inspect.signature(env.rubric.score_rollout).parameters
    args = (state, contextlib.nullcontext()) if "score_sem" in params else (state,)
    asyncio.run(env.rubric.score_rollout(*args))
    assert state["reward"] == grade(record, "Yes.").score
    assert state["metrics"]["citation"] == grade(record, "Yes.").citation
