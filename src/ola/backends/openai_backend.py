"""OpenAI backend: a chat.completions tool-use loop.

The system prompt is the first message (OpenAI has no separate `system` field),
tool calls come back as `message.tool_calls`, and results go back as
`{"role": "tool", ...}` messages. reasoning_effort is sent only for reasoning
models (o-series / gpt-5); plain chat models (e.g. gpt-4o) rely on the system
prompt for chain-of-thought.

ponytail: non-streaming; ceiling = very long answers risk HTTP timeout — add
streaming (assembling tool_call deltas) only if that actually bites.
"""
import json
import sys

from openai import OpenAI

from .. import config, prompts, tools


def run(user_message, session, history=None, on_tool=None):
    client = OpenAI(api_key=config.require_key("openai"))
    messages = list(history or [{"role": "system", "content": prompts.SYSTEM}])
    messages.append({"role": "user", "content": user_message})

    kwargs = {}
    if config.is_reasoning_model(config.MODEL):
        kwargs["reasoning_effort"] = config.openai_effort()

    while True:
        resp = client.chat.completions.create(
            model=config.MODEL,
            messages=messages,
            tools=tools.tools_for("openai"),
            max_completion_tokens=config.MAX_TOKENS,
            **kwargs,
        )
        msg = resp.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))

        if not msg.tool_calls:
            text = msg.content or ""
            sys.stdout.write(text + "\n")
            sys.stdout.flush()
            return text, messages

        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments or "{}")
            if on_tool:
                on_tool(tc.function.name, args)
            out = tools.dispatch(tc.function.name, args, session)
            messages.append(
                {"role": "tool", "tool_call_id": tc.id, "content": out}
            )
