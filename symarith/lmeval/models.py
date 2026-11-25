"""OpenAI-compatible chat model, registered as ``chat-completions``.

lm-eval's ``local-chat-completions`` with three changes:
- extra request fields (provider pinning, reasoning switch) are read as a JSON object from
  $SYMARITH_REQUEST_FIELDS;
- an empty or null message content is kept as an empty response;
- with $SYMARITH_RESPONSE_LOG set, the finish reason, provider and token usage of every live
  response are appended to that file, keyed by the SHA-256 of the response text.
"""

from __future__ import annotations

import hashlib
import json
import os

from lm_eval.api.registry import register_model
from lm_eval.models.openai_completions import LocalChatCompletion


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


@register_model("chat-completions")
class ChatCompletions(LocalChatCompletion):
    def _create_payload(self, *args, **kwargs) -> dict:
        payload = super()._create_payload(*args, **kwargs)
        payload.update(json.loads(os.environ.get("SYMARITH_REQUEST_FIELDS") or "{}"))
        return payload

    @staticmethod
    def parse_generations(outputs, **kwargs) -> list[str]:
        texts = []
        for out in outputs if isinstance(outputs, list) else [outputs]:
            batch = [""] * len(out["choices"])
            for choice in out["choices"]:
                message = choice["message"]
                text = message.get("content") or message.get("reasoning") or message.get("reasoning_content") or ""
                batch[choice["index"]] = text
                _log(out, choice, text)
            texts += batch
        return texts


def _log(out: dict, choice: dict, text: str) -> None:
    path = os.environ.get("SYMARITH_RESPONSE_LOG")
    if path:
        with open(path, "a") as f:
            f.write(json.dumps({"sha256": text_hash(text), "finish_reason": choice.get("finish_reason"),
                                "provider": out.get("provider"), "usage": out.get("usage")}) + "\n")
