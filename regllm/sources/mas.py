"""MAS notices and guidelines: user-supplied files only, never any network access.

The Monetary Authority of Singapore's terms do not allow redistribution of its
material, so this adapter fetches nothing. It reads plain text, markdown or
HTML copies of MAS notices or guidelines that the user has obtained
themselves, and splits them at numbered paragraphs (``2``, ``4.1``,
``6.3.2``) at the start of a line.

The instrument name (for example ``MAS Notice 626``) is taken from the
``instrument`` argument if given, otherwise from the first line of the file
that names a notice or guidelines, otherwise from the file name.

Output built from MAS material must not be redistributed without MAS
permission; the CLI prints a warning to that effect.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from regllm.errors import SourceError
from regllm.schema import Provision
from regllm.sources._util import clean, iter_blocks, read_user_text, user_files

#: Redistribution position (docs/legal-positions.md).
POSITION = "user-files"
ATTRIBUTION = (
    "MAS material © Monetary Authority of Singapore; supplied by the user. "
    "Do not redistribute without MAS permission."
)
WARNING = (
    "MAS material was read from user-supplied files. Output derived from it must not "
    "be redistributed without MAS permission."
)
SOURCE_URL = "https://www.mas.gov.sg/regulation"
SUFFIXES = (".txt", ".md", ".markdown", ".html", ".htm")
MIN_WORDS = 4

PARA_RE = re.compile(r"^(?P<num>\d{1,3}(?:\.\d{1,3}){0,3})\.?\s+(?=\S)")
_INSTRUMENT_RES = (
    re.compile(r"\b(?P<name>(?:MAS\s+)?Notice\s+(?:No\.\s*)?[A-Z]{0,5}[\s-]?\d[\w-]*)"),
    re.compile(r"^(?P<name>Guidelines\s+(?:on|for|to)\s+.{3,120}?)\s*$", re.IGNORECASE),
)


def detect_instrument(lines: list[str], fallback: str) -> str:
    for line in lines[:40]:
        if PARA_RE.match(line):
            continue
        for pattern in _INSTRUMENT_RES:
            m = pattern.search(line)
            if m:
                name = clean(m["name"])
                return name if name.upper().startswith(("MAS", "GUIDELINES")) else f"MAS {name}"
    return fallback


def parse_mas_text(
    text: str, where: str = "<text>", instrument: str | None = None
) -> list[Provision]:
    """Split a MAS notice or guidelines into numbered-paragraph provisions."""
    lines = text.splitlines()
    name = instrument or detect_instrument(lines, Path(where).stem)
    out: list[Provision] = []
    seen: set[str] = set()
    for m, body in iter_blocks(lines, PARA_RE):
        body = body.strip()
        if len(body.split()) < MIN_WORDS:
            continue  # a bare heading such as "2 Definitions"
        pid = f"{name}, paragraph {m['num']}"
        if pid in seen:
            raise SourceError(f"{where}: paragraph {m['num']} appears more than once")
        seen.add(pid)
        out.append(
            Provision(
                jurisdiction="SG",
                regulator="MAS",
                instrument=name,
                provision_id=pid,
                title=f"{name}, paragraph {m['num']}",
                source_url=SOURCE_URL,
                source_licence=ATTRIBUTION,
                position=POSITION,
                text=body,
                text_ref=where,
            )
        )
    return out


class MasAdapter:
    """Read MAS notices or guidelines from files the user supplies."""

    name = "mas"
    redistribution_warning = WARNING

    def __init__(self, path: str | Path, instrument: str | None = None) -> None:
        self.path = Path(path)
        self.instrument = instrument

    def provisions(self) -> Iterator[Provision]:
        root = self.path if self.path.is_dir() else self.path.parent
        found = False
        for file in user_files(self.path, SUFFIXES):
            rel = file.relative_to(root).as_posix()
            for prov in parse_mas_text(read_user_text(file), rel, self.instrument):
                found = True
                yield prov
        if not found:
            raise SourceError(f"no numbered paragraphs found in {self.path}")
