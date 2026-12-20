# SPDX-License-Identifier: MIT
"""NeMo Gym resources server that rewards answers with regllm's grader.

Each task row carries the regllm record it was built from (``regllm_record``).
``verify()`` scores the policy's reply with ``regllm.graders.grade``: the reward
is the total score, and the citation, grounding and verdict components are
returned next to it. No judge model or network access is needed.

Community integration by esploro-group; written to the layout of
``resources_servers/equivalence_rule`` so it can be dropped into a Gym checkout
as ``resources_servers/regllm``.
"""

from typing import Any, ClassVar

from nemo_gym.server_runtime import (
    BaseResourcesServerConfig,
    BaseRunRequest,
    BaseVerifyRequest,
    BaseVerifyResponse,
    ReverifyMode,
    SimpleResourcesServer,
)
from nemo_gym.utils import is_nemo_gym_fastapi_entrypoint
from pydantic import ConfigDict

try:  # inside a Gym checkout
    from resources_servers.regllm.scoring import score_response
except ImportError:  # run from this directory
    from scoring import score_response


class RegllmResourcesServerConfig(BaseResourcesServerConfig):
    REVERIFY_MODE: ClassVar[ReverifyMode] = ReverifyMode.STATELESS

    name: str = "regllm"


class RegllmRunRequest(BaseRunRequest):
    model_config = ConfigDict(extra="allow")

    regllm_record: dict[str, Any]


class RegllmVerifyRequest(RegllmRunRequest, BaseVerifyRequest):
    pass


class RegllmVerifyResponse(BaseVerifyResponse):
    model_config = ConfigDict(extra="allow")

    citation: float
    grounding: float
    verdict: float


class RegllmResourcesServer(SimpleResourcesServer):
    # Scoring is a pure function of the record and the reply.
    checkpoint_mode = "stateless"
    checkpoint_verify = "replay"
    config: RegllmResourcesServerConfig

    async def verify(self, body: RegllmVerifyRequest) -> RegllmVerifyResponse:
        metrics = score_response(body.regllm_record, body.response.model_dump())
        return RegllmVerifyResponse(
            **body.model_dump(),
            reward=metrics["score"],
            citation=metrics["citation"],
            grounding=metrics["grounding"],
            verdict=metrics["verdict"],
        )


if __name__ == "__main__":
    RegllmResourcesServer.run_webserver()
elif is_nemo_gym_fastapi_entrypoint(__file__):
    app = RegllmResourcesServer.run_webserver()  # noqa: F401
