# SPDX-License-Identifier: MIT
"""Runs inside a NeMo Gym checkout (``gym env test --resources-server regllm``).

The scoring core's parity with ``regllm.graders.grade`` is tested in regllm itself.
"""

from unittest.mock import MagicMock

import pytest

pytest.importorskip("nemo_gym")

from nemo_gym.client import ServerClient  # noqa: E402
from nemo_gym.core import (  # noqa: E402
    NeMoGymResponse,
    NeMoGymResponseCreateParamsNonStreaming,
    NeMoGymResponseOutputMessage,
    NeMoGymResponseOutputText,
)
from resources_servers.regllm.app import (  # noqa: E402
    RegllmResourcesServer,
    RegllmResourcesServerConfig,
    RegllmVerifyRequest,
)
from resources_servers.regllm.scoring import score  # noqa: E402

RECORD = {
    "id": "t",
    "task": "compliance_check",
    "messages": [{"role": "user", "content": "Is it allowed?"}],
    "reference": "No. 17 CFR 240.10b-5 makes it unlawful to employ any device to defraud.",
    "citations": ["17 CFR 240.10b-5"],
    "provenance": {"17 CFR 240.10b-5": "sha256:" + "0" * 64},
}


def _response(text: str) -> NeMoGymResponse:
    return NeMoGymResponse(
        id="test",
        created_at=0.0,
        model="test_model",
        object="response",
        output=[
            NeMoGymResponseOutputMessage(
                id="msg",
                content=[NeMoGymResponseOutputText(annotations=[], text=text, type="output_text")],
                role="assistant",
                status="completed",
                type="message",
            )
        ],
        parallel_tool_calls=False,
        tool_choice="none",
        tools=[],
    )


@pytest.mark.parametrize("reply", ["No. 17 CFR 240.10b-5 makes it unlawful.", "Yes, fine.", ""])
async def test_verify_matches_scoring_core(reply):
    config = RegllmResourcesServerConfig(host="0.0.0.0", port=8080, entrypoint="", name="")
    server = RegllmResourcesServer(config=config, server_client=MagicMock(spec=ServerClient))
    body = RegllmVerifyRequest(
        responses_create_params=NeMoGymResponseCreateParamsNonStreaming(
            input=[{"role": "user", "content": "Is it allowed?"}]
        ),
        response=_response(reply),
        regllm_record=RECORD,
    )
    result = await server.verify(body)
    expected = score(RECORD["task"], RECORD["reference"], RECORD["citations"], reply)
    assert result.reward == expected["score"]
    assert result.citation == expected["citation"]
    assert result.grounding == expected["grounding"]
