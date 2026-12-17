from types import SimpleNamespace

import app
from common import total_tokens, add_tokens


def test_tokens():
    tracker = SimpleNamespace(usage_metadata={
        "a": {"input_tokens": 10, "output_tokens": 5, "output_token_details": {"reasoning": 2}},
        "b": {"input_tokens": 1, "output_tokens": 1},
    })
    total = total_tokens(tracker)
    assert total == {"input_tokens": 11, "output_tokens": 6, "reasoning_tokens": 2}
    add_tokens(total, {"input_tokens": 1, "output_tokens": 1, "reasoning_tokens": 1})
    assert total == {"input_tokens": 12, "output_tokens": 7, "reasoning_tokens": 3}


def test_routes_and_memory():
    app.explain = lambda topic, messages: "explain"
    app.quiz = lambda topic, messages: "quiz"
    app.chat = lambda messages: "chat"
    for category in ["explain", "quiz", "chat"]:
        app.get_route = lambda messages: app.Route(category=category, topic="t")
        history = []
        answer, route, tokens = app.ask("hi", history)
        assert answer == route == category
        assert [m.content for m in history] == ["hi", category]


if __name__ == '__main__':
    test_tokens()
    test_routes_and_memory()
    print("ok")
