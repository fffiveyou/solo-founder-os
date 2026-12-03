#!/usr/bin/env python3
"""Read-only structure checks; CHECK PASS never grants human approval."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

PHASES = (
    "validate-idea", "cut-mvp", "monetization-check",
    "codex-task-writer", "launch-check", "review",
)
STAGE_DECISIONS = {
    1: ("EXPLORE", "HOLD", "KILL"),
    2: ("PLAN", "NARROW", "HOLD", "KILL"),
    3: ("GO", "HOLD", "NARROW", "KILL"),
    4: ("PLAN", "HOLD", "KILL"),
    5: ("PLAN", "HOLD", "KILL"),
    6: ("REVIEW", "GO", "HOLD", "NARROW", "KILL"),
}
FIELDS = ("输入", "输出", "判定条件", "Human Gate", "Prompt")
IGNORED_DIRS = {".git", "__pycache__", ".pytest_cache"}
LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(<[^>]*>|(?:\\.|[^\s()]|\([^()]*\))*)(?:\s+[\"'][^\n]*?[\"'])?\s*\)")
REFERENCE = re.compile(r"!?\[([^\]\n]+)\]\[([^\]\n]*)\]")
DEFINITION = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*(<[^>]+>|\S+).*$", re.M)


def prose(text: str) -> str:
    """Exclude fenced examples and inline code from Markdown link checks."""
    result, fence = [], None
    for line in text.splitlines():
        mark = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence is not None:
            if mark and mark[1][0] == fence[0] and len(mark[1]) >= len(fence):
                fence = None
            result.append("")
        elif mark:
            fence = mark[1]
            result.append("")
        else:
            result.append(re.sub(r"(`+).*?\1", "", line))
    return "\n".join(result)


def links(text: str) -> tuple[list[str], list[str]]:
    text = prose(text)
    definitions = {m[1].strip().casefold(): m[2] for m in DEFINITION.finditer(text)}
    body = DEFINITION.sub("", text)
    targets = [m[1].strip("<>") for m in LINK.finditer(body)]
    missing = []
    for match in REFERENCE.finditer(body):
        key = (match[2] or match[1]).strip().casefold()
        if key in definitions:
            targets.append(definitions[key].strip("<>"))
        else:
            missing.append(key)
    # A shortcut reference is valid only when its definition exists.
    for match in re.finditer(r"(?<!!)\[([^\]\n]+)\](?![\[(])", body):
        key = match[1].strip().casefold()
        if key in definitions:
            targets.append(definitions[key].strip("<>"))
    return targets, missing


def anchors(text: str) -> set[str]:
    found, counts = set(), {}
    # Preserve inline heading text, while excluding fenced examples.
    text = re.sub(r"(?m)^(`{3,}|~{3,}).*?\n[\s\S]*?^\1\s*$", "", text)
    for line in text.splitlines():
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)(?:\s+#+)?\s*$", line)
        if not match:
            continue
        value = re.sub(r"<[^>]+>", "", match[1]).strip().lower()
        value = re.sub(r"[^\w\-\s]", "", value, flags=re.UNICODE).replace(" ", "-")
        count = counts.get(value, 0)
        counts[value] = count + 1
        found.add(value if count == 0 else f"{value}-{count}")
    found.update(re.findall(r"\b(?:id|name)=[\"']([^\"']+)[\"']", text))
    return found


def local_target(root: Path, source: Path, href: str) -> tuple[Path | None, str, str | None]:
    try:
        split = urlsplit(href)
    except ValueError:
        return None, "", f"malformed link target: {href}"
    if split.scheme or split.netloc:
        if split.scheme.lower() in {"file", "javascript", "data"}:
            return None, "", f"unsupported link scheme: {href}"
        return None, "", None
    path = unquote(split.path)
    if "\\" in path or path.startswith("/"):
        return None, "", f"use a repository-relative path: {href}"
    target = (source.parent / path).resolve() if path else source.resolve()
    if target != root and root not in target.parents:
        return None, "", f"link escapes repository: {href}"
    return target, unquote(split.fragment), None


def check_links(root: Path, source: Path, text: str) -> list[str]:
    errors = []
    targets, missing = links(text)
    errors.extend(f"undefined link reference: {key}" for key in missing)
    for href in targets:
        target, fragment, error = local_target(root, source, href)
        if error:
            errors.append(error)
        elif target is None:
            continue  # External URLs are not fetched by this offline checker.
        elif not target.exists():
            errors.append(f"broken internal link: {href}")
        elif fragment:
            if not target.is_file() or target.suffix.lower() != ".md":
                errors.append(f"anchor target is not Markdown: {href}")
            elif fragment not in anchors(target.read_text(encoding="utf-8-sig")):
                errors.append(f"missing anchor: {href}")
    return errors


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def string_list(value: object, allow_empty: bool = False) -> bool:
    return isinstance(value, list) and (allow_empty or bool(value)) and all(nonempty(x) for x in value)


def iso_date(value: object) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def validate_record(record: object) -> list[str]:
    """Validate consistency, not truth or sufficiency of claimed evidence."""
    errors: list[str] = []

    def require(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    if not isinstance(record, dict):
        return ["record must be a JSON object"]
    require(type(record.get("schema_version")) is int and record["schema_version"] == 1, "schema_version must be 1")
    require(nonempty(record.get("id")), "record id is required")
    mode = record.get("mode")
    require(mode in ("real", "simulation"), "mode must be real or simulation")
    require(record.get("route") in ("kill", "narrow", "go"), "invalid route")
    require(record.get("decision") in ("KILL", "NARROW", "HOLD", "GO"), "invalid overall decision")
    require(type(record.get("development_allowed")) is bool, "development_allowed must be boolean")
    raw_claims = record.get("claims")
    if not isinstance(raw_claims, list) or not raw_claims:
        return errors + ["claims must be a nonempty list"]
    claims = {}
    categories = {"demand", "commitment", "pricing", "delivery", "publication", "usage", "constraint", "other"}
    for item in raw_claims:
        if not isinstance(item, dict):
            errors.append("each claim must be an object")
            continue
        claim_id = item.get("id")
        if not nonempty(claim_id):
            errors.append("claim id is required")
            continue
        require(claim_id not in claims, f"duplicate claim id: {claim_id}")
        claims[claim_id] = item
        require(item.get("kind") in ("fact", "assumption", "simulation"), f"{claim_id}: invalid evidence kind")
        require(isinstance(item.get("category"), str) and item["category"] in categories, f"{claim_id}: invalid evidence category")
        for field in ("statement", "source", "limitations"):
            require(nonempty(item.get(field)), f"{claim_id}: {field} is required")
        require(isinstance(item.get("observed_on"), str), f"{claim_id}: observed_on must be a string")
        if item.get("kind") == "fact":
            require(iso_date(item.get("observed_on")), f"{claim_id}: fact requires an ISO observation date")
    raw_stages = record.get("stages")
    if not isinstance(raw_stages, list) or not raw_stages:
        return errors + ["stages must be a nonempty list"]
    stages = {}
    for expected_id, stage in enumerate(raw_stages, 1):
        if not isinstance(stage, dict):
            errors.append("each stage must be an object")
            continue
        stage_id = stage.get("id")
        if type(stage_id) is not int or stage_id != expected_id or stage_id > 6:
            errors.append("stage ids must be consecutive 1..6, with no gaps or duplicates")
            continue
        stages[stage_id] = stage
        label = f"stage {stage_id}"
        require(stage.get("status") in ("DONE", "PLANNED", "SIMULATED", "BLOCKED"), f"{label}: invalid status")
        if stage.get("status") == "PLANNED":
            require(mode == "real", f"{label}: PLANNED is reserved for real records")
            require(stage_id in (4, 5), f"{label}: PLANNED is only valid for stages 4 and 5")
        require(stage.get("decision") in STAGE_DECISIONS[stage_id], f"{label}: invalid decision for this stage")
        for field in ("inputs", "outputs", "claims"):
            require(string_list(stage.get(field)), f"{label}: {field} must be a nonempty string list")
        refs = stage.get("claims") if string_list(stage.get("claims")) else []
        require(all(ref in claims for ref in refs), f"{label}: unknown claim reference")
        gate = stage.get("gate")
        if not isinstance(gate, dict):
            errors.append(f"{label}: gate must be an object")
            continue
        require(gate.get("status") in ("NOT_REQUIRED", "PENDING", "PASS"), f"{label}: invalid gate status")
        for field in ("reviewer", "reviewed_on"):
            require(isinstance(gate.get(field), str), f"{label}: gate {field} must be a string")
        require(nonempty(gate.get("scope")), f"{label}: gate scope is required")
        evidence = gate.get("evidence") if string_list(gate.get("evidence"), True) else []
        require(string_list(gate.get("evidence"), True), f"{label}: gate evidence must be a string list")
        require(all(ref in claims for ref in evidence), f"{label}: unknown gate evidence reference")
        if stage_id <= 2:
            require(gate.get("status") == "NOT_REQUIRED", f"{label}: gate must be NOT_REQUIRED")
        else:
            require(gate.get("status") in ("PENDING", "PASS"), f"{label}: gate must be PENDING or PASS")
        if stage_id in (3, 6) and stage.get("decision") == "GO":
            require(mode == "real" and stage.get("status") == "DONE" and gate.get("status") == "PASS",
                    f"{label}: GO requires real mode, DONE status and human gate PASS")
        if gate.get("status") == "PASS":
            require(mode == "real", f"{label}: simulation cannot pass a human gate")
            require(nonempty(gate.get("reviewer")) and iso_date(gate.get("reviewed_on")), f"{label}: PASS requires reviewer and ISO review date")
            require(bool(evidence) and all(claims.get(ref, {}).get("kind") == "fact" for ref in evidence), f"{label}: PASS requires factual evidence only")
            require(stage.get("status") in ("DONE", "PLANNED"), f"{label}: PASS requires DONE or PLANNED status")
        if mode == "simulation":
            require(stage.get("status") != "DONE", f"{label}: simulation cannot be DONE")
            require(not gate.get("reviewer") and not gate.get("reviewed_on"), f"{label}: simulation cannot impersonate a human reviewer")
        if stage.get("decision") == "KILL":
            require(expected_id == len(raw_stages), f"{label}: KILL must terminate the record")
            require(record.get("decision") == "KILL", "stage KILL requires overall KILL")

    def gate_of(number: int) -> dict:
        value = stages.get(number, {}).get("gate", {})
        return value if isinstance(value, dict) else {}

    def done(number: int) -> bool:
        return stages.get(number, {}).get("status") == "DONE"

    def facts(refs: object) -> set[str]:
        if not string_list(refs, True):
            return set()
        return {claims[ref]["category"] for ref in refs if ref in claims and claims[ref].get("kind") == "fact" and isinstance(claims[ref].get("category"), str) and claims[ref]["category"] in categories}

    g1 = gate_of(3)
    if done(3):
        require(g1.get("status") == "PASS", "stage 3 DONE requires G1 PASS")
    if g1.get("status") == "PASS":
        require(all(done(x) for x in (1, 2, 3)), "G1 PASS requires stages 1-3 DONE")
        require(stages.get(1, {}).get("decision") == "EXPLORE", "G1 PASS requires stage 1 EXPLORE")
        require(stages.get(2, {}).get("decision") in ("PLAN", "NARROW"), "G1 PASS requires stage 2 PLAN or NARROW")
        require(stages.get(3, {}).get("decision") == "GO", "G1 PASS requires stage 3 GO")
        require({"demand", "commitment"} <= facts(g1.get("evidence")), "G1 PASS requires factual demand and commitment evidence")
    allowed = record.get("development_allowed") is True
    if mode == "simulation":
        require(not allowed, "simulation cannot authorize development")
        require(record.get("decision") != "GO", "simulation overall decision cannot be GO")
    if allowed or record.get("decision") == "GO":
        require(mode == "real" and g1.get("status") == "PASS", "development/GO requires real mode and G1 PASS")
    if record.get("decision") == "GO":
        require(allowed, "GO requires development_allowed=true")
    if record.get("decision") in ("KILL", "NARROW"):
        require(not allowed, "KILL/NARROW cannot authorize development")
    if record.get("decision") == "KILL":
        require(any(s.get("decision") == "KILL" for s in stages.values()), "overall KILL requires a terminal stage KILL")
    for number in range(4, 7):
        stage = stages.get(number, {})
        gate = gate_of(number)
        if done(number) or stage.get("status") == "PLANNED" or gate.get("status") == "PASS":
            require(mode == "real" and g1.get("status") == "PASS", f"stage {number}: real completion requires G1 PASS")
            require(all(done(x) for x in range(1, number)), f"stage {number}: prior stages must be DONE")
            require(gate.get("status") == "PASS", f"stage {number}: DONE/PLANNED requires its human gate PASS")
        if number == 4 and gate.get("status") == "PASS":
            require(gate == g1, "stage 4 must inherit G1 without changing approval")
        if number == 4 and done(number):
            require("delivery" in facts(stage.get("claims")), "stage 4 DONE requires factual delivery evidence")
        if number == 5 and gate.get("status") == "PASS":
            require("delivery" in facts(gate.get("evidence")), "G2 PASS requires factual delivery evidence")
        if number == 5 and done(number):
            require("publication" in facts(stage.get("claims")), "stage 5 DONE requires factual publication evidence")
        if number == 6 and gate.get("status") == "PASS":
            require(done(number), "G3 PASS requires stage 6 DONE")
        if number == 6 and (done(number) or gate.get("status") == "PASS"):
            require("usage" in facts(stage.get("claims")), "stage 6 DONE requires factual usage evidence")
            require("usage" in facts(gate.get("evidence")), "G3 PASS requires factual usage evidence")
    return errors


def check_record_text(text: str) -> list[str]:
    blocks = re.findall(r"(?ms)^\s*```json\s*\n(.*?)^\s*```\s*$", text)
    if len(blocks) != 1:
        return ["case must contain exactly one fenced json record"]
    def unique_keys(pairs: list[tuple[str, object]]) -> dict:
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    try:
        record = json.loads(blocks[0], object_pairs_hook=unique_keys)
    except ValueError as exc:
        return [f"invalid case JSON: {exc}"]
    errors = validate_record(record)
    body = prose(text)
    for label in ("事实", "假设", "模拟"):
        if label not in body:
            errors.append(f"case prose must explicitly label {label}")
    return errors


def repository_files(root: Path) -> set[Path]:
    return {p for p in root.rglob("*") if p.is_file() and not (set(p.relative_to(root).parts) & IGNORED_DIRS)}


def check_repository(root: Path) -> list[str]:
    root = root.resolve()
    if not root.is_dir():
        return [f"repository directory not found: {root}"]
    errors, texts = [], {}
    files = repository_files(root)
    for path in sorted(files):
        if path.is_symlink():
            errors.append(f"{path.relative_to(root)}: symlink files are not supported")
            continue
        if path.suffix.lower() == ".md":
            try:
                texts[path] = path.read_text(encoding="utf-8-sig")
                errors.extend(f"{path.relative_to(root)}: {error}" for error in check_links(root, path, texts[path]))
            except (OSError, UnicodeError) as exc:
                errors.append(f"{path.relative_to(root)}: cannot read UTF-8 Markdown: {exc}")
    for phase in PHASES:
        path = root / "skills" / phase / "prompt.md"
        if path not in texts:
            errors.append(f"missing stage document: {path.relative_to(root)}")
            continue
        text = texts[path]
        for field in FIELDS:
            match = re.search(r"(?ms)^## " + re.escape(field) + r"\s*\n(.*?)(?=^## |\Z)", text)
            if not match or not match[1].strip():
                errors.append(f"{path.relative_to(root)}: missing/empty field {field}")
    examples = sorted((root / "examples").glob("*.md"))
    if not examples:
        errors.append("examples: at least one case is required")
    for path in examples:
        if path in texts:
            errors.extend(f"{path.relative_to(root)}: {error}" for error in check_record_text(texts[path]))
    readme = root / "README.md"
    sections = re.findall(r"(?s)<!-- inventory:start -->(.*?)<!-- inventory:end -->", texts.get(readme, ""))
    if len(sections) != 1:
        errors.append("README.md: exactly one inventory:start/end section is required")
    else:
        listed = set()
        for href in links(sections[0])[0]:
            target, fragment, error = local_target(root, readme, href)
            if error or target is None or fragment or not target.is_file():
                errors.append(f"README.md inventory: must link directly to a repository file: {href}")
            elif target in listed:
                errors.append(f"README.md inventory: duplicate file: {href}")
            else:
                listed.add(target)
        for path in sorted(files - listed):
            errors.append(f"README.md inventory: unindexed file: {path.relative_to(root)}")
        for path in sorted(listed - files):
            errors.append(f"README.md inventory: non-maintained file: {path.relative_to(root)}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="repository root")
    parser.add_argument("--record", type=Path, help="check one Markdown record instead of the repository")
    args = parser.parse_args(argv)
    try:
        errors = check_record_text(args.record.read_text(encoding="utf-8-sig")) if args.record else check_repository(args.root)
    except (OSError, UnicodeError) as exc:
        errors = [str(exc)]
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"CHECK FAIL: {len(errors)} error(s)")
        return 1
    print("CHECK PASS: structure and consistency only; human gates and evidence truth are not verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
