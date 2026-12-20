"""Optional LLM enrichment (off by default).

Produces ``scenario`` records: the model writes a short fact pattern and a
reference answer grounded in one provision. It needs the ``llm`` extra
(``litellm``) and an explicit model name; nothing here runs unless a caller
asks for it. Tests pass a fake ``completion`` function, so no network call is
ever made in CI.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Iterable
from typing import Any

from regllm.errors import RegllmError
from regllm.generate.templates import SYSTEM_PROMPT
from regllm.schema import Provision, Record, make_record_id

Completion = Callable[..., Any]

PROMPT = """You write evaluation items for compliance models.
Using ONLY the provision below, write one realistic scenario question a compliance
officer might ask, and a reference answer that applies the provision to it.
The answer must quote the operative words of the provision and name {citation}.
Do not invent facts about the law that are not in the text.

Provision {citation} ({title}, {instrument}):
{text}

Reply with a JSON object: {{"question": "...", "answer": "..."}}"""

_JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


def _litellm_completion() -> Completion:
    try:
        import litellm
    except ImportError as exc:  # pragma: no cover - depends on the environment
        raise RegllmError(
            "LLM enrichment needs the optional 'llm' extra: pip install 'regllm[llm]'"
        ) from exc
    return litellm.completion


class LLMGenerator:
    """Generates scenario records with a chat model via litellm."""

    def __init__(
        self, model: str, completion: Completion | None = None, temperature: float = 0.2
    ) -> None:
        if not model:
            raise RegllmError("an LLM model name is required for enrichment")
        self.model = model
        self.temperature = temperature
        self._completion = completion

    @property
    def completion(self) -> Completion:
        if self._completion is None:
            self._completion = _litellm_completion()
        return self._completion

    def generate(self, provisions: Iterable[Provision]) -> list[Record]:
        return [r for p in provisions if (r := self.scenario(p)) is not None]

    def scenario(self, p: Provision) -> Record | None:
        prompt = PROMPT.format(
            citation=p.citation, title=p.title, instrument=p.instrument, text=p.text
        )
        response = self.completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
        )
        content = _message_content(response)
        parsed = _parse(content)
        if parsed is None:
            return None
        question, answer = parsed
        user = f"Provision text ({p.citation}, {p.instrument}):\n{p.text}\n\n{question}"
        record = Record(
            id=make_record_id("scenario", [p.citation], user + "\n" + answer),
            task="scenario",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user},
            ],
            reference=answer,
            citations=[p.citation],
            provenance={p.citation: p.content_hash},
            generator=f"llm:{self.model}",
            difficulty=3,
            metadata={
                "jurisdiction": p.jurisdiction,
                "regulator": p.regulator,
                "instrument": p.instrument,
                "context": "open_book",
                "source_urls": [p.source_url],
            },
        )
        record.validate()
        return record


def _message_content(response: Any) -> str:
    try:
        return response["choices"][0]["message"]["content"] or ""
    except (TypeError, KeyError, IndexError):
        return response.choices[0].message.content or ""


def _parse(content: str) -> tuple[str, str] | None:
    match = _JSON_RE.search(content)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    question = str(data.get("question", "")).strip()
    answer = str(data.get("answer", "")).strip()
    if not question or not answer:
        return None
    return question, answer
