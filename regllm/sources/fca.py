"""FCA Handbook adapter: user-supplied files only, never any network access.

The FCA Handbook website's terms do not allow automated access or
republication, and there is no public API. This adapter therefore fetches
nothing. It reads files the user has obtained themselves (plain text,
markdown or HTML exported or saved from the Handbook) and splits them at rule
references such as ``SYSC 6.1.1R`` or ``COBS 4.2.1 G``.

A provision runs from a line that starts with a reference to the next such
line. The suffix gives the provision type: R (rule), G (guidance),
D (direction) or E (evidential provision).

Output built from FCA material must not be redistributed without checking the
FCA Handbook terms; the CLI prints a warning to that effect.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from regllm.errors import SourceError
from regllm.schema import Provision
from regllm.sources._util import iter_blocks, read_user_text, user_files

#: Redistribution position (docs/legal-positions.md).
POSITION = "user-files"
ATTRIBUTION = (
    "FCA Handbook material © Financial Conduct Authority; supplied by the user. "
    "Check the FCA Handbook terms before redistributing."
)
WARNING = (
    "FCA Handbook material was read from user-supplied files. Output derived from it "
    "must not be redistributed without checking the FCA Handbook terms."
)
SOURCE_URL = "https://www.handbook.fca.org.uk/"
SUFFIXES = (".txt", ".md", ".markdown", ".html", ".htm")

KINDS = {"R": "rule", "G": "guidance", "D": "direction", "E": "evidential provision"}
RULE_RE = re.compile(
    r"^(?P<sb>[A-Z][A-Z0-9]{1,7})\s+(?P<num>\d{1,3}[A-Z]?\.\d{1,3}[A-Z]?\.\d{1,3}[A-Z]?)"
    r"\s?(?P<kind>[RGDE])\b[\s:.\-–]*"
)


def parse_handbook_text(text: str, where: str = "<text>") -> list[Provision]:
    """Split Handbook text into provisions at line-initial rule references."""
    out: list[Provision] = []
    seen: set[str] = set()
    for m, body in iter_blocks(text.splitlines(), RULE_RE):
        ref = f"{m['sb']} {m['num']}{m['kind']}"
        body = body.strip()
        if not body:
            continue
        if ref in seen:
            raise SourceError(f"{where}: {ref} appears more than once")
        seen.add(ref)
        out.append(
            Provision(
                jurisdiction="UK",
                regulator="FCA",
                instrument=f"FCA Handbook, {m['sb']}",
                provision_id=ref,
                title=f"{ref} ({KINDS[m['kind']]})",
                source_url=SOURCE_URL,
                source_licence=ATTRIBUTION,
                position=POSITION,
                text=body,
                text_ref=where,
            )
        )
    return out


class FcaHandbookAdapter:
    """Read FCA Handbook provisions from files the user supplies."""

    name = "fca"
    redistribution_warning = WARNING

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def provisions(self) -> Iterator[Provision]:
        root = self.path if self.path.is_dir() else self.path.parent
        seen: dict[str, Path] = {}
        found = False
        for file in user_files(self.path, SUFFIXES):
            rel = file.relative_to(root).as_posix()
            for prov in parse_handbook_text(read_user_text(file), rel):
                if prov.provision_id in seen:
                    raise SourceError(
                        f"{file}: {prov.provision_id} already read from {seen[prov.provision_id]}"
                    )
                seen[prov.provision_id] = file
                found = True
                yield prov
        if not found:
            raise SourceError(
                f"no FCA Handbook references (such as 'SYSC 6.1.1R') found at the start "
                f"of a line in {self.path}"
            )
