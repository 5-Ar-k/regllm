"""Source-adapter interface.

A source adapter turns some upstream (a directory of files, an official API)
into :class:`~regllm.schema.Provision` objects. Adapters must return
provisions with ``text`` loaded; ``text_ref`` may be kept alongside to record
where the text came from.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol, runtime_checkable

from regllm.schema import Provision


@runtime_checkable
class SourceAdapter(Protocol):
    """Anything that can yield provisions.

    ``name`` identifies the adapter in logs and record metadata.
    """

    name: str

    def provisions(self) -> Iterable[Provision]:
        """Yield provisions with their text loaded."""
        ...
