"""
Inference.net Module
"""

from langchain_openai import ChatOpenAI


class InferenceNet(ChatOpenAI):
    """
    A wrapper for ChatOpenAI configured for Inference.net's OpenAI-compatible
    LLM API (https://api.inference.net/v1).

    Args:
        llm_config (dict): Configuration parameters for the language model.
    """

    def __init__(self, **llm_config):
        if "api_key" in llm_config:
            llm_config["openai_api_key"] = llm_config.pop("api_key")
        llm_config.setdefault("openai_api_base", "https://api.inference.net/v1")

        super().__init__(**llm_config)
