"""Agent entrypoint: dispatch to the provider backend selected in config.

Both backends share the signature `run(user_message, session, history, on_tool)
-> (final_text, messages)` and stream/print the answer to stdout. History is
provider-native, so a session stays on one provider for its lifetime.
"""
from . import config
from .backends import anthropic_backend, openai_backend

_BACKENDS = {"anthropic": anthropic_backend, "openai": openai_backend}


def run(user_message, session, history=None, on_tool=None):
    return _BACKENDS[config.PROVIDER].run(
        user_message, session, history=history, on_tool=on_tool
    )
