"""Contract rendering and the developer command's generated-target boundary."""

import json
import re
import shutil
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any, get_args

import pytest
from gauntlet import contract_gen as gen
from gauntlet.cli import CliError

from tests.support.repository import copy_generator_tree

ROOT = Path(__file__).resolve().parents[1]
REPORT = "skills/code-gauntlet/references/report-format.md"
DELIVERY = "skills/code-gauntlet/references/delivery-guide.md"
SKILL = "skills/code-gauntlet/SKILL.md"
TRIAGE = "skills/code-gauntlet/references/phase2-triage.md"
PREFLIGHT = "skills/code-gauntlet/references/phase1-preflight.md"
HEADLESS = "skills/code-gauntlet/references/headless-mode.md"
DELIVER_PHASE = "skills/code-gauntlet/references/phase8-delivery.md"
TARGETS = (
    ".claude-plugin/plugin.json",
    "skills/code-gauntlet/references/complete-read-contract.md",
    *sorted(
        str(path.relative_to(ROOT))
        for path in (ROOT / "agents").glob("*.md")
        if path.name != "AGENTS.md"
    ),
    "skills/code-gauntlet/references/investigation-methodology.md",
    REPORT,
    DELIVERY,
    SKILL,
    TRIAGE,
    PREFLIGHT,
    HEADLESS,
    DELIVER_PHASE,
    "scripts/gauntlet/registry.py",
)


@pytest.fixture
def registry_tree(tmp_path: Path) -> Path:
    copy_generator_tree(ROOT, tmp_path, TARGETS)
    return tmp_path


def test_admission_row_generates_consumers(registry_tree, invoke):
    source = registry_tree / "workflows/src/registry.js"
    original = source.read_text(encoding="utf-8")
    changed = original.replace(
        "additional_case: { required: []",
        "special_case: { required: ['searched_paths']",
    ).replace(
        "defaultDisposition: 'held_back', defaultTier: 'main', admission:",
        "core: true, defaultDisposition: 'report_only', defaultTier: 'suggestion', admission:",
    )
    assert changed != original
    source.write_text(changed, encoding="utf-8", newline="")
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree)],
        registry_tree,
    )
    assert result.returncode == 0, result.stderr
    registry = gen.load_registry(str(registry_tree))
    row = next(
        r for r in registry["dimensionRows"] if r["dimension"] == "test_coverage"
    )
    assert row["admission"]["kinds"]["special_case"]["required"] == ["searched_paths"]
    contract = next(
        c
        for c in registry["discoveryContracts"]
        if c["agentType"].endswith(":test-analyzer")
    )
    item = contract["schema"]["properties"]["findings"]["items"]
    assert "special_case" in item["properties"]["test_kind"]["enum"]
    assert any(
        c["if"]["properties"].get("test_kind", {}).get("const") == "special_case"
        and c["then"]["required"] == ["searched_paths"]
        for c in item["allOf"]
    )
    namespace = {}
    exec(
        (registry_tree / "scripts/gauntlet/registry.py").read_text(encoding="utf-8"),
        namespace,
    )
    assert "special_case" in str(namespace["TestKind"])
    assert namespace["DIMENSION_ROWS"] == registry["dimensionRows"]
    for path in ("agents/test-analyzer.md", REPORT):
        text = (registry_tree / path).read_text(encoding="utf-8")
        assert "special_case" in text and "searched_paths" in text
        if path == REPORT:
            policy_line = next(
                line
                for line in text.splitlines()
                if line.startswith("- `test_kind: special_case`")
            )
            assert '"required": ["searched_paths"]' in policy_line
            assert policy_line.endswith("default disposition `report_only`.")
        else:
            schema = json.loads(re.search(r"```json\n(.*?)\n```", text, re.DOTALL)[1])
            assert schema["properties"]["findings"]["items"] == item
    runtime = gen.proc.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import assert from 'node:assert/strict';
import {mergeStage} from './workflows/src/mergeFindings.js';
import {findingPolicy} from './workflows/src/registry.js';
const f = {id:'one',file:'source',line_start:1,title:'A claim',description:'Evidence',severity:'high',confidence:90,
 dimension:'test_coverage',agent:'test-analyzer',test_kind:'special_case',criticality:9,failure_scenario:'Failure'};
assert.equal(mergeStage({findings:[f]},{}).findings.length,0);
const good = mergeStage({findings:[{...f,searched_paths:['tests']}]},{}).findings[0];
assert.equal(findingPolicy(good).defaultDisposition,'report_only');
assert.equal(findingPolicy({...good,test_kind:undefined}).tier,'suggestion');
assert.equal(findingPolicy({...good,test_kind:undefined}).defaultDisposition,'report_only');
assert.equal(findingPolicy(good).core,true);
""",
        ],
        cwd=str(registry_tree),
    )
    assert runtime.returncode == 0, runtime.stderr


@pytest.mark.parametrize(
    "basis,guidance,required,predicates,any_of,disposition",
    [
        (
            "current_correctness",
            "Present production defect",
            [],
            ["present_defect"],
            [],
            "held_back",
        ),
        (
            "duplication",
            "Duplicated behavior identified by duplicate_of",
            ["duplicate_of"],
            ["resolved_duplicate", "confirmed_duplication"],
            [],
            "held_back",
        ),
        (
            "simpler_equivalent",
            "Simpler replacement preserving observable behavior",
            ["behavior_preserved"],
            ["concrete_equivalent", "behavior_preserved"],
            ["suggestion", "suggested_fix_code"],
            "held_back",
        ),
        (
            "stack_idiom",
            "grounded in existing repository precedent",
            ["precedent"],
            ["resolved_precedent", "precedent_not_added", "applicable"],
            [],
            "held_back",
        ),
        (
            "other",
            "No demonstrated defect, duplication, simpler equivalent or applicable precedent",
            [],
            [],
            [],
            "held_back",
        ),
    ],
    ids=["correctness", "duplication", "equivalent", "idiom", "unsupported"],
)
def test_quality_basis_contract(
    basis, guidance, required, predicates, any_of, disposition
):
    registry = gen.load_registry(str(ROOT))
    contracts = gen.discovery_targets(registry)
    for agent in ("code-simplifier", "type-design-analyzer"):
        contract = contracts[f"agents/{agent}.md"]
        schema = json.loads(re.search(r"```json\n(.*?)\n```", contract, re.DOTALL)[1])
        item = schema["properties"]["findings"]["items"]
        selection = item["properties"]["quality_basis"]
        assert basis in selection["enum"]
        row = next(
            r for r in registry["dimensionRows"] if r["agentType"].endswith(":" + agent)
        )
        admission = row["admission"]
        rule = admission["kinds"][basis]
        assert guidance in rule["description"]
        assert f"{basis}: {rule['description']}" in selection["description"]
        assert rule["required"] == required
        assert rule["predicates"] == predicates
        assert rule.get("anyOf", []) == any_of
        assert rule.get("defaultDisposition", "held_back") == disposition
        assert rule["phase"] == "semantic"
        assert rule["tier"] == (
            "main" if basis == "current_correctness" else "suggestion"
        )


def test_agent_schemas_print_spaced_json():
    # The directory's Validate check holds a plugin whose files carry a compact {a,b} run.
    for path, contract in gen.discovery_targets(gen.load_registry(str(ROOT))).items():
        block = re.search(r"```json\n(.*?)\n```", contract, re.DOTALL)[1]
        assert block == json.dumps(json.loads(block)), path


def test_disposition_row_generates_consumers(registry_tree, invoke):
    source = registry_tree / "workflows/src/registry.js"
    original = source.read_text(encoding="utf-8")
    source.write_text(
        original.replace(
            "  held_back: {",
            "  review_digest: { inline: false, body: true, report: 'finding', fixTask: false, patch: false, fence: false, sourceLink: true },\n  held_back: {",
        ),
        encoding="utf-8",
    )
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree)],
        registry_tree,
    )
    assert result.returncode == 0, result.stderr
    registry = gen.load_registry(str(registry_tree))
    assert "review_digest" in registry["dispositions"]
    namespace = {}
    exec(
        (registry_tree / "scripts/gauntlet/registry.py").read_text(encoding="utf-8"),
        namespace,
    )
    rights = namespace["DISPOSITION_RIGHTS"]
    assert (
        dict(rights["review_digest"]) == registry["dispositionRights"]["review_digest"]
    )
    with pytest.raises(TypeError):
        rights["review_digest"]["inline"] = True
    assert "review_digest" in namespace["DISPOSITIONS"]
    assert "review_digest" in str(namespace["Disposition"])
    assert "| review_digest | no | yes | finding |" in (
        registry_tree / REPORT
    ).read_text(encoding="utf-8")
    dispatched = gen.proc.run(
        [
            "node",
            "--input-type=module",
            "-e",
            "import { deliveryAllows } from './workflows/src/location.js'; console.log(JSON.stringify(['body','inline','report','fixTask'].map(r => deliveryAllows({disposition:'review_digest',admission:{version:1,status:'admitted',input_proof:'fixture'}},r))));",
        ],
        cwd=str(registry_tree),
        check=True,
    )
    assert json.loads(dispatched.stdout) == [True, False, True, False]


@pytest.mark.parametrize("discovery_enabled", [False, True])
def test_site_descriptor_gates_discovery_consumers(
    registry_tree, invoke, discovery_enabled
):
    source = registry_tree / "workflows/src/registry.js"
    source.write_text(
        source.read_text(encoding="utf-8").replace(
            "  sites: {",
            "  related: { type: 'array', description: 'Related paths.', items: { type: 'object', properties: { path: { type: 'string', $comment: 'repo-path' }, active: { type: 'boolean' } }, required: ['path', 'active'], additionalProperties: false } },\n  sites: {",
            1,
        ),
        encoding="utf-8",
    )
    source.write_text(
        re.sub(
            r"\bdiscovery: (false|true)\b",
            "discovery: " + str(discovery_enabled).lower(),
            source.read_text(encoding="utf-8"),
            count=1,
        ),
        encoding="utf-8",
    )
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree)],
        registry_tree,
    )
    assert result.returncode == 0, result.stderr
    namespace = {}
    exec(
        (registry_tree / "scripts/gauntlet/registry.py").read_text(encoding="utf-8"),
        namespace,
    )
    assert namespace["RelatedItem"].__annotations__ == {"path": str, "active": bool}
    assert namespace["SitesItem"].__annotations__ == {
        "file": str,
        "line_start": int,
        "line_end": int,
        "anchor": str,
    }
    metadata = namespace["FindingMetadata"].__annotations__
    assert metadata["line_end"] is int
    assert get_args(metadata["sites"]) == (namespace["ResolvedSitesItem"],)
    assert {"location_status", "diff_validation"} <= namespace[
        "ResolvedSitesItem"
    ].__annotations__.keys()
    assert "resolved_sites" in namespace["Delta"].__annotations__
    contracts = {}
    for agent in gen.load_registry(str(registry_tree))["agents"]:
        contract = (registry_tree / f"agents/{agent.split(':')[1]}.md").read_text(
            encoding="utf-8"
        )
        block = contract.split(gen.MARKER_OPEN)[1].split(gen.MARKER_CLOSE)[0]
        contracts[agent] = json.loads(
            re.search(r"```json\n(.*?)\n```", block, re.DOTALL).group(1)
        )
    assert "| `related` | array | no | Related paths. |" in (
        registry_tree / REPORT
    ).read_text(encoding="utf-8")
    report = (registry_tree / REPORT).read_text(encoding="utf-8")
    assert ("| `sites` |" in report) is discovery_enabled
    result = gen.proc.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import { normalizePhaseFindings } from './workflows/src/checkpoints.js';
import { discover as rawDiscover } from './workflows/src/discover.js';
import { withPreparedPlan } from './workflows/test/helpers/diskDiscovery.js';
const discover=(ctx,input)=>withPreparedPlan(ctx,input,rawDiscover);
const schemas = {};
await discover({agent: async (_, o) => { schemas[o.label] = o.schema; return {findings:[], complete:true, total_seen:0, removed_test_audit:[]}; }, parallel: async ts => Promise.all(ts.map(t=>t()))}, {contextPath:'/context',contextLines:10,discoveryPlan:{version:2,status:'available',fact_packets:[],regions:[{id:'gap',file:'source',line_start:1,line_end:2,reads:[{offset:3,limit:2,bytes:100}]}]}});
const out = { findings: [{file:'main.txt', related:[{path:'/repo/ok.txt',active:true},{path:'../escape',active:false}], sites:[{file:'../escape',line_start:1,line_end:1,anchor:'q'}]}] };
normalizePhaseFindings('discover', out, false, {repoRoot:'/repo'});
console.log(JSON.stringify({out, schemas}, (key, value) => key === '$comment' ? undefined : value));
""",
        ],
        cwd=str(registry_tree),
        check=True,
    )
    value = json.loads(result.stdout)
    assert value["out"]["findings"][0]["related"] == [
        {"path": "ok.txt", "active": True}
    ]
    assert value["out"]["findings"][0]["sites"] == []
    assert len(value["out"]["gaps"]) == 2
    assert contracts == value["schemas"]
    for schema in value["schemas"].values():
        item = schema["properties"]["findings"]["items"]
        properties = item["properties"]
        assert properties["related"]["items"]["properties"]["active"] == {
            "type": "boolean"
        }
        assert "related" not in item["required"]
        assert ("sites" in properties) is discovery_enabled
        if discovery_enabled:
            assert "sites" not in item["required"]
            assert properties["sites"]["items"]["additionalProperties"] is False
            assert "discovery" not in properties["sites"]


def test_anchor_descriptor_generates_all_consumers(registry_tree, invoke):
    before = gen.load_registry(str(registry_tree))
    description = before["findingTypes"]["anchor"]["description"]
    replacement = "Exact source text copied from the reviewed file."
    source = registry_tree / "workflows/src/registry.js"
    source.write_text(
        source.read_text(encoding="utf-8").replace(description, replacement),
        encoding="utf-8",
    )
    contracts = {
        agent: (registry_tree / f"agents/{agent.split(':')[1]}.md").read_text(
            encoding="utf-8"
        )
        for agent in before["agents"]
    }
    args = ["--repo-root", str(registry_tree)]
    result = invoke("generate_contract_requirements", args, registry_tree)
    assert result.returncode == 0, result.stderr
    after = gen.load_registry(str(registry_tree))
    anchor = {"type": "string", "description": replacement}
    assert after["findingTypes"]["anchor"] == anchor
    assert after["required"] == before["required"]
    assert "anchor" not in after["required"]
    assert "location_status" not in after["findingTypes"]
    assert "claimed_line_start" not in after["findingTypes"]
    assert "claimed_line_end" not in after["findingTypes"]
    assert after["dimensions"] == before["dimensions"]
    dispatched = gen.proc.run(
        [
            "node",
            "--input-type=module",
            "-e",
            "import { discover as rawDiscover } from './workflows/src/discover.js';"
            "import { withPreparedPlan } from './workflows/test/helpers/diskDiscovery.js';"
            "const discover=(ctx,input)=>withPreparedPlan(ctx,input,rawDiscover);"
            + "const schemas = {};"
            + "await discover({agent: async (_, options) => {"
            + "schemas[options.label] = options.schema;"
            + "return {findings: [], complete: true, total_seen: 0, removed_test_audit: []};"
            + "}, parallel: async tasks => Promise.all(tasks.map(task => task()))}, {contextPath:'/context',contextLines:10,discoveryPlan:{version:2,status:'available',fact_packets:[],regions:[{id:'gap',file:'source',line_start:1,line_end:2,reads:[{offset:3,limit:2,bytes:100}]}]}});"
            + "console.log(JSON.stringify(schemas, (key, value) => key === '$comment' ? undefined : value));",
        ],
        cwd=str(registry_tree),
        check=True,
    )
    schemas = json.loads(dispatched.stdout)
    assert set(schemas) == set(after["agents"])
    for schema in schemas.values():
        item = schema["properties"]["findings"]["items"]
        assert item["properties"]["anchor"] == {**anchor, "minLength": 1}
        assert "anchor" in item["required"]
        assert item["properties"]["line_start"] == {"type": "number"}
        assert item["properties"]["line_end"] == {"type": "number"}
    losses = after["dispatchResults"]["code-gauntlet:test-analyzer"][
        "removed_test_audit"
    ]["items"]["properties"]["losses"]["items"]
    assert losses["properties"]["anchor"] == anchor
    assert losses["required"] == [
        key
        for key in losses["properties"]
        if key not in ("anchor", "production_element")
    ]
    generated_block = re.compile(
        re.escape(gen.MARKER_OPEN) + r"\n(.*?)\n" + re.escape(gen.MARKER_CLOSE),
        re.DOTALL,
    )
    for agent, original in contracts.items():
        contract = (registry_tree / f"agents/{agent.split(':')[1]}.md").read_text(
            encoding="utf-8"
        )
        blocks = generated_block.findall(contract)
        assert len(blocks) == 1
        schema = json.loads(
            re.search(r"```json\n(.*?)\n```", blocks[0], re.DOTALL).group(1)
        )
        assert schema == schemas[agent]
        assert generated_block.sub("", contract) == generated_block.sub("", original)
    namespace: dict[str, Any] = {}
    exec(
        (registry_tree / "scripts/gauntlet/registry.py").read_text(encoding="utf-8"),
        namespace,
    )
    assert namespace["ANCHOR_SCHEMA"] == anchor
    assert namespace["ANCHOR_LIMITS"] == after["anchorLimits"]
    assert namespace["LOCATION_STATUSES"] == tuple(after["locationRights"])
    assert namespace["LOCATION_RIGHTS"] == after["locationRights"]
    with pytest.raises(TypeError):
        namespace["LOCATION_RIGHTS"]["unconfirmed"]["inline"] = True
    report = (registry_tree / REPORT).read_text(encoding="utf-8")
    assert f"| `anchor` | string | yes | {replacement} |" in report
    assert gen.location_reference(after) in report
    check = invoke("generate_contract_requirements", [*args, "--check"], registry_tree)
    assert check.returncode == 0, check.stderr


@pytest.mark.parametrize("agent", ["bug-detector", "conventions-and-intent"])
def test_dispatch_result_descriptor_generates_agent_contract_and_python_registry(
    registry_tree, invoke, agent
):
    source = registry_tree / "workflows/src/registry.js"
    text = source.read_text(encoding="utf-8").replace(
        "export const DISPATCH_RESULTS = deepFreeze({",
        "export const DISPATCH_RESULTS = deepFreeze({\n"
        f"  'code-gauntlet:{agent}': {{ audit_note: {{ type: 'string' }} }},",
    )
    text = text.replace(
        "schemaExtra: { hidden_errors:",
        "schemaExtra: { extension_field: 'string', hidden_errors:",
    ).replace("requiredExtra: []", "requiredExtra: ['extension_field']", 1)
    source.write_text(text, encoding="utf-8")
    (registry_tree / "agents" / f"{agent}.md").write_text(
        (ROOT / "agents" / f"{agent}.md").read_text(encoding="utf-8"), encoding="utf-8"
    )
    args = ["--repo-root", str(registry_tree)]
    result = invoke("generate_contract_requirements", args, registry_tree)
    assert result.returncode == 0, result.stderr
    contract = (registry_tree / "agents" / f"{agent}.md").read_text(encoding="utf-8")
    block = contract.split(gen.MARKER_OPEN)[1].split(gen.MARKER_CLOSE)[0]
    schema = json.loads(re.search(r"```json\n(.*?)\n```", block, re.DOTALL).group(1))
    assert schema["properties"]["audit_note"] == {"type": "string"}
    assert "audit_note" in schema["required"]
    bug_contract = (registry_tree / "agents/bug-detector.md").read_text(
        encoding="utf-8"
    )
    block = bug_contract.split(gen.MARKER_OPEN)[1].split(gen.MARKER_CLOSE)[0]
    schema = json.loads(re.search(r"```json\n(.*?)\n```", block, re.DOTALL).group(1))
    item = schema["properties"]["findings"]["items"]
    assert item["properties"]["extension_field"] == {"type": "string"}
    assert "extension_field" in item["required"]
    runtime = gen.proc.run(
        [
            sys.executable,
            "-c",
            "import sys; sys.path.insert(0, 'scripts'); "
            + "from gauntlet.delivery.input import Finding; "
            + "assert Finding.__annotations__['extension_field'] is str",
        ],
        cwd=str(registry_tree),
    )
    assert runtime.returncode == 0, runtime.stderr
    generated = (registry_tree / "scripts/gauntlet/registry.py").read_text(
        encoding="utf-8"
    )
    assert '"audit_note":' in generated
    assert '"removed_test_audit":' in generated
    check = invoke("generate_contract_requirements", [*args, "--check"], registry_tree)
    assert check.returncode == 0, check.stderr


KNOB_CASES: list[tuple[str, dict[str, list[str]], dict[str, Any], dict[str, Any]]] = [
    (
        "alpha",
        {"headless": ["h-alpha", "env"], "interactive": ["i-alpha", "fixed"]},
        {
            "headless": {"kind": "enum", "values": ["h-alpha"]},
            "interactive": {"kind": "enum", "values": ["i-alpha"]},
        },
        {
            "env": "CODE_GAUNTLET_ALPHA",
            "resolvedKey": True,
            "allowedSources": {
                "headless": ["env", "default"],
                "interactive": ["fixed"],
            },
        },
    ),
    (
        "beta",
        {"headless": ["h-beta", "default"]},
        {"kind": "enum", "values": ["h-beta"]},
        {
            "env": "CODE_GAUNTLET_BETA",
            "waistPath": "optional.beta",
            "nullReceipt": ["headless"],
        },
    ),
    (
        "gamma",
        {"headless": ["raw", "default"], "interactive": ["raw", "default"]},
        {"kind": "enum", "values": ["raw"]},
        {
            "waistPath": "nested.gamma",
            "waistMap": {"raw": "mapped"},
            "deriveWhen": "gamma",
        },
    ),
    (
        "epsilon",
        {"interactive": ["null", "default"]},
        {"kind": "digits_or_null"},
        {
            "type": "int_or_null",
            "waistPath": "limits.nullable",
            "nullReceipt": ["interactive"],
        },
    ),
    (
        "zeta",
        {"headless": ["1", "default"]},
        {"kind": "positive_digits"},
        {"type": "int_or_null", "waistPath": "delivery.count"},
    ),
    (
        "eta",
        {"headless": ["a,b", "default"]},
        {"kind": "csv_subset", "values": ["a", "b"]},
        {"type": "csv_list", "waistPath": "delivery.items"},
    ),
]

IDENTITY = {
    "brand": {"mark": "MARK", "name": "NAME"},
    "severityEmoji": {"critical": "C", "low": "L"},
    "ruleSourceLabels": {
        "documented_rule": "DR",
        "code_comment": "CC",
        "repo_precedent": "RP",
        "self_inconsistency": "SI",
    },
    "ruleSourceLabelFallback": "RF",
    "deriveWhen": {"gamma": "the gamma condition holds"},
    "waistRequired": ["nested", "limits"],
    "prIdentityFields": [
        {"name": name, "required": required, "describe": describe}
        for name, required, describe in [
            ("owner", True, "a non-empty string"),
            ("repo", True, "a non-empty string"),
            ("pr_number", True, "a positive safe integer"),
            ("sha_full", True, "a 40-character lowercase hex commit id"),
            ("platform", True, "one of github, gitlab"),
            (
                "web_origin",
                True,
                "an http(s) origin: scheme, host and optional port only",
            ),
            ("title", False, "a non-empty string when present"),
        ]
    ],
    "permalinkTemplates": {
        "github": {
            "blob": "{origin}/{owner}/{repo}/blob/{sha}/{path}",
            "line": "#L{start}",
            "range": "#L{start}-L{end}",
            "ref": "#{number}",
            "refUrl": "{origin}/{owner}/{repo}/pull/{number}",
        },
        "gitlab": {
            "blob": "{origin}/{owner}/{repo}/-/blob/{sha}/{path}",
            "line": "#L{start}",
            "range": "#L{start}-{end}",
            "ref": "!{number}",
            "refUrl": "{origin}/{owner}/{repo}/-/merge_requests/{number}",
        },
    },
    "knobs": [
        {
            "key": key,
            "modes": list(defaults),
            "allowedSources": {mode: [pair[1]] for mode, pair in defaults.items()},
            "defaults": defaults,
            "rule": rule,
            "env": None,
            "type": "string",
            "waistPath": None,
            "waistMap": None,
            "deriveWhen": None,
            "nullReceipt": [],
            "resolvedKey": False,
            **extras,
        }
        for key, defaults, rule, extras in KNOB_CASES
    ],
}

_EXPECTED_INLINE_SAMPLE = (
    "````markdown\n**{emoji} [SEVERITY] {finding.title}**\n\n{body}\n\n"
    "**Suggested fix:**\n{suggestion}\n\n**{rule_source_label}:**\n"
    "> {claude_md_rule, falling back to spec_text — blockquoted, one `>` "
    "line per source line}\n\n```suggestion\n{suggested_fix_code}\n```\n\nMARK *NAME*\n"
    "````"
)

_EXPECTED_DERIVED_WAIST_FIELDS = (
    "The workflow derives these waist fields from the copied `configEcho` "
    "receipt. Do not stamp a derived field; when a listed derivation "
    "applies, a stamped value that disagrees with its receipt is refused "
    "before dispatch.\n\n"
    "- `optional.beta` (headless runs): from `configEcho.beta`. Leave "
    "`beta` out of any stamped `optional`.\n"
    "- `nested.gamma` (headless and interactive runs, when the gamma "
    "condition holds): from `configEcho.gamma`; `raw` derives as `mapped`. "
    "Stamp `nested` and leave `gamma` out of it.\n"
    "- `limits.nullable` (interactive runs): from `configEcho.epsilon`; "
    "digits derive as a JSON number; on interactive runs the receipt "
    "spelling `null` derives as JSON `null`. Stamp `limits` and leave "
    "`nullable` out of it.\n"
    "- `delivery.count` (headless runs): from `configEcho.zeta`; digits "
    "derive as a JSON number. Leave `count` out of any stamped `delivery`.\n"
    "- `delivery.items` (headless runs): from `configEcho.eta`; the "
    "comma-separated value derives as a list. Leave `items` out of any "
    "stamped `delivery`.\n\n"
    "The workflow fills these receipt entries itself; never stamp them.\n\n"
    "- `configEcho.delta` (interactive runs): the delta source is present."
)

_EXPECTED_PR_IDENTITY_FIELDS = (
    "`delivery.prIdentity` fields:\n\n- `owner` (required): a non-empty string.\n"
    "- `repo` (required): a non-empty string.\n"
    "- `pr_number` (required): a positive safe integer.\n"
    "- `sha_full` (required): a 40-character lowercase hex commit id.\n"
    "- `platform` (required): one of github, gitlab.\n"
    "- `web_origin` (required): an http(s) origin: scheme, host and "
    "optional port only.\n- `title` (optional): a non-empty string when present.\n\n"
    "Producer commands:\n\n"
    "`gh pr view {pr_number} --json url,title | {python} "
    '"{plugin_root}/scripts/resolve_pr_identity.py" --platform github '
    '--sha "$(git rev-parse HEAD)"`\n\n'
    "`glab mr view {pr_number} --output json | {python} "
    '"{plugin_root}/scripts/resolve_pr_identity.py" --platform gitlab '
    '--sha "$(git rev-parse HEAD)"`\n\n'
    "The title and URL reach the script only through the pipe."
)

_EXPECTED_PERMALINK_FORMATS = (
    "- `github`: blob `{origin}/{owner}/{repo}/blob/{sha}/{path}`; line "
    "`#L{start}`; range `#L{start}-L{end}`; ref `#{number}`; ref URL "
    "`{origin}/{owner}/{repo}/pull/{number}`.\n"
    "- `gitlab`: blob `{origin}/{owner}/{repo}/-/blob/{sha}/{path}`; line "
    "`#L{start}`; range `#L{start}-{end}`; ref `!{number}`; ref URL "
    "`{origin}/{owner}/{repo}/-/merge_requests/{number}`.\n"
    "- Encode owner, repo, and file paths one segment at a time with "
    "`encodeURIComponent` semantics; also percent-encode `!`, `'`, `(`, "
    "`)`, and `*`, while preserving `/` separators. A file path containing "
    "an empty, `.`, or `..` segment renders as a plain code span."
)

EXPECTED_BODIES = {
    (REPORT, "severity_legend"): (
        "Product mark: MARK (NAME). Severity emoji: C critical, L low.\n"
        "Rule source labels: documented_rule -> DR, code_comment -> CC, "
        "repo_precedent -> RP, self_inconsistency -> SI; unknown values -> RF.\n"
        "Always use the Unicode characters, never GitHub shortcodes "
        "(`:red_circle:`) \u2014 shortcodes do\nnot render in terminal/chat output."
    ),
    (REPORT, "permalink_formats"): _EXPECTED_PERMALINK_FORMATS,
    (REPORT, "inline_legend"): (
        "`{emoji}` is C critical / L low, `{SEVERITY}` is the normalized "
        "severity uppercased."
    ),
    (REPORT, "inline_sample"): _EXPECTED_INLINE_SAMPLE,
    (DELIVERY, "severity_legend"): (
        "Product mark: MARK (NAME). Severity emojis: C critical, L low.\n"
        "Rule source labels: documented_rule -> DR, code_comment -> CC, "
        "repo_precedent -> RP, self_inconsistency -> SI; unknown values -> RF."
    ),
    (DELIVERY, "summary_header"): "### MARK NAME",
    (DELIVERY, "inline_sample"): _EXPECTED_INLINE_SAMPLE,
    (DELIVERY, "delivery_identity"): (
        "- **Identity:** prepends `### MARK NAME` to `review_body` and appends "
        "`MARK *NAME*` to every rendered comment body \u2014 one mark per delivered "
        "surface, never one per finding. Never hand-type either."
    ),
    (SKILL, "chat_identity"): (
        "The final delivery summary opens with `MARK NAME` on its first line and "
        "carries no other\nemoji, except severity emoji when listing findings."
    ),
    (TRIAGE, "derived_waist_fields"): _EXPECTED_DERIVED_WAIST_FIELDS,
    (TRIAGE, "pr_identity_fields"): _EXPECTED_PR_IDENTITY_FIELDS,
    (PREFLIGHT, "derived_waist_fields"): _EXPECTED_DERIVED_WAIST_FIELDS,
    (HEADLESS, "headless_env_table"): (
        "| Variable | Values | Default |\n| --- | --- | --- |\n"
        "| `CODE_GAUNTLET_ALPHA` | `h-alpha` | `h-alpha` |\n"
        "| `CODE_GAUNTLET_BETA` | `h-beta` | `h-beta` |"
    ),
    (DELIVER_PHASE, "permalink_formats"): _EXPECTED_PERMALINK_FORMATS,
}


@pytest.mark.parametrize(
    ("symbol", "consumers"),
    [
        ("context", 9),
        ("investigation", 8),
        ("changed-anchor", 3),
        ("quality", 3),
        ("coverage", 1),
        ("lanes", 1),
        ("rules", 1),
    ],
)
def test_shared_guidance_updates_agent_contracts(monkeypatch, symbol, consumers):
    original = gen.DISCOVERY_SHARED[symbol]
    replacement = "Updated shared investigation guidance."
    monkeypatch.setitem(gen.DISCOVERY_SHARED, symbol, replacement)
    registry = gen.load_registry(str(ROOT))
    targets = gen.rendered_targets(str(ROOT), registry, "")
    updated = []
    for rel in gen.discovery_targets(registry):
        text = (ROOT / rel).read_text(encoding="utf-8")
        if original not in text:
            continue
        target = targets[rel]
        rendered = target if isinstance(target, str) else target(text)
        assert original not in rendered
        assert rendered.count(replacement) == 1
        assert isinstance(target, str) or target(rendered) == rendered
        updated.append(rel)
    assert len(updated) == consumers


@pytest.mark.parametrize("symbol", gen.VERIFICATION_SHARED)
def test_verification_guidance_updates_all_consumers(monkeypatch, symbol):
    registry = gen.load_registry(str(ROOT))
    original = gen.VERIFICATION_SHARED[symbol]
    if symbol == "confidence":
        original = original.format(**registry["anchorLimits"])
    replacement = "Updated verification evidence contract."
    monkeypatch.setitem(gen.VERIFICATION_SHARED, symbol, replacement)
    targets = gen.rendered_targets(str(ROOT), registry, "")
    for rel in gen.VERIFICATION_TARGETS:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert original in text
        rendered = targets[rel](text)
        assert original not in rendered
        assert rendered.count(replacement) == 1
        assert targets[rel](rendered) == rendered


def test_block_anchor():
    assert gen.splice(
        "before\nReturn JSON Schema (first-party direct dispatch):\n"
        "old schema\n\nOnly report findings\nafter\n",
        gen._DISCOVERY_ANCHOR,
        "new",
    ) == (
        "before\n<!-- generated-from-registry: do not edit; "
        "scripts/generate_contract_requirements.py -->\nnew\n"
        "<!-- /generated-from-registry -->\n\nOnly report findings\nafter\n"
    )


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("unrelated\n", "no generated block and no recognizable anchor"),
        (gen.MARKER_OPEN + "\n", "malformed generated-block markers (1 open, 0 close)"),
    ],
)
def test_block_diagnostic(text, message):
    with pytest.raises(CliError, match=re.escape(message)):
        gen.splice(text, gen._DISCOVERY_ANCHOR, "new")


@pytest.fixture
def field_registry():
    return {
        "required": ["id"],
        "canonicalFields": ["id", "claude_md_rule"],
        "dimensions": [
            {
                "requiredExtra": ["attack_vector"],
                "requiredWhenDimension": [],
                "extraFields": ["attack_vector"],
            },
            {
                "requiredExtra": [],
                "requiredWhenDimension": ["claude_md_rule"],
                "extraFields": [],
            },
        ],
    }


def test_required_column(field_registry):
    assert gen.rewrite_required_column(
        "| `id` | string | no | identifier |\n"
        "| `attack_vector` | string | security | no | exploit |\n"
        "| `claude_md_rule` | string | no | citation |\n"
        "| `not_a_real_field` | string | yes | invented |\n",
        field_registry,
    ) == (
        "| `id` | string | yes | identifier |\n"
        "| `attack_vector` | string | security | yes | exploit |\n"
        "| `claude_md_rule` | string | conditional | citation |\n"
        "| `not_a_real_field` | string | yes | invented |\n"
    )


def test_report_fields_preserve_row_descriptions():
    registry = gen.load_registry(str(ROOT))
    text = gen.rewrite_required_column(
        "### Per-dimension fields\n\n| old | table |\n\n", registry
    )
    for row in registry["dimensionRows"]:
        for field, schema in row["schemaExtra"].items():
            assert isinstance(schema, dict) and schema["description"]
            assert (
                f"| `{field}` | {schema['type']} | {row['dimension']} | "
                f"{gen.field_required_status(field, registry)} | {schema['description']} |"
            ) in text
    assert '"type":' not in text


@pytest.mark.parametrize(
    ("rel", "symbol", "expected"),
    [
        pytest.param(rel, symbol, body, id=rel.split("/")[-1] + ":" + symbol)
        for (rel, symbol), body in EXPECTED_BODIES.items()
        if (rel, symbol)
        not in {
            (DELIVERY, "inline_sample"),
            (TRIAGE, "derived_waist_fields"),
            (TRIAGE, "pr_identity_fields"),
            (PREFLIGHT, "derived_waist_fields"),
            (DELIVER_PHASE, "permalink_formats"),
        }
    ],
)
def test_identity_body(rel, symbol, expected):
    body = gen.identity_body(rel, symbol, deepcopy(IDENTITY), str(ROOT))
    assert "\n".join(body) == expected


def test_identity_body_inventory():
    assert set(EXPECTED_BODIES) | {
        (gen.REPORT_FORMAT_REL, "full_report_template"),
        (gen.REPORT_FORMAT_REL, "permalink_sample"),
    } == {
        (rel, symbol)
        for rel, symbols in gen.IDENTITY_FENCES.items()
        for symbol in symbols
    }


def test_identity_pair_diagnostic():
    with pytest.raises(CliError, match="duplicate open identity marker for alpha"):
        gen.find_identity_pairs(
            [
                "<!-- generated-from-registry-identity:alpha -->",
                "<!-- generated-from-registry-identity:alpha -->",
                "<!-- /generated-from-registry-identity:alpha -->",
            ],
            "x.md",
        )


def test_unknown_identity_body():
    with pytest.raises(CliError, match=r"no identity body for 'nope' in x.md"):
        gen.identity_body("x.md", "nope", IDENTITY, str(ROOT))


def test_undeclared_identity_fence():
    rel = DELIVERY
    text = "\n".join(
        line
        for symbol in [
            "severity_legend",
            "summary_header",
            "inline_sample",
            "delivery_identity",
            "bogus",
        ]
        for line in [
            f"<!-- generated-from-registry-identity:{symbol} -->",
            f"<!-- /generated-from-registry-identity:{symbol} -->",
        ]
    )
    with pytest.raises(
        CliError, match="identity marker pair\\(s\\) bogus match no declared symbol"
    ):
        gen.fill_identity_fences(text, rel, IDENTITY, str(ROOT))


def test_node_diagnostic(monkeypatch, tmp_path, invoke):
    def run(command, **kwargs):
        raise FileNotFoundError("node")

    monkeypatch.setattr(gen.proc, "run", run)
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(tmp_path), "--check"],
        tmp_path,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr.decode().startswith(
        "generate_contract_requirements: node 24 command failed: node "
        "--input-type=module -e "
    )
    assert result.stderr.count(b"\n") == 1


def test_command_drift(registry_tree, invoke):
    target = registry_tree / "agents/test-analyzer.md"
    original = target.read_bytes()
    target.write_text(
        original.decode().replace(
            '"criticality": {"type": "number"', '"criticality": {"type": "string"'
        ),
        encoding="utf-8",
    )
    broken = target.read_bytes()
    assert broken != original
    stale = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree), "--check"],
        registry_tree,
    )
    assert stale.returncode == 1
    assert stale.stdout == b""
    assert stale.stderr == (
        b"generate_contract_requirements: stale generated registry blocks: "
        b"agents/test-analyzer.md; run: python3 "
        b"scripts/generate_contract_requirements.py\n"
    )
    assert target.read_bytes() == broken
    repaired = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree)],
        registry_tree,
    )
    assert repaired.returncode == 0
    assert repaired.stderr == b""
    assert repaired.stdout == b"regenerated: agents/test-analyzer.md\n"
    assert target.read_bytes() == original
    current = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree), "--check"],
        registry_tree,
    )
    assert current.returncode == 0
    assert current.stdout == b"generated registry blocks are current\n"


def test_added_knob(registry_tree, invoke):
    path = registry_tree / "workflows/src/knobs.js"
    source = path.read_text(encoding="utf-8")
    row = (
        "  { key: 'added', modes: ['headless'], allowedSources: { "
        "headless: ['default'] }, "
        "rule: { kind: 'enum', values: ['value'] }, env: null, "
        "defaults: { headless: ['value', 'default'] }, "
        "type: 'string', waistPath: 'nested.added', waistMap: null, "
        "deriveWhen: null, nullReceipt: [], resolvedKey: false },\n"
    )
    path.write_text(source.replace("\n]);", "\n" + row + "]);", 1), encoding="utf-8")
    args = ["--repo-root", str(registry_tree)]
    stale = invoke("generate_contract_requirements", [*args, "--check"], registry_tree)
    assert stale.returncode == 1
    assert stale.stderr == (
        b"generate_contract_requirements: stale generated registry blocks: "
        b"skills/code-gauntlet/references/phase2-triage.md, "
        b"skills/code-gauntlet/references/phase1-preflight.md, "
        b"scripts/gauntlet/registry.py; run: python3 "
        b"scripts/generate_contract_requirements.py\n"
    )
    assert invoke("generate_contract_requirements", args, registry_tree).returncode == 0
    assert (
        invoke(
            "generate_contract_requirements", [*args, "--check"], registry_tree
        ).returncode
        == 0
    )


def test_command_identity_diagnostic(registry_tree, invoke):
    target = registry_tree / DELIVERY
    text = re.sub(
        r"<!-- generated-from-registry-identity:summary_header[^\n]*\n"
        r".*?<!-- /generated-from-registry-identity:summary_header -->\n",
        "",
        target.read_text(encoding="utf-8"),
        flags=re.DOTALL,
    )
    target.write_text(text, encoding="utf-8")
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree), "--check"],
        registry_tree,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert "no marker pair for identity symbol(s) summary_header" in (
        result.stderr.decode()
    )
    assert re.fullmatch(
        r"generate_contract_requirements: [^\n]+\n", result.stderr.decode()
    )


def test_both_report_regions(registry_tree, invoke):
    target = registry_tree / REPORT
    original = target.read_text(encoding="utf-8")
    broken = re.sub(r"(\| `id` \|[^\n]*?\| )yes( \|)", r"\g<1>no\2", original, count=1)
    broken = broken.replace("Product mark:", "HAND-EDITED LEGEND:", 1)
    assert broken != original
    target.write_text(broken, encoding="utf-8")
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree)],
        registry_tree,
    )
    assert result.returncode == 0
    assert target.read_text(encoding="utf-8") == original


def test_missing_registry(registry_tree, invoke):
    target = registry_tree / "scripts/gauntlet/registry.py"
    original = target.read_bytes()
    target.unlink()
    args = ["--repo-root", str(registry_tree)]
    stale = invoke("generate_contract_requirements", [*args, "--check"], registry_tree)
    assert stale.returncode == 1
    assert b"scripts/gauntlet/registry.py" in stale.stderr
    assert not target.exists()
    assert invoke("generate_contract_requirements", args, registry_tree).returncode == 0
    assert target.read_bytes() == original


def test_cold_registry_repair(registry_tree):
    shutil.copytree(ROOT / "scripts", registry_tree / "scripts", dirs_exist_ok=True)
    target = registry_tree / "scripts/gauntlet/registry.py"
    original = target.read_bytes()
    target.write_text(
        original.decode().replace("BRAND_MARK =", "ABSENT_BRAND_MARK =", 1),
        encoding="utf-8",
    )
    command = [sys.executable, "scripts/generate_contract_requirements.py"]
    stale = gen.proc.run([*command, "--check"], cwd=str(registry_tree))
    assert stale.returncode == 1
    assert "scripts/gauntlet/registry.py" in stale.stderr
    repaired = gen.proc.run(command, cwd=str(registry_tree))
    assert repaired.returncode == 0
    assert target.read_bytes() == original
    assert gen.proc.run([*command, "--check"], cwd=str(registry_tree)).returncode == 0


def test_identity_fill_order():
    rel = DELIVERY
    text = "\n".join(
        line
        for symbol in [
            "summary_header",
            "delivery_identity",
            "severity_legend",
            "inline_sample",
        ]
        for line in [
            f"<!-- generated-from-registry-identity:{symbol} -->",
            "STALE",
            f"<!-- /generated-from-registry-identity:{symbol} -->",
        ]
    )
    filled = gen.fill_identity_fences(text, rel, IDENTITY, str(ROOT))
    assert "STALE" not in filled
    expected = "\n".join(
        line
        for symbol in [
            "summary_header",
            "delivery_identity",
            "severity_legend",
            "inline_sample",
        ]
        for line in [
            f"<!-- generated-from-registry-identity:{symbol} -->",
            EXPECTED_BODIES[(rel, symbol)],
            f"<!-- /generated-from-registry-identity:{symbol} -->",
        ]
    )
    assert filled == expected
    assert gen.fill_identity_fences(expected, rel, IDENTITY, str(ROOT)) == expected


@pytest.fixture(scope="module")
def live_identity():
    return gen.load_registry(str(ROOT))


@pytest.mark.parametrize("depth", [0, 2, 6])
@pytest.mark.parametrize("object_depth", [0, 4])
@pytest.mark.parametrize(
    "values",
    [
        ["a_single_enum_value_" * 6],
        ["first_predicate", "second_predicate", "third_predicate"],
        [f"long_predicate_value_{i}" for i in range(12)],
    ],
)
def test_python_registry_wraps_nested_field_enums(
    live_identity, depth, object_depth, values
):
    identity = deepcopy(live_identity)
    schema = {"type": "string", "enum": values}
    for _ in range(depth):
        schema = {"type": "array", "items": schema}
    probe = {
        "type": "object",
        "properties": {"predicate": schema},
        "required": ["predicate"],
    }
    for _ in range(object_depth):
        probe = {
            "type": "object",
            "properties": {"nested_predicate": probe},
            "required": ["nested_predicate"],
        }
    identity["findingTypes"]["formatter_probe"] = probe
    rendered = gen.render_python_registry(identity)
    owner = "FormatterProbe" + "NestedPredicate" * object_depth
    alias = "_" + owner + "Predicate" + "Item" * depth + "_Literal"
    assert (
        f"{alias} = Literal[\n" in rendered
        or f"{alias} = (\n    Literal[\n" in rendered
    )
    if not object_depth:
        fields = rendered.split("class FormatterProbe(TypedDict):\n")[1].split("\n\n")[
            0
        ]
        assert all(len(line) <= 88 for line in fields.splitlines())
    namespace = {}
    exec(rendered, namespace)
    annotation = namespace[owner].__annotations__["predicate"]
    for _ in range(depth):
        (annotation,) = get_args(annotation)
    assert get_args(annotation) == tuple(values)


def test_registry_diagnostic(registry_tree, live_identity, monkeypatch, invoke):
    identity = deepcopy(live_identity)
    identity["findingTypes"]["id"] = "unknown"
    monkeypatch.setattr(gen, "load_registry", lambda root: identity)
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree), "--check"],
        registry_tree,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert "unknown finding schema type for Id: 'unknown'" in result.stderr.decode()
    assert re.fullmatch(
        r"generate_contract_requirements: [^\n]+\n", result.stderr.decode()
    )


def test_conditional_anchor_command(registry_tree, invoke):
    path = registry_tree / "agents/conventions-and-intent.md"
    original = path.read_bytes()
    stripped = b"\n".join(
        line
        for line in original.split(b"\n")
        if not line.startswith(
            (b"<!-- generated-from-registry:", b"<!-- /generated-from-registry -->")
        )
    )
    path.write_bytes(stripped)
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree)],
        registry_tree,
    )
    assert result.returncode == 0
    assert result.stderr == b""
    assert path.read_bytes() == original


def test_registry_source_projection(registry_tree, invoke):
    path = registry_tree / "workflows/src/injection.js"
    contents = path.read_text(encoding="utf-8")
    assert "FIX_MAX_LINES = 100" in contents
    path.write_text(
        contents.replace("FIX_MAX_LINES = 100", "FIX_MAX_LINES = 101"), encoding="utf-8"
    )
    args = ["--repo-root", str(registry_tree)]
    stale = invoke("generate_contract_requirements", [*args, "--check"], registry_tree)
    assert stale.returncode == 1
    assert stale.stdout == b""
    assert b"scripts/gauntlet/registry.py" in stale.stderr
    repaired = invoke("generate_contract_requirements", args, registry_tree)
    assert repaired.returncode == 0
    assert repaired.stderr == b""
    namespace: dict[str, Any] = {}
    exec(
        (registry_tree / "scripts/gauntlet/registry.py").read_text(encoding="utf-8"),
        namespace,
    )
    assert namespace["FIX_MAX_LINES"] == 101


def test_supplemental_reviewer_registration_generates_agent_manifest_and_dispatch(
    registry_tree, invoke
):
    source = registry_tree / "workflows/src/registry.js"
    original = source.read_text(encoding="utf-8")
    row = "  { agentType: 'code-gauntlet:probe-reader', dimensions: ['bug'], dispatch: 'uncovered', optIn: false, conditionalFlag: 'deep', label: 'Probe', objective: 'Inspect assigned regions.', guidance: ['context'], tools: ['Read'], color: 'cyan', modelOverride: 'sonnet' },\n"
    source.write_text(
        original.replace(
            "export const DISCOVERY_REVIEWERS = deepFreeze([\n",
            "export const DISCOVERY_REVIEWERS = deepFreeze([\n" + row,
        ).replace(
            "'gap-hunter': 'high', validator:",
            "'probe-reader': 'high', 'gap-hunter': 'high', validator:",
        ),
        encoding="utf-8",
        newline="",
    )
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree)],
        registry_tree,
    )
    assert result.returncode == 0, result.stderr
    contract = (registry_tree / "agents/probe-reader.md").read_text(encoding="utf-8")
    assert 'tools: "Read"' in contract and "Inspect assigned regions." in contract
    manifest = json.loads(
        (registry_tree / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
    )
    assert "./agents/probe-reader.md" in manifest["agents"]
    result = gen.proc.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import { discover as rawDiscover } from './workflows/src/discover.js';
import { withPreparedPlan } from './workflows/test/helpers/diskDiscovery.js';
const discover=(ctx,input)=>withPreparedPlan(ctx,input,rawDiscover);
const labels = [];
await discover({agent: async (_, opts) => {labels.push(opts.agentType); return {findings:[],complete:true,total_seen:0,read_regions:[],removed_test_audit:[]};},parallel:async ts=>Promise.all(ts.map(t=>t()))},
{contextPath:'/prepared', contextLines:10, discoveryPlan:{version:2,status:'available',fact_packets:[],regions:[{id:'unread',file:'source',line_start:1,line_end:2,reads:[{offset:3,limit:2,bytes:100}]}]}});
console.log(JSON.stringify(labels));
""",
        ],
        cwd=str(registry_tree),
        check=True,
    )
    assert "code-gauntlet:probe-reader" in json.loads(result.stdout)


def test_supplemental_role_frontmatter_and_read_contract_have_single_owners(
    registry_tree, invoke
):
    source = registry_tree / "workflows/src/registry.js"
    original = source.read_text(encoding="utf-8")
    objective = 'Quoted: "value"\nname: shadow'
    changed, replacements = re.subn(
        r"(agentType: 'code-gauntlet:gap-hunter'.*?objective: )'(?:\\.|[^'\\])*'",
        lambda match: match[1] + json.dumps(objective),
        original,
        count=1,
        flags=re.S,
    )
    assert replacements == 1
    changed = (
        changed.replace(
            "tools: ['Read'], color: 'cyan', modelOverride: 'sonnet'",
            "tools: ['Read', 'Grep'], color: 'purple', modelOverride: 'haiku'",
        )
        .replace("'gap-hunter': 'high', validator:", "validator:")
        .replace(
            "  'claude-opus-5-5': {",
            "  'claude-haiku-4-5-20251001': { effort: { 'gap-hunter': 'medium' }, reporting: 'stated_bar' },\n"
            "  'claude-opus-5-5': {",
        )
    )
    assert changed != original
    source.write_text(changed, encoding="utf-8", newline="")
    canonical = (
        registry_tree / "skills/code-gauntlet/references/complete-read-contract.md"
    )
    text = canonical.read_text(encoding="utf-8").replace(
        "check that you reached the measured end or exhaust the file.",
        "CANONICAL_READ_SENTINEL.",
    )
    canonical.write_text(text, encoding="utf-8", newline="")
    result = invoke(
        "generate_contract_requirements",
        ["--repo-root", str(registry_tree)],
        registry_tree,
    )
    assert result.returncode == 0, result.stderr
    generated = (registry_tree / "agents/gap-hunter.md").read_text(encoding="utf-8")
    header = generated.split("---\n", 2)[1]
    fields = {
        key: json.loads(value)
        for key, value in (line.split(": ", 1) for line in header.split("\n") if line)
    }
    assert fields["description"] == objective
    assert fields["effort"] == "medium" and fields["color"] == "purple"
    assert fields["model"] == "haiku" and fields["tools"] == "Read, Grep"
    assert fields["name"] == "gap-hunter"
    assert "CANONICAL_READ_SENTINEL" in generated
    assert gen.REPORTING_PROMPTS["stated_bar"] in generated


def test_model_profile_generates_pinned_agents_and_reporting(registry_tree, invoke):
    registry = registry_tree / "workflows/src/registry.js"
    source = registry.read_text(encoding="utf-8")
    registry.write_text(
        source.replace("'bug-detector': 'high'", "'bug-detector': 'medium'")
        .replace(
            "validator: 'medium', challenger: 'high'",
            "validator: 'high', challenger: 'medium'",
        )
        .replace(
            "    reporting: 'every_issue', challenge: 'finding', inlineBar: null, reviewers: null,",
            "    reporting: 'stated_bar', challenge: 'finding', inlineBar: null, reviewers: null,",
            1,
        ),
        encoding="utf-8",
    )
    args = ["--repo-root", str(registry_tree)]
    result = invoke("generate_contract_requirements", args, registry_tree)
    assert result.returncode == 0, result.stderr
    for agent, effort in (
        ("bug-detector", "medium"),
        ("validator", "high"),
        ("challenger", "medium"),
    ):
        text = (registry_tree / f"agents/{agent}.md").read_text(encoding="utf-8")
        assert f"\neffort: {effort}\n" in text
    for name in ("bug-detector", "code-simplifier", "gap-hunter"):
        text = (registry_tree / f"agents/{name}.md").read_text(encoding="utf-8")
        assert gen.REPORTING_PROMPTS["stated_bar"] in text
        assert gen.REPORTING_PROMPTS["every_issue"] not in text
    security = registry_tree / "agents/security-reviewer.md"
    assert security.read_bytes() == (ROOT / "agents/security-reviewer.md").read_bytes()
    assert (
        invoke(
            "generate_contract_requirements", [*args, "--check"], registry_tree
        ).returncode
        == 0
    )


def test_reader_contracts_name_every_confirmed_consequence():
    registry = gen.load_registry(str(ROOT))
    for rel in gen.VERIFICATION_TARGETS:
        tokens = set(re.findall(r"\b\w+\b", (ROOT / rel).read_text(encoding="utf-8")))
        assert set(registry["confirmedVerdictRoutes"]) <= tokens


def test_unknown_reviewer_guidance_names_the_choices():
    with pytest.raises(CliError, match=r"\['typo'\] is not one of .*investigation"):
        gen.role_guidance(["context", "typo"], reporting="every_issue")


def test_an_unknown_reporting_mode_names_the_choices():
    with pytest.raises(CliError, match=r"'all' is not one of .*every_issue"):
        gen.reporting_prompt("all")
