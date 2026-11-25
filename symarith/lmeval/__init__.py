"""Extensions to the pinned lm-evaluation-harness: the ``boxed_answer`` filter and the
``chat-completions`` model. Importing this package registers both; run lm-eval as
``python -m symarith.lmeval --include_path symarith/lmeval/tasks ...``."""

from pathlib import Path

from symarith.lmeval import filters, models  # noqa: F401  (registration)

TASKS = Path(__file__).resolve().parent / "tasks"
