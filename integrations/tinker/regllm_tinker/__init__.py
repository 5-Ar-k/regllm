"""regllm-tinker: tinker-cookbook glue for regllm records.

A community integration by esploro-group, not an official Thinking Machines
package. Three routes into Tinker:

* SFT: :mod:`regllm_tinker.sft` writes ``{"messages": [...]}`` conversations for
  tinker-cookbook's ``FromConversationFileBuilder``.
* Rubric RL: :mod:`regllm_tinker.rubric` writes ``{convo, rubric_items}`` rows for
  the cookbook's ``recipes/rubric`` recipe (LLM-judged).
* Verifiable RL: :mod:`regllm_tinker.env` is a native cookbook ``Env`` whose reward
  is :func:`regllm.graders.grade`; :mod:`regllm_tinker.train_rl` runs it.

Only ``env`` and ``train_rl`` import tinker-cookbook.
"""

__version__ = "0.1.0"
