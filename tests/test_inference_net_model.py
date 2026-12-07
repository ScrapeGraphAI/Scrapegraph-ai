"""Tests for Inference.net model configuration."""

import importlib.util
import os


def test_inference_net_model_sets_openai_compatible_base_url():
    """InferenceNet should map api_key and default to the Inference.net base URL."""
    spec = importlib.util.spec_from_file_location(
        "inference_net",
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "scrapegraphai",
            "models",
            "inference_net.py",
        ),
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    model = module.InferenceNet(
        api_key="test-key",
        model="inference-net/schematron-v2-turbo",
    )

    assert str(model.openai_api_base).rstrip("/") == "https://api.inference.net/v1"
    assert model.openai_api_key.get_secret_value() == "test-key"


def test_inference_net_models_in_token_list():
    """Inference.net flagship models should be listed with current context lengths."""
    spec = importlib.util.spec_from_file_location(
        "models_tokens",
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "scrapegraphai",
            "helpers",
            "models_tokens.py",
        ),
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    inference_net_models = module.models_tokens["inference_net"]
    assert inference_net_models["inference-net/schematron-v2-turbo"] == 128000
    assert inference_net_models["deepseek-v4.1-flash-1017"] == 1040000
    assert inference_net_models["moonshotai/kimi-k3.1-pro"] == 1048576
    assert inference_net_models["glm-5.3"] == 1048576
