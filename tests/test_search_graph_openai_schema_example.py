import csv
import json
import runpy
from pathlib import Path

import httpx

from scrapegraphai.graphs import abstract_graph, search_graph


def test_search_schema_example_uses_supported_model(monkeypatch, tmp_path):
    example = (
        Path(__file__).resolve().parents[1]
        / "examples/search_graph/openai/search_graph_schema_openai.py"
    )
    sample_answer = {
        "dishes": [{"name": "Sarde in saor", "description": "Marinated sardines"}]
    }
    requests = []

    def mock_openai(request):
        payload = json.loads(request.content)
        requests.append(payload)
        return httpx.Response(
            200,
            json={
                "id": "chatcmpl-example",
                "object": "chat.completion",
                "created": 0,
                "model": payload["model"],
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": json.dumps(sample_answer),
                        },
                        "finish_reason": "stop",
                    }
                ],
            },
        )

    def run_with_search_results(graph, state):
        state["results"] = [sample_answer]
        return graph.nodes[-1].execute(state), []

    monkeypatch.setenv("OPENAI_APIKEY", "test-only")
    monkeypatch.setattr("dotenv.load_dotenv", lambda: None)
    monkeypatch.setattr(search_graph.BaseGraph, "execute", run_with_search_results)
    monkeypatch.chdir(tmp_path)
    make_chat_model = abstract_graph.init_chat_model
    with httpx.Client(transport=httpx.MockTransport(mock_openai)) as client:
        monkeypatch.setattr(
            abstract_graph,
            "init_chat_model",
            lambda **kwargs: make_chat_model(**kwargs, http_client=client),
        )
        namespace = runpy.run_path(str(example))

    (payload,) = requests
    assert payload["model"] == "gpt-6-luna"
    assert payload["response_format"]["type"] == "json_schema"
    assert "model_tokens" not in payload
    assert not namespace["search_graph"].model_tokens_defaulted
    assert namespace["search_graph"].max_results == 2
    assert (
        namespace["Dishes"].model_validate(namespace["result"]).model_dump()
        == sample_answer
    )
    assert (
        json.loads((tmp_path / "result.json").read_text(encoding="utf-8"))
        == sample_answer["dishes"]
    )
    with (tmp_path / "result.csv").open(newline="", encoding="utf-8") as result_csv:
        assert list(csv.DictReader(result_csv)) == sample_answer["dishes"]
