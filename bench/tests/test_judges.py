"""Each epoch judge is called the way its address accepts, at its own price."""

import json
import os
import subprocess
import sys
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest

from bench.adjudicator.adjudicate import adjudicate
from bench.runner import judges, scorer
from bench.runner.epochs import load_epoch, read_json
from bench.runner.scoring_costs import total_cost

# Stands in for the vendor environment, so the real vendored steps run offline.
OPENAI_STUB = """
import asyncio, json, urllib.request
from types import SimpleNamespace as N

class AsyncOpenAI:
    def __init__(self, api_key, base_url):
        async def create(**body):
            request = urllib.request.Request(
                base_url.rstrip("/") + "/chat/completions",
                data=json.dumps(body).encode(),
                headers={"Authorization": "Bearer " + api_key},
            )
            def send():
                with urllib.request.urlopen(request) as response:
                    return json.loads(response.read())
            reply = await asyncio.to_thread(send)
            text = reply["choices"][0]["message"]["content"]
            return N(choices=[N(message=N(content=text))])
        self.chat = N(completions=N(create=create))
"""
TQDM_STUB = """
class tqdm(list):
    def __getattr__(self, name):
        return lambda *args, **kwargs: None
    def __init__(self, items, **kwargs):
        super().__init__(items)
"""


@pytest.fixture
def provider(monkeypatch):
    """A provider that refuses ``temperature``, as every epoch judge's does."""
    seen = []
    replies = {"groups": '{"groups": [[0, 1]]}'}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append(body)
            system = body["messages"][0]["content"]
            content = (
                replies["groups"]
                if "group duplicate" in system
                else '{"match": true, "confidence": 0.9, "reasoning": "same"}'
                if "review evaluator" in system
                else '{"bucket": "noise", "reason": "vague"}'
            )
            reply = {
                "model": body["model"],
                "choices": [{"message": {"content": content}}],
                "usage": {"prompt_tokens": 1000, "completion_tokens": 100},
            }
            data = json.dumps(reply).encode()
            self.send_response(400 if "temperature" in body else 200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
    monkeypatch.setattr(
        judges,
        "JUDGES",
        {pin: replace(j, base_url=url) for pin, j in judges.JUDGES.items()},
    )
    monkeypatch.setattr(judges, "GATEWAY_URL", url)
    yield seen, replies
    server.shutdown()
    server.server_close()


@pytest.fixture
def run_vendored(tmp_path):
    stubs = tmp_path / "stubs"
    stubs.mkdir()
    (stubs / "openai.py").write_text(OPENAI_STUB, encoding="utf-8")
    (stubs / "tqdm.py").write_text(TQDM_STUB, encoding="utf-8")

    def execute(command, *, cwd, env, **_kwargs):
        env = {**env, "PYTHONPATH": f"{env['PYTHONPATH']}{os.pathsep}{stubs}"}
        python = [sys.executable, *command[command.index("python") + 1 :]]
        return subprocess.run(
            python,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def score(pin, key_name):
        epoch = load_epoch()
        url = epoch.bugs[0].pr_url
        candidates = {url: {"deep-review": [{"text": "one"}, {"text": "two"}]}}
        model = scorer.stage_inputs(epoch, candidates, pin, tmp_path / "work")
        route = judges.route_for(pin, {key_name: "synthetic"}.get)
        scorer.execute(epoch, pin, route, model, executor=execute)
        return model, url, route

    return score


def _direct_key(pin):
    return judges.JUDGES[pin].key_names[0]


@pytest.mark.parametrize("gateway", [False, True])
@pytest.mark.parametrize("pin", load_epoch().evaluator_pins)
def test_every_scoring_request_is_one_its_judge_accepts(
    provider, run_vendored, pin, gateway
):
    seen, _ = provider
    model, url, route = run_vendored(
        pin, judges.GATEWAY_KEY if gateway else _direct_key(pin)
    )
    verdict = adjudicate("comment", "hunk", "context", pin, route)
    assert verdict["bucket"] == "noise"
    claims = sum(b.pr_url == url for b in load_epoch().bugs)
    assert len(seen) == 1 + 2 * claims + 1
    sent = {json.dumps({k: v for k, v in b.items() if k != "messages"}) for b in seen}
    name = judges.JUDGES[pin].gateway_model
    maker = name.split("/")[0]
    expected = {
        "model": name,
        "reasoning_effort": "medium",
        "providerOptions": {"gateway": {"only": [maker]}},
    }
    assert sent == {json.dumps(expected if gateway else {"model": pin})}
    result = read_json(model / "evaluations.json")[url]["deep-review"]
    assert (result["tp"], result["fp"], result["errors"]) == (claims, 0, [])
    price = judges.JUDGES[pin].prices
    assert verdict["cost_usd"] == pytest.approx(
        (1000 * price["input_tokens"] + 100 * price["output_tokens"]) / 1_000_000
    )


def test_a_review_the_dedup_step_gave_up_on_fails_the_score(provider, run_vendored):
    seen, replies = provider
    replies["groups"] = "not groups"
    with pytest.raises(RuntimeError, match=r"dedup gave up on 1 review"):
        pin = load_epoch().judge_pin
        run_vendored(pin, _direct_key(pin))
    assert all("group duplicate" in b["messages"][0]["content"] for b in seen)


def test_an_unlisted_model_has_no_route():
    with pytest.raises(ValueError, match="no judge entry"):
        judges.route_for("unlisted", {judges.GATEWAY_KEY: "synthetic"}.get)


def test_the_gateway_key_is_used_even_beside_the_judges_own():
    pin = load_epoch().judge_pin
    keys = {_direct_key(pin): "own", judges.GATEWAY_KEY: "gateway"}
    assert judges.route_for(pin, keys.get).api_key == "gateway"
    assert judges.route_for(pin, {}.get) is None


@pytest.mark.parametrize(
    "served, priced",
    [
        ("gpt-6.2-sol", True),
        ("gpt-6.2-sol-2026-09-01", True),
        ("claude-opus-5-5-20260901", True),
        ("openai/gpt-6.2-sol", True),
        ("anthropic/claude-opus-5.5", True),
        ("gpt-6.2-sol-mini", False),
        (None, False),
    ],
)
def test_a_dated_snapshot_costs_what_its_pin_costs(served, priced):
    usage = dict.fromkeys(
        (
            "input_tokens",
            "output_tokens",
            "cache_read_input_tokens",
            "cache_creation_input_tokens",
        ),
        1,
    )
    assert (total_cost([{"model": served, "usage": usage}]) is not None) == priced
