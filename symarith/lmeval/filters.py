from lm_eval.api.filter import Filter
from lm_eval.api.registry import register_filter

from symarith.extraction import extract


@register_filter("boxed_answer")
class BoxedAnswer(Filter):
    """The answer of ``symarith.extraction.extract``."""

    def apply(self, resps: list[list[str]], docs: list[dict]) -> list[list[str]]:
        return [[extract(doc, r) for r in inst] for inst, doc in zip(resps, docs)]
