"""Exceptions raised by regllm. The CLI turns these into a non-zero exit."""


class RegllmError(Exception):
    """Base class for all regllm errors."""


class SchemaError(RegllmError, ValueError):
    """A provision or record does not satisfy the canonical schema."""


class SourceError(RegllmError):
    """A source adapter could not read or parse its input."""


class EmptyOutputError(RegllmError):
    """A pipeline stage produced nothing, which is always treated as a failure."""
