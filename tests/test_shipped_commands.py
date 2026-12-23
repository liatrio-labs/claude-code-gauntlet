import ast
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import pytest

from tests.support.git_diff import git, init_git_repo
from tests.support.shell import bash_executable

REPO = Path(__file__).resolve().parents[1]

_PYTHON = r"(?:\b(?:python3?|py)|\{python\})"
_QUOTED_PYTHON = re.compile(
    _PYTHON
    + r"""(?:\s+-[A-Za-z0-9]\S*)*\s+-c\s+(?:"((?:\\.|[^"\\])*)"|'((?:\\.|[^'\\])*)')""",
    re.DOTALL,
)
_HEREDOC_PYTHON = re.compile(
    _PYTHON
    + r"(?:\s+-[A-Za-z0-9]\S*)*(?:\s+-)?\s+<<-?\s*['\"]?(\w+)['\"]?"
    + r"[^\n]*\n(.*?)^\s*\1\s*$",
    re.DOTALL | re.MULTILINE,
)
_FENCED_PYTHON = re.compile(r"```(?:python3?|py)\b[^\n]*\n(.*?)```", re.DOTALL)
_FENCE = re.compile(r"^([ \t]*)```([^\n]*)\n(.*?)^\1```", re.MULTILINE | re.DOTALL)


def skill_text(path: Path, python: str = "python3") -> str:
    return (
        path.read_text(encoding="utf-8")
        .replace("{python}", python)
        .replace('"${PYTHON[@]}"', python)
    )


def test_skill_text_resolves_only_source_interpreters(tmp_path):
    source = tmp_path / "skill.md"
    source.write_text('{python} a.py\n"${PYTHON[@]}" b.py\n', encoding="utf-8")
    assert skill_text(source, python="py -3") == "py -3 a.py\npy -3 b.py\n"


def test_preflight_shell_blocks_use_the_selected_argv():
    for path in (REPO / "skills/code-gauntlet").rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for line, body in _shell_fences(text):
            if "PYTHON[@]" in body:
                assert "{python}" not in body, f"{path}:{line}"


def test_dispatch_reference_uses_current_command_contract():
    dispatch = (REPO / "skills/code-gauntlet/references/phase3-dispatch.md").read_text(
        encoding="utf-8"
    )
    assert 'await_workflow.py" --python "{python}"' in dispatch
    assert "assembleScriptPath" not in dispatch
    validation = (
        REPO / "skills/code-gauntlet/references/validation-pipeline.md"
    ).read_text(encoding="utf-8")
    assert "{verify.scriptPath}" not in validation
    assert '"{plugin_root}/scripts/verify_findings.py"' in validation


def _has_data_literals(body: str) -> bool:
    try:
        program = ast.parse(body)
    except SyntaxError:
        return False
    return any(
        isinstance(node, (ast.Dict, ast.List, ast.Set, ast.Tuple))
        and any(
            isinstance(child, ast.Constant) and isinstance(child.value, str)
            for child in ast.walk(node)
        )
        for node in ast.walk(program)
    )


def _placeholder_program_lines(text: str) -> list[int]:
    programs: list[tuple[int, str]] = []
    for match in _QUOTED_PYTHON.finditer(text):
        group = 1 if match.group(1) is not None else 2
        programs.append((match.start(group), match.group(group)))
    programs.extend(
        (match.start(2), match.group(2)) for match in _HEREDOC_PYTHON.finditer(text)
    )
    programs.extend(
        (match.start(1), match.group(1)) for match in _FENCED_PYTHON.finditer(text)
    )
    return [
        text.count("\n", 0, start) + 1
        for start, body in programs
        if (
            "{output_dir}" in body
            or "{plugin_root}" in body
            or "..." in body
            or "…" in body
            or _has_data_literals(body)
        )
    ]


def _shell_fences(text: str) -> list[tuple[int, str]]:
    return [
        (text.count("\n", 0, match.start(3)) + 1, match[3])
        for match in _FENCE.finditer(text)
        if match[2].strip() in {"bash", "sh", "shell", "zsh"}
        or (
            not match[2].strip()
            and re.search(
                r"^\s*(?:python3?\b|\{python\}|Bash\s*\()", match[3], re.MULTILINE
            )
        )
    ]


def _markdown_sources() -> list[tuple[Path, str]]:
    return [
        (
            path.relative_to(REPO),
            skill_text(path),
        )
        for root in ("skills", "agents")
        for path in (REPO / root).rglob("*.md")
    ]


def _unquoted_path_lines(body: str) -> list[int]:
    quote = None
    escaped = False
    offenders = []
    for index, character in enumerate(body):
        if body.startswith(("{output_dir}", "{plugin_root}"), index) and quote != '"':
            offenders.append(body.count("\n", 0, index) + 1)
        if escaped:
            escaped = False
            continue
        if character == "\\" and quote != "'":
            escaped = True
        elif character == quote:
            quote = None
        elif character in {"'", '"'} and quote is None:
            quote = character
    return offenders


def test_skills_do_not_interpolate_changed_paths_in_shell_commands() -> None:
    offenders = []
    for path in (REPO / "skills").rglob("*.md"):
        for number, line in enumerate(
            skill_text(path).splitlines(),
            1,
        ):
            if re.search(r"git (?:diff|log)\b[^`\n]*-- <", line):
                offenders.append(f"{path.relative_to(REPO)}:{number}")
    assert offenders == []


def test_skills_do_not_interpolate_branch_names_in_git_commands() -> None:
    offenders = []
    for path in (REPO / "skills").rglob("*.md"):
        for number, line in enumerate(
            skill_text(path).splitlines(),
            1,
        ):
            if re.search(
                r"git\s+[^`\n]*(?:<(?:branch|base)>|\{(?:branch|base_branch|baseBranch)\})",
                line,
            ):
                offenders.append(f"{path.relative_to(REPO)}:{number}")
    assert offenders == []


def test_skill_heredocs_are_never_nested_in_command_substitution() -> None:
    offenders = []
    for path in [*(REPO / "skills").rglob("*.md"), *(REPO / "agents").rglob("*.md")]:
        text = skill_text(path)
        for match in re.finditer(r"[$<]\([^)\n]*<<", text):
            offenders.append(
                f"{path.relative_to(REPO)}:{text.count(chr(10), 0, match.start()) + 1}"
            )
    assert offenders == []


def test_python_programs_in_skills_and_agents_do_not_embed_path_placeholders() -> None:
    offender_paths: list[str] = []
    for path, text in _markdown_sources():
        offender_paths.extend(
            f"{path}:{line_number}" for line_number in _placeholder_program_lines(text)
        )
    assert offender_paths == []


def test_shell_fences_in_skills_and_agents_do_not_echo_variables() -> None:
    offenders: list[str] = []
    for path, text in _markdown_sources():
        for start, body in _shell_fences(text):
            for number, line in enumerate(body.splitlines(), start):
                if re.search(r'\becho\s+(?:-[A-Za-z]+\s+)*"\$(?:\w|\{)', line):
                    offenders.append(f"{path}:{number}")
    assert offenders == []


def test_shell_fences_in_skills_and_agents_double_quote_paths() -> None:
    offenders: list[str] = []
    for path, text in _markdown_sources():
        for start, body in _shell_fences(text):
            offenders.extend(
                f"{path}:{start + number - 1}" for number in _unquoted_path_lines(body)
            )
    assert offenders == []


@pytest.mark.parametrize(
    "text, expected",
    [
        pytest.param(
            'python3 -c "\nimport sys\nopen(sys.argv[1])\n" "{output_dir}/a.json"\n',
            [],
            id="quoted-safe-argv",
        ),
        pytest.param(
            'echo "$J" | python3 -c "\nimport glob\nroot = \'{output_dir}\'\n"\n',
            [1],
            id="quoted-path-embedding",
        ),
        pytest.param(
            "python3 - <<'EOF'\nprint('data')\nEOF\n",
            [],
            id="heredoc-safe",
        ),
        pytest.param(
            "python3 - <<'EOF'\nopen('{plugin_root}/a')\nEOF\n",
            [2],
            id="heredoc-path-embedding",
        ),
        pytest.param("```python\nprint('data')\n```\n", [], id="fence-safe"),
        pytest.param("```python\n...\n```\n", [2], id="fence-elision"),
        pytest.param(
            '''python3 -c "findings = [{'body': 'User input in SQL'}]"''',
            [1],
            id="quoted-finding-data",
        ),
        pytest.param(
            "python3 - <<'EOF'\nfindings = [{'body': 'User input in SQL'}]\nEOF\n",
            [2],
            id="heredoc-finding-data",
        ),
    ],
)
def test_placeholder_scan_flags_program_text_and_spares_argv(
    text: str, expected: list[int]
) -> None:
    assert _placeholder_program_lines(text) == expected


def test_skill_and_reference_shell_blocks_have_no_jq():
    offenders = []
    root = REPO / "skills/code-gauntlet"
    for path in [root / "SKILL.md", *(root / "references").glob("*.md")]:
        for line, body in enumerate(skill_text(path).splitlines(), 1):
            if re.search(r"\bjq\b", body):
                offenders.append(f"{path.relative_to(REPO)}:{line}")
    assert offenders == []


def test_shipped_preparation_keeps_a_pasted_url_out_of_the_shell(tmp_path):
    if shutil.which(bash_executable()) is None:
        pytest.skip("Bash is required to run the shipped commands")
    text = (REPO / "skills/code-gauntlet/references/preparation.md").read_text(
        encoding="utf-8"
    )
    collect, for_pull, *_ = (
        body for _, body in _shell_fences(text) if "prepare_review.py" in body
    )
    block = collect[: collect.index('"${PYTHON[@]}" "{plugin_root}')] + for_pull
    for name, value in {
        "{plugin_root}": REPO.as_posix(),
        "{target_args}": "--target pr --pr -",
        "<number or URL exactly as given>": "$(touch ran)`touch ran`&touch ran;'",
    }.items():
        assert name in block
        block = block.replace(name, value)
    script = tmp_path / "block.sh"
    script.write_text(block, encoding="utf-8", newline="\n")
    result = subprocess.run(
        [bash_executable(), script.as_posix()],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    receipt = json.loads(result.stdout.splitlines()[-1])
    assert receipt["status"] == "failed", receipt
    assert [path.name for path in tmp_path.iterdir()] == ["block.sh"]


@pytest.mark.parametrize("target", ["local", "branch"])
def test_shipped_preparation_takes_a_change_to_the_args(target, tmp_path, monkeypatch):
    if shutil.which(bash_executable()) is None:
        pytest.skip("Bash is required to run the shipped commands")
    checkout = tmp_path / "it's a checkout"
    checkout.mkdir()
    init_git_repo(checkout, monkeypatch)
    monkeypatch.delenv("CODE_GAUNTLET_HEADLESS", raising=False)
    # Quotes, backticks and substitutions that Windows also accepts in a file name.
    branch = "topic/$(id)`id`'caf\u00e9)("
    changed = "it's $(id) `id`.txt"
    (checkout / changed).write_text("one\n", encoding="utf-8")
    git(checkout, "add", ".")
    git(checkout, "commit", "-qm", "base")
    git(checkout, "branch", "base")
    git(checkout, "switch", "-qc", branch)
    (checkout / changed).write_text("one\ntwo\n", encoding="utf-8")
    if target == "branch":
        git(checkout, "commit", "-qam", "change")
        git(checkout, "switch", "-q", "base")
    text = (REPO / "skills/code-gauntlet/references/preparation.md").read_text(
        encoding="utf-8"
    )
    collect, _, for_branch, finish = (
        body for _, body in _shell_fences(text) if "prepare_review.py" in body
    )
    if target == "branch":
        collect = collect[: collect.index('"${PYTHON[@]}" "{plugin_root}')] + for_branch

    def run(block: str, values: dict[str, str]) -> dict[str, Any]:
        for name, value in {"{plugin_root}": REPO.as_posix(), **values}.items():
            assert name in block
            block = block.replace(name, value)
        # A file keeps the platform's own argument quoting out of what Bash parses.
        script = tmp_path / "block.sh"
        script.write_text(block, encoding="utf-8", newline="\n")
        # macOS ships bash 3.2, which re-parses a heredoc body nested in $( ).
        old_bash = sys.platform != "win32" and os.path.exists("/bin/bash")
        result = subprocess.run(
            ["/bin/bash" if old_bash else bash_executable(), script.as_posix()],
            cwd=checkout,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0, (result.stdout, result.stderr)
        printed = result.stdout.splitlines()
        if len(printed) == 2:
            values["python"] = printed[0].removeprefix("python=")
        return cast(dict[str, Any], json.loads(printed[-1]))

    values = (
        {
            "<branch name exactly as the user gave it>": branch,
            "<base name exactly as chosen>": "base",
        }
        if target == "branch"
        else {"{target_args}": "--target local"}
    )
    collected = run(collect, values)
    assert collected["status"] == "ready"
    answer = {"riskTable": [{"path": changed, "risk": "medium"}], "summary": "$(id)"}
    finished = run(
        finish,
        {
            "{python}": values["python"],
            "{state_path}": collected["state_path"],
            "{the answer as one line of JSON}": json.dumps(answer),
        },
    )
    assert finished["status"] == "ready"
    assert finished["args"]["changedFiles"] == [changed]
    assert finished["args"]["riskTable"] == answer["riskTable"]
    assert finished["args"]["verify"]["targetKind"] == target


@pytest.mark.parametrize(
    "statuses,selected,visited",
    [
        ((0, 0, 0), "python3", ["python3"]),
        ((49, 0, 0), "python", ["python3", "python"]),
        ((49, 49, 0), "py -3", ["python3", "python", "py"]),
        ((39, 0, 0), "python", ["python3", "python"]),
        ((49, 49, 49), None, ["python3", "python", "py"]),
    ],
)
def test_shipped_interpreter_selection(statuses, selected, visited, tmp_path):
    if shutil.which(bash_executable()) is None:
        pytest.skip("Bash is required to execute the shipped preflight")
    skill = (REPO / "skills/code-gauntlet/references/preparation.md").read_text(
        encoding="utf-8"
    )
    selector = skill[
        skill.index("PYTHON=()") : skill.index('"${PYTHON[@]}" "{plugin_root}')
    ]
    fake_bin = tmp_path / "stub bin"
    fake_bin.mkdir()
    trace = tmp_path / "visited"
    for command, status in zip(("python3", "python", "py"), statuses, strict=True):
        body = f"printf '%s\\n' {command} >> {shlex.quote(trace.as_posix())}\n"
        if command == "py":
            body += '[ "$1" = -3 ] || exit 88\nshift\n'
        if status == 0:
            body += f'exec {shlex.quote(Path(sys.executable).as_posix())} "$@"\n'
        elif status == 39:
            body += (
                f"exec {shlex.quote(Path(sys.executable).as_posix())} -c "
                + shlex.quote(
                    "import sys; sys.version_info = (3, 9); exec(sys.argv[1])"
                )
                + ' "$2"\n'
            )
        else:
            body += f"exit {status}\n"
        stub = fake_bin / command
        stub.write_text("#!/bin/bash\n" + body, encoding="utf-8", newline="\n")
        stub.chmod(0o755)
    result = subprocess.run(
        [bash_executable(), "-c", selector],
        env={
            **os.environ,
            "PATH": fake_bin.as_posix() + os.pathsep + os.environ["PATH"],
        },
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == (0 if selected else 1), (result.stdout, result.stderr)
    assert trace.read_text(encoding="utf-8").splitlines() == visited
    assert result.stdout == (
        f"python={selected}\n"
        if selected
        else "Install Python 3.10+ reachable as python3, python, or py -3.\n"
    )


@pytest.mark.skipif(
    sys.platform != "win32",
    reason="native Windows argv and py launcher require Windows",
)
@pytest.mark.parametrize("python", ["python", "py -3"])
def test_windows_emitted_commands_through_git_bash(python, tmp_path):
    from gauntlet import awaiting

    # Paths with spaces require native argv quoting as well as Bash word quoting.
    output = tmp_path / "native output"
    output.mkdir()
    node_program = r"""
import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
const [root, outputDir, python] = process.argv.slice(1);
const load = (path) => import(pathToFileURL(`${root}/${path}`).href);
const { verifyStage } = await load('workflows/src/verifyStage.js');
const { verifyInlineBudgets } = await load('workflows/src/capacity.js');
const { verifyCtx, verifyInput, deltaEnvelope } = await load('workflows/test/helpers/verifyDelta.js');
const { writeArtifacts } = await load('workflows/src/persist.js');
const { persistCtx, persistInput } = await load('workflows/test/helpers/persistFixtures.js');
const { parseWriterPayload } = await load('workflows/src/persist.js');
const input = { python, pluginRoot: root, nonce: 'n-1', headShaShort: 'abc123',
  verify: { scriptPath: '/untrusted.py', inputPathBase: `${outputDir}/input`, outputPathBase: `${outputDir}/verified` } };
const finding = { id: 'F1', file: 'source.py', line_start: 1, origin: 'new', description: '' };
const budget = verifyInlineBudgets(input).hard;
// A long path survives projection and fills the Windows argv budget.
finding.file = 'x'.repeat(budget - 200);
const ctx = verifyCtx(() => deltaEnvelope([finding], { nonce: 'n-1.0' }));
await verifyStage(ctx, verifyInput([finding], input));
const verify = ctx.calls[0].prompt.split('\n').at(-1);
const persist = persistCtx();
await writeArtifacts(persist, persistInput({ python, pluginRoot: root, outputDir, persist: {} }));
for (const entry of parseWriterPayload(persist.calls[0].prompt)) writeFileSync(entry.path, entry.text, 'utf8');
console.log(JSON.stringify({verify, assemble: persist.calls[1].prompt.split('\n').at(-1), budget}));
"""
    generated = subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            node_program,
            REPO.as_posix(),
            output.as_posix(),
            python,
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    commands = json.loads(generated.stdout)
    assert 28000 < len(commands["verify"]) < 32767 - 1800
    (tmp_path / "source.py").write_text("answer = 42\n", encoding="utf-8")
    # A script file keeps Windows command-line quoting out of what Bash parses.
    for name in ("verify", "assemble"):
        script = tmp_path / f"{name}.sh"
        script.write_text(commands[name] + "\n", encoding="utf-8", newline="\n")
        result = subprocess.run(
            [bash_executable(), script.name],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert result.returncode == 0, (name, result.stdout, result.stderr)
    envelope = json.loads((output / "verified.slice0.json").read_text(encoding="utf-8"))
    assert envelope["status"] == "ok"
    assert envelope["receipt"]["inline_checksum"].startswith("fnv1a32:")
    target = output / "retry.output"
    args = awaiting.CLI.parser.parse_args(
        [
            target.as_posix(),
            "--python",
            python,
            "--timeout-seconds",
            "0",
            "--max-attempts",
            "2",
        ]
    )
    retry = awaiting.build_next_command(args, None, 0)
    target.write_text('{"ok":true,"phaseReached":"report"}', encoding="utf-8")
    (tmp_path / "retry.sh").write_text(retry + "\n", encoding="utf-8", newline="\n")
    result = subprocess.run(
        [bash_executable(), "retry.sh"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"ok": True, "phaseReached": "report"}
