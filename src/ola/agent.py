"""The agent loop: Anthropic tool-use with adaptive thinking, streamed to stdout.

Opus 4.8 uses adaptive thinking (`thinking={"type": "adaptive"}`); depth is set
by `output_config.effort`, not a token budget. We stream so long proofs don't hit
HTTP timeouts and so the answer appears live. The assistant turn (including
thinking blocks) is appended back verbatim each iteration — required for the
tool-use loop to continue correctly.
"""
import sys

import anthropic

from . import config, prompts, tools


def run(user_message, session, history=None, on_tool=None):
    """Run one user turn to completion. Streams the answer to stdout.

    Returns (final_text, messages) so `chat` can carry history across turns.
    """
    client = anthropic.Anthropic(api_key=config.api_key())
    messages = list(history or [])
    messages.append({"role": "user", "content": user_message})

    while True:
        with client.messages.stream(
            model=config.MODEL,
            max_tokens=config.MAX_TOKENS,
            thinking={"type": "adaptive"},
            output_config={"effort": config.EFFORT},
            system=prompts.SYSTEM,
            tools=tools.TOOLS,
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                sys.stdout.write(text)
                sys.stdout.flush()
            resp = stream.get_final_message()

        messages.append({"role": "assistant", "content": resp.content})

        if resp.stop_reason != "tool_use":
            sys.stdout.write("\n")
            final = "".join(b.text for b in resp.content if b.type == "text")
            return final, messages

        results = []
        for block in resp.content:
            if block.type == "tool_use":
                if on_tool:
                    on_tool(block.name, block.input)
                out = tools.dispatch(block.name, block.input, session)
                results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": out}
                )
        messages.append({"role": "user", "content": results})
