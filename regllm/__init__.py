"""regllm: regulation-grounded training and evaluation data for compliance models.

regllm turns regulatory provisions into source-traceable records that every
row cites back to. It is the data and grader layer for existing fine-tuning
services; it does not train models itself.
"""

from regllm.schema import Provision, Record

__all__ = ["Provision", "Record", "__version__"]

__version__ = "0.1.0"
