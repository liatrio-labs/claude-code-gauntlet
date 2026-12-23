"""Returned artifact selection, validation, verbatim writes, and receipts."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
from gauntlet import artifacts, materialize, tasks

from tests.support.artifacts import (
    NONCE,
    artifact_plan,
    record_task_output,
    returned_task,
    seal_plan,
    task_file,
)

EMPTY_ASSEMBLE = {
    "ok": True,
    "planVersion": 2,
    "planChecksum": "proof",
    "verified": [],
    "written": [],
    "errors": [],
}


@pytest.mark.parametrize(
    "mode,task,nonce,scanned,source",
    [
        pytest.param("named", "task", None, 1, "named", id="SOURCE-task-only"),
        pytest.param(
            "sweep",
            None,
            "run",
            2,
            "matching",
            id="SOURCE-nonce-newest-foreign-skipped",
        ),
        pytest.param("foreign", "task", "run", 1, None, id="SOURCE-foreign-nonce"),
        pytest.param(
            "missing-id", "missing", None, 0, None, id="SOURCE-unresolved-id-zero"
        ),
        pytest.param(
            "cli-path-nonce",
            "missing.output",
            "run",
            2,
            "named",
            id="SOURCE-cli-missing-path-nonce-sweeps-roots",
        ),
        pytest.param("channel", "task", None, 1, None, id="SOURCE-foreign-channel"),
    ],
)
def test_source_selection(
    mode, task, nonce, scanned, source, tmp_path, monkeypatch, capsys
):
    output = tmp_path / "out"
    output.mkdir()
    plan = output / "plan.json"
    payload = {
        "channel": "return",
        "nonce": "run",
        "planPath": str(plan),
        "entries": [{"path": str(plan), "text": "{}"}],
    }
    root = tmp_path / "root[g]"
    named = task_file(root, "task")
    if mode == "foreign":
        payload["nonce"] = "other"
    if mode == "channel":
        payload["channel"] = "other"
    returned_task(named, payload)
    os.utime(named, (10, 10))
    matching = None
    if mode == "sweep":
        matching = task_file(root, "match", mtime=1)
        returned_task(matching, payload)
        os.utime(matching, (1, 1))
        foreign = task_file(root, "foreign", mtime=20)
        returned_task(foreign, dict(payload, nonce="other"))
        os.utime(foreign, (20, 20))
        # Remove the otherwise matching named file from this content-only sweep.
        named.unlink()
    monkeypatch.setattr(materialize, "assemble", lambda _: EMPTY_ASSEMBLE)
    roots = tasks.TaskRoots((str(root),), None)
    if mode == "sweep":
        monkeypatch.setenv("CODE_GAUNTLET_TASKS_DIR", str(matching.parent))
        monkeypatch.setenv("CODE_GAUNTLET_TASK_ROOTS", str(tmp_path / "empty-root"))
        assert (
            materialize.CLI.invoke(["--output-dir", str(output), "--nonce", nonce]) == 0
        )
        receipt = json.loads(capsys.readouterr().out)
    elif mode == "cli-path-nonce":
        monkeypatch.setenv("CODE_GAUNTLET_TASK_ROOTS", str(root))
        assert (
            materialize.CLI.invoke(
                ["--output-dir", str(output), "--task", task, "--nonce", nonce]
            )
            == 0
        )
        receipt = json.loads(capsys.readouterr().out)
    else:
        receipt = materialize.materialize(task, nonce, str(output), roots)
    assert receipt["scanned"] == scanned
    assert receipt["source"] == (
        str(named if source == "named" else matching) if source else None
    )
    assert receipt["ok"] == bool(source)
    assert receipt["gaps"] == []
    if source:
        assert receipt["errors"] == []
        assert plan.read_text(encoding="utf-8") == "{}"
    else:
        assert receipt["materialized"] == []
        assert not plan.exists()
        assert receipt["errors"] == [
            "no task output file carrying this run's returned artifacts was found "
            f"(looked at {scanned} candidate file(s) for target "
            f"{task!r} / nonce {nonce!r})"
        ]


@pytest.mark.parametrize(
    "defect,message",
    [
        pytest.param(
            "nonobject", "entry 2 is not an object", id="FENCE-later-nonobject"
        ),
        pytest.param(
            "path",
            "entry 1 has no usable string path",
            id="FENCE-missing-path",
        ),
        pytest.param(
            "escape",
            "entry 1 writes outside the output directory: BAD is not inside ROOT",
            id="FENCE-lexical-escape",
        ),
        pytest.param(
            "not-entry",
            "the named persist plan BAD is not among the entries this payload carries",
            id="FENCE-plan-not-entry",
        ),
    ],
)
def test_validation_precedes_every_write(defect, message, tmp_path, monkeypatch):
    root = tmp_path / "out"
    root.mkdir()
    primary = root / "primary"
    plan = root / "plan.json"
    bad = root / "bad.json"
    payload = {
        "channel": "return",
        "planPath": str(plan),
        "entries": [
            {"path": str(primary), "text": "x"},
            {"path": str(plan), "text": "{}"},
        ],
    }
    if defect == "nonobject":
        payload["entries"].append(3)
    elif defect == "escape":
        bad = root / ".." / "escape"
        payload["entries"][1]["path"] = str(bad)
    elif defect == "path":
        payload["entries"][1]["path"] = ""
    else:
        payload["planPath"] = str(bad)
    task = returned_task(tmp_path / "task.output", payload)
    monkeypatch.setattr(
        artifacts,
        "write_atomic",
        lambda *_: pytest.fail("validation wrote a primary"),
    )
    receipt = materialize.materialize(task, None, str(root), tasks.TaskRoots((), None))
    assert receipt["ok"] is False
    assert receipt["errors"] == [
        message.replace("BAD", str(bad)).replace("ROOT", os.path.realpath(root))
    ]
    assert receipt["materialized"] == []
    assert receipt["assemble"] is None
    assert list(root.iterdir()) == []


def test_symlink_escape_is_refused_before_write(tmp_path, symlink_or_skip):
    root, outside = tmp_path / "out", tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (root / "link").symlink_to(outside, target_is_directory=True)
    escaped = root / "link" / "plan.json"
    primary = root / "primary"
    task = returned_task(
        tmp_path / "task.output",
        {
            "channel": "return",
            "planPath": str(escaped),
            "entries": [
                {"path": str(primary), "text": "x"},
                {"path": str(escaped), "text": "{}"},
            ],
        },
    )
    receipt = materialize.materialize(task, None, str(root), tasks.TaskRoots((), None))
    assert receipt["errors"] == [
        f"entry 1 writes outside the output directory: {escaped} is "
        f"not inside {os.path.realpath(root)}"
    ]
    assert receipt["materialized"] == []
    assert not primary.exists()
    assert list(outside.iterdir()) == []


def test_verbatim_writes_utf16_and_idempotence(tmp_path, monkeypatch):
    primary, plan = tmp_path / "primary", tmp_path / "plan.json"
    text = '\\"receipt\\" \U0001f600\r\n\n'
    task = returned_task(
        tmp_path / "task.output",
        {
            "channel": "return",
            "planPath": str(plan),
            "entries": [
                {"path": str(primary), "text": text},
                {"path": str(plan), "text": "{}"},
            ],
        },
    )
    monkeypatch.setattr(materialize, "assemble", lambda _: EMPTY_ASSEMBLE)
    receipt = materialize.materialize(
        task, None, str(tmp_path), tasks.TaskRoots((), None)
    )
    assert receipt["ok"] is True
    assert receipt["materialized"][0] == {
        "path": str(primary),
        "chars": 17,
        "checksum": "fnv1a32:0x759a4f8b",
    }
    assert primary.read_bytes() == b'\\"receipt\\" \xf0\x9f\x98\x80\r\n\n'
    again = materialize.materialize(
        task, None, str(tmp_path), tasks.TaskRoots((), None)
    )
    assert again == receipt
    assert primary.read_bytes() == b'\\"receipt\\" \xf0\x9f\x98\x80\r\n\n'


def test_partial_primary_writes_skip_derivation(tmp_path, monkeypatch):
    parent = "missing"
    primary = tmp_path / parent / "primary"
    plan = tmp_path / "plan.json"
    task = returned_task(
        tmp_path / "task.output",
        {
            "channel": "return",
            "planPath": str(plan),
            "entries": [
                {"path": str(primary), "text": "x"},
                {"path": str(plan), "text": "{}"},
            ],
        },
    )
    monkeypatch.setattr(
        materialize, "assemble", lambda *_: pytest.fail("derived after partial write")
    )
    receipt = materialize.materialize(
        task, None, str(tmp_path), tasks.TaskRoots((), None)
    )
    assert receipt["ok"] is False
    assert [e["path"] for e in receipt["materialized"]] == [str(plan)]
    assert receipt["assemble"] is None
    assert len(receipt["errors"]) == 1
    assert receipt["errors"][0].startswith(
        f"could not write {primary} (FileNotFoundError:"
    )
    assert not primary.parent.exists()
    assert plan.read_text(encoding="utf-8") == "{}"


@pytest.mark.parametrize(
    "mode,wrote,want,gap,errors",
    [
        (
            "primary",
            None,
            None,
            "artifact-content-proof: primary on disk differs from the bytes the "
            "workflow returned (expected 1 chars/want, got 2/got)",
            [],
        ),
        (
            "derived",
            (2, "same"),
            (1, "same"),
            "artifact-content-proof: derived document derived does not match the "
            "pipeline's own derivation (wrote 2 chars/same, the "
            "pipeline derived 1/same)",
            [],
        ),
        (
            "derived",
            (1, "got"),
            (1, "want"),
            "artifact-content-proof: derived document derived does not match the "
            "pipeline's own derivation (wrote 1 chars/got, the "
            "pipeline derived 1/want)",
            [],
        ),
        (
            "derived",
            (1, "got"),
            None,
            "artifact-content-proof: the persist plan carries no derived-content "
            "expectation for derived (no content proof)",
            [],
        ),
        (
            "refused",
            None,
            None,
            "artifact-content-proof: primary on disk differs from the bytes the "
            "workflow returned (expected 1 chars/want, got 2/got)",
            ["refused"],
        ),
        ("duplicate", (1, "same"), (1, "same"), None, []),
    ],
)
def test_proof_disclosure(mode, wrote, want, gap, errors, tmp_path, monkeypatch):
    reply = dict(EMPTY_ASSEMBLE, ok=not errors, errors=errors)
    if mode in ("primary", "refused"):
        reply["verified"] = [
            {
                "path": "primary",
                "content_proof": "mismatch",
                "expected_chars": 1,
                "expected_checksum": "want",
                "chars": 2,
                "checksum": "got",
            }
        ]
    if wrote:
        reply["written"] = [
            {"path": "derived", "chars": wrote[0], "checksum": wrote[1]}
        ]
    plan_text = (
        json.dumps(
            {"derive": [{"path": "derived", "chars": want[0], "checksum": want[1]}]}
        )
        if want
        else "{}"
    )
    plan = tmp_path / "plan.json"
    entries = [{"path": str(plan), "text": plan_text}]
    if mode == "duplicate":
        entries.insert(0, {"path": str(plan), "text": "broken"})
    task = returned_task(
        tmp_path / "task.output",
        {
            "channel": "return",
            "planPath": str(plan),
            "entries": entries,
        },
    )
    monkeypatch.setattr(materialize, "assemble", lambda _: reply)
    receipt = materialize.materialize(
        task, None, str(tmp_path), tasks.TaskRoots((), None)
    )
    assert receipt["ok"] == (mode == "duplicate")
    assert receipt["gaps"] == ([gap] if gap else [])
    assert receipt["errors"] == errors
    assert receipt["assemble"] == reply
    assert plan.read_text(encoding="utf-8") == plan_text
    assert len(receipt["materialized"]) == (2 if mode == "duplicate" else 1)


@pytest.mark.parametrize("count,fractional", [(2, False), (200, False), (200, True)])
def test_real_node_return_channel(tmp_path, count, fractional):
    if shutil.which("node") is None:
        pytest.skip("node unavailable")
    task, output = record_task_output(str(tmp_path), count=count, fractional=fractional)
    payload = json.loads(Path(task).read_text(encoding="utf-8"))["result"][
        "persistReturn"
    ]
    receipt = materialize.materialize(task, NONCE, output, tasks.TaskRoots((), None))
    assert receipt["ok"] is True
    assert receipt["gaps"] == []
    assert receipt["errors"] == []
    for entry in payload["entries"]:
        with open(entry["path"], encoding="utf-8", newline="") as handle:
            assert handle.read() == entry["text"]
    findings = json.loads(
        Path(output, "code-gauntlet-findings-abc1234.json").read_text(encoding="utf-8")
    )
    assert len(findings) == count
    expected = json.loads(Path(task + ".expected.json").read_text(encoding="utf-8"))
    for name, text in zip(
        ("findings", "report", "post-review", "checkpoint-all"), expected, strict=True
    ):
        extension = "md" if name == "report" else "json"
        path = Path(output, f"code-gauntlet-{name}-abc1234.{extension}")
        assert path.read_bytes() == text.encode("utf-8")
    description = findings[0]["description"]
    assert '\\"receipt\\"' in description
    assert "C:\\tmp\\out" in description
    assert "\U0001f600" in description
    assert "\U0001d54f" in description
    assert len(description) >= (450 if count > 2 else 1000)
    assert findings[0]["body"] == description
    if fractional:
        assert payload["assemble"] is False
        assert receipt["assemble"] is None
    else:
        assert [e["content_proof"] for e in receipt["assemble"]["verified"]] == [
            "match",
            "match",
        ]
    checkpoint_path = Path(output, "code-gauntlet-checkpoint-all-abc1234.json")
    replay = subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runWith } from './workflows/src/run.js';
import { validArgs } from './workflows/test/helpers/argsFixtures.js';
import { makeCtx } from './workflows/test/helpers/pipelineMock.js';
const checkpoint = JSON.parse(readFileSync(process.argv[1], 'utf8'));
const description = checkpoint.phases.challenge.findings[0].description;
assert.equal(typeof checkpoint.checksum, 'string');
let payload;
const args = { ...validArgs(), checkpoints: checkpoint };
const ctx = makeCtx(args, { onPersist: (value) => { payload = value; } });
assert.equal((await runWith(ctx, args)).ok, true);
assert.equal(ctx.calls.some((call) => call.label.startsWith('challenge-')), false);
assert.equal(payload.findings[0].description, description);
checkpoint.phases.challenge.findings[0].description = 'short';
const refusedCtx = makeCtx(args);
const refused = await runWith(refusedCtx, args);
assert.equal(refused.ok, false);
assert.match(refused.error, /^checkpoint-checksum:/);
assert.equal(refused.failingPhase, 'checkpoints');
assert.deepEqual(refusedCtx.calls, []);
console.log('derived checkpoint replayed; tampered checkpoint refused');
""",
            str(checkpoint_path),
        ],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.strip() == (
        "derived checkpoint replayed; tampered checkpoint refused"
    )


def test_invalid_checkpoint_projection_keeps_primaries(tmp_path):
    if shutil.which("node") is None:
        pytest.skip("node unavailable")
    task, output = record_task_output(str(tmp_path))
    document = json.loads(Path(task).read_text(encoding="utf-8"))
    entries = document["result"]["persistReturn"]["entries"]
    plan = json.loads(entries[2]["text"])
    plan["checkpoint"]["projections"][0]["id"] = "missing-source-finding"
    plan["planChecksum"] = artifacts.plan_checksum(plan)
    entries[2]["text"] = json.dumps(plan)
    Path(task).write_text(json.dumps(document), encoding="utf-8")
    receipt = materialize.materialize(task, NONCE, output, tasks.TaskRoots((), None))
    assert receipt["ok"] is False
    assert receipt["errors"] == [
        "invalid checkpoint projection: 'missing-source-finding'"
    ]
    for entry in entries[:2]:
        assert Path(entry["path"]).read_bytes() == entry["text"].encode("utf-8")
    assert receipt["assemble"]["written"] == []


def test_unexpected_failure(tmp_path, monkeypatch, capsys):
    def fail(*args):
        raise RuntimeError("injected")

    monkeypatch.setattr(materialize, "select_source", fail)
    assert materialize.materialize(
        "missing.output", None, str(tmp_path), tasks.TaskRoots((), None)
    ) == {
        "ok": False,
        "channel": "return",
        "source": None,
        "scanned": 0,
        "materialized": [],
        "assemble": None,
        "gaps": [],
        "errors": ["materializer failed unexpectedly: RuntimeError: injected"],
    }
    assert (
        materialize.CLI.invoke(
            ["--output-dir", str(tmp_path), "--task", "missing.output"]
        )
        == 1
    )
    assert (
        capsys.readouterr().out.strip()
        == '{"ok": false, "channel": "return", "source": null, "scanned": '
        '0, "materialized": [], "assemble": null, "gaps": [], '
        '"errors": ["materializer failed unexpectedly: RuntimeError: '
        'injected"]}'
    )


def test_command_discovery_failure(monkeypatch, capsys):
    def fail(*args):
        raise OSError("discovery failed")

    monkeypatch.setattr(tasks, "roots_from_environment", fail)
    assert materialize.CLI.invoke(["--output-dir", ".", "--nonce", "run"]) == 1
    assert (
        capsys.readouterr().out.strip()
        == '{"ok": false, "channel": "return", "source": null, "scanned": '
        '0, "materialized": [], "assemble": null, "gaps": [], '
        '"errors": ["materializer failed unexpectedly: OSError: '
        'discovery failed"]}'
    )


def test_explicit_path_bypasses_discovery_failure(monkeypatch, capsys):
    def fail(*args):
        raise OSError("discovery failed")

    monkeypatch.setattr(tasks, "roots_from_environment", fail)
    assert (
        materialize.CLI.invoke(["--output-dir", ".", "--task", "missing.output"]) == 1
    )
    assert json.loads(capsys.readouterr().out)["errors"] == [
        "no task output file carrying this run's returned artifacts "
        "was found (looked at 1 candidate file(s) for target "
        "'missing.output' / nonce None)"
    ]


def test_refused_review_is_not_replaced_by_another_file(tmp_path):
    root, output = tmp_path / "root", tmp_path / "out"
    output.mkdir()
    entries = [{"path": str(output / "a.md"), "text": "a"}]
    payload = {"channel": "return", "nonce": "run", "assemble": False}
    returned_task(task_file(root, "good"), {**payload, "entries": entries})
    refused = task_file(root, "refused")
    returned_task(refused, {**payload, "entries": entries})
    task = json.loads(refused.read_text(encoding="utf-8"))
    task["workflowProgress"] = [
        {"label": "x", "state": "error", "error": "Not logged in"}
    ]
    refused.write_text(json.dumps(task), encoding="utf-8")
    roots = tasks.TaskRoots((str(root),), None)
    receipt = materialize.materialize("refused", "run", str(output), roots)
    assert (receipt["ok"], receipt["errors"]) == (
        False,
        ["permanent-failure: x: Not logged in"],
    )
    assert list(output.iterdir()) == []


def test_native_return_fixture_derives_with_literal_proofs(tmp_path, capsys):
    output = tmp_path / "native-caf\u00e9"
    output.mkdir()
    source = output / "findings.json"
    plan_path = output / "plan.json"
    plan = artifact_plan(source=str(source))
    plan["postReview"]["path"] = str(output / "post.json")
    plan["checkpoint"]["path"] = str(output / "checkpoint.json")
    plan["expect"] = [
        {"path": str(source), "chars": 32, "checksum": "fnv1a32:0x71b72159"}
    ]
    plan["derive"] = [
        {
            "path": str(output / "post.json"),
            "chars": 57,
            "checksum": "fnv1a32:0xda7cfb7d",
        },
        {
            "path": str(output / "checkpoint.json"),
            "chars": 151,
            "checksum": "fnv1a32:0x428a53ce",
        },
    ]
    sealed = seal_plan(plan_path, plan)
    plan_path.unlink()
    task = returned_task(
        tmp_path / "task.output",
        {
            "channel": "return",
            "planPath": str(plan_path),
            "entries": [
                {"path": str(source), "text": '[{"id":"A","line":4,"body":"b"}]'},
                {"path": str(plan_path), "text": json.dumps(sealed)},
            ],
        },
    )
    assert materialize.CLI.invoke(["--output-dir", str(output), "--task", task]) == 0
    captured = capsys.readouterr()
    assert "native-caf\u00e9" in captured.out
    assert "caf\\u00e9" not in captured.out
    receipt = json.loads(captured.out)
    assert receipt["ok"] is True
    assert receipt["gaps"] == []
    assert receipt["errors"] == []
    assert receipt["materialized"][0] == {
        "path": str(source),
        "chars": 32,
        "checksum": "fnv1a32:0x71b72159",
    }
    assert receipt["assemble"]["written"] == plan["derive"]
    assert source.read_bytes() == b'[{"id":"A","line":4,"body":"b"}]'
    assert json.loads((output / "post.json").read_text(encoding="utf-8")) == [
        {"id": "A", "line": 4, "body": "b"}
    ]
    assert captured.err == ""
