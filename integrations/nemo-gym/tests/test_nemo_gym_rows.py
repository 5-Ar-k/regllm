import json
from pathlib import Path

import yaml

from regllm.environments import load_split
from regllm.export.scoring_source import load_module
from regllm.graders import grade
from regllm.schema import Record

HERE = Path(__file__).resolve().parent.parent


def test_make_data_writes_gym_rows_and_scoring_core(records_dir, tmp_path, script):
    make_data = script("nemo-gym/make_data.py", "regllm_nemo_make_data_test")
    counts = make_data.make_data(records_dir, tmp_path)
    train = load_split(records_dir, "train")
    evals = load_split(records_dir, "eval")
    assert counts == {
        "train.jsonl": len(train),
        "validation.jsonl": len(evals),
        "example.jsonl": min(5, len(train)),
    }
    rows = [json.loads(x) for x in (tmp_path / "data" / "train.jsonl").read_text().splitlines()]
    for row, record in zip(rows, train, strict=True):
        assert row["responses_create_params"]["input"] == record.messages
        assert row["agent_ref"] == {"type": "responses_api_agents", "name": "regllm_simple_agent"}
        assert row["citations"] == record.citations
        assert Record.from_dict(row["regllm_record"]) == record

    core = load_module((tmp_path / "regllm_scoring_core.py").read_text(), "regllm_core_t")
    for record in train:
        got = core.score(record.task, record.reference, record.citations, "Yes.")
        assert got["score"] == grade(record, "Yes.").score


def test_resources_server_config_names_match():
    cfg = yaml.safe_load((HERE / "resources_server/regllm/configs/regllm.yaml").read_text())
    server = cfg["regllm"]["resources_servers"]["regllm"]
    assert server["entrypoint"] == "app.py" and server["domain"] == "knowledge"
    agent = cfg["regllm_simple_agent"]["responses_api_agents"]["simple_agent"]
    assert agent["resources_server"]["name"] == "regllm"
    assert {d["type"] for d in agent["datasets"]} == {"train", "validation", "example"}


def test_verifiers_agent_config_loads_regllm_env():
    cfg = yaml.safe_load((HERE / "verifiers_agent/regllm.yaml").read_text())
    agent = cfg["verifiers_agent"]["responses_api_agents"]["verifiers_agent"]
    assert agent["vf_env_id"] == "regllm-env"
    assert "records_path" in agent["vf_env_args"]
