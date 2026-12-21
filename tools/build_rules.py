#!/usr/bin/env python3
"""Single Source of Truth (SSOT) rule-set compiler for EpochTX/EpochTX.

Reads canonical rule sources from rules/sources/<Name>.txt and deterministically
generates multi-client formats:
  - rules/<Name>/<Name>.list      (Surge / Loon / Shadowrocket)
  - rules/<Name>/<Name>.yaml      (Mihomo / Clash classical)
  - rules/<Name>/<Name>.qx.list   (Quantumult X)
  - rules/<Name>/<Name>.json      (sing-box / NetProxy rule-set source v2)
  - rules/<Name>/<Name>.srs       (sing-box / NetProxy binary, via `sing-box`)
  - rules/<Name>/<Name>.mrs       (Mihomo binary domain, pure-domain sets only, via `mihomo`)
  - rules/HKBank.lsr              (legacy HKBank compatibility mirror)

Zero external Python dependencies (Python 3.10+ stdlib only).
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES_DIR = ROOT / "rules" / "sources"
RULES_DIR = ROOT / "rules"

SUPPORTED_TYPES = frozenset(("DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "IP-CIDR", "IP-CIDR6"))
DOMAIN_ONLY_TYPES = frozenset(("DOMAIN", "DOMAIN-SUFFIX"))
IP_TYPES = frozenset(("IP-CIDR", "IP-CIDR6"))
QX_TYPE_MAP = {
    "DOMAIN": "host",
    "DOMAIN-SUFFIX": "host-suffix",
    "DOMAIN-KEYWORD": "host-keyword",
    "IP-CIDR": "ip-cidr",
    "IP-CIDR6": "ip6-cidr",
}
_DOMAIN_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$", re.IGNORECASE)
_KEYWORD_RE = re.compile(r"^[a-z0-9._-]+$", re.IGNORECASE)


@dataclass(frozen=True)
class RulesetSpec:
    name: str
    qx_policy: str
    build_mrs: bool
    legacy_lsr: bool = False


RULESETS: tuple[RulesetSpec, ...] = (
    RulesetSpec("AI", qx_policy="AI服务", build_mrs=True),
    RulesetSpec("Agent", qx_policy="Agent", build_mrs=True),
    RulesetSpec("HKBank", qx_policy="direct", build_mrs=True, legacy_lsr=True),
    RulesetSpec("Direct", qx_policy="direct", build_mrs=True),
    RulesetSpec("AdSDK", qx_policy="reject", build_mrs=True),
    RulesetSpec("SteamCN", qx_policy="direct", build_mrs=True),
    RulesetSpec("OneDrive", qx_policy="proxy", build_mrs=True),
)


@dataclass(frozen=True)
class ParsedItem:
    kind: str  # "comment" | "blank" | "rule"
    raw: str
    rule_type: str = ""
    value: str = ""
    options: tuple[str, ...] = ()


def parse_source(path: Path, spec: RulesetSpec) -> list[ParsedItem]:
    items: list[ParsedItem] = []
    seen: set[tuple[str, str]] = set()
    for lineno, raw_line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            items.append(ParsedItem("blank", ""))
            continue
        if line.startswith("#"):
            items.append(ParsedItem("comment", line))
            continue

        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 2:
            raise ValueError(f"{path.name}:{lineno}: malformed rule: {line}")
        rtype = parts[0].upper()
        value = parts[1]
        options = tuple(p.lower() for p in parts[2:] if p)

        if rtype not in SUPPORTED_TYPES:
            raise ValueError(f"{path.name}:{lineno}: unsupported or disallowed rule type '{rtype}'")

        if rtype in DOMAIN_ONLY_TYPES:
            value = value.lower().lstrip(".")
            if not _DOMAIN_RE.fullmatch(value):
                raise ValueError(f"{path.name}:{lineno}: invalid domain '{value}'")
            if options:
                raise ValueError(f"{path.name}:{lineno}: unexpected options on {rtype}: {options}")
        elif rtype == "DOMAIN-KEYWORD":
            value = value.lower()
            if not _KEYWORD_RE.fullmatch(value):
                raise ValueError(f"{path.name}:{lineno}: invalid keyword '{value}'")
            if options:
                raise ValueError(f"{path.name}:{lineno}: unexpected options on {rtype}: {options}")
        elif rtype in IP_TYPES:
            net = ipaddress.ip_network(value, strict=False)
            if rtype == "IP-CIDR" and net.version != 4:
                raise ValueError(f"{path.name}:{lineno}: IP-CIDR must be IPv4: {value}")
            if rtype == "IP-CIDR6" and net.version != 6:
                raise ValueError(f"{path.name}:{lineno}: IP-CIDR6 must be IPv6: {value}")
            value = str(net)
            if "no-resolve" not in options:
                raise ValueError(f"{path.name}:{lineno}: {rtype} rule must specify no-resolve")

        if spec.build_mrs and rtype not in DOMAIN_ONLY_TYPES:
            raise ValueError(
                f"{path.name}:{lineno}: {spec.name} is configured for Mihomo .mrs (domain-only), "
                f"cannot include {rtype} without semantic loss"
            )

        dedup_key = (rtype, value)
        if dedup_key in seen:
            raise ValueError(f"{path.name}:{lineno}: duplicate rule {rtype},{value}")
        seen.add(dedup_key)
        items.append(ParsedItem("rule", line, rtype, value, options))

    if not any(i.kind == "rule" for i in items):
        raise ValueError(f"{path.name}: contains zero rules")
    return items


def _header(spec: RulesetSpec, fmt_desc: str) -> list[str]:
    return [
        f"# Auto-generated from rules/sources/{spec.name}.txt — DO NOT EDIT DIRECTLY.",
        f"# Target: {fmt_desc}",
    ]


def _format_rule_line(item: ParsedItem) -> str:
    if item.options:
        return f"{item.rule_type},{item.value},{','.join(item.options)}"
    return f"{item.rule_type},{item.value}"


def render_list(spec: RulesetSpec, items: list[ParsedItem]) -> str:
    lines = _header(spec, "Surge / Loon / Shadowrocket (.list)")
    for item in items:
        if item.kind == "blank":
            lines.append("")
        elif item.kind == "comment":
            lines.append(item.raw)
        else:
            lines.append(_format_rule_line(item))
    return "\n".join(lines).rstrip("\n") + "\n"


def render_yaml(spec: RulesetSpec, items: list[ParsedItem]) -> str:
    lines = _header(spec, "Mihomo / Clash Meta classical (.yaml)")
    lines.append("payload:")
    for item in items:
        if item.kind == "blank":
            lines.append("")
        elif item.kind == "comment":
            lines.append("  " + item.raw)
        else:
            lines.append("  - " + _format_rule_line(item))
    return "\n".join(lines).rstrip("\n") + "\n"


def render_qx(spec: RulesetSpec, items: list[ParsedItem]) -> str:
    lines = _header(spec, f"Quantumult X (.qx.list, default policy={spec.qx_policy})")
    for item in items:
        if item.kind == "blank":
            lines.append("")
        elif item.kind == "comment":
            lines.append(item.raw)
        else:
            qtype = QX_TYPE_MAP[item.rule_type]
            if item.options:
                lines.append(f"{qtype},{item.value},{spec.qx_policy},{','.join(item.options)}")
            else:
                lines.append(f"{qtype},{item.value},{spec.qx_policy}")
    return "\n".join(lines).rstrip("\n") + "\n"


def render_singbox_json(items: list[ParsedItem]) -> str:
    domains: list[str] = []
    suffixes: list[str] = []
    keywords: list[str] = []
    cidrs: list[str] = []
    for item in items:
        if item.kind != "rule":
            continue
        if item.rule_type == "DOMAIN":
            domains.append(item.value)
        elif item.rule_type == "DOMAIN-SUFFIX":
            suffixes.append(item.value)
        elif item.rule_type == "DOMAIN-KEYWORD":
            keywords.append(item.value)
        elif item.rule_type in IP_TYPES:
            cidrs.append(item.value)
    rule_obj: dict[str, list[str]] = {}
    if domains:
        rule_obj["domain"] = domains
    if suffixes:
        rule_obj["domain_suffix"] = suffixes
    if keywords:
        rule_obj["domain_keyword"] = keywords
    if cidrs:
        rule_obj["ip_cidr"] = cidrs
    payload = {"version": 2, "rules": [rule_obj]}
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def render_mihomo_domain_text(items: list[ParsedItem]) -> list[str]:
    lines: list[str] = []
    for item in items:
        if item.kind != "rule":
            continue
        if item.rule_type == "DOMAIN":
            lines.append(item.value)
        elif item.rule_type == "DOMAIN-SUFFIX":
            lines.append(f"+.{item.value}")
        else:
            raise ValueError(f"Non-domain rule cannot be compiled to .mrs: {item.rule_type},{item.value}")
    return lines


def atomic_write_bytes(path: Path, data: bytes) -> bool:
    """Write bytes atomically only when changed. Return True if file was modified."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and path.read_bytes() == data:
        return False
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write(data)
        tmp_path.replace(path)
    except Exception:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
        raise
    return True


def _normalize_singbox_rules(obj: dict) -> dict[str, set[str]]:
    buckets: dict[str, set[str]] = {"domain": set(), "domain_suffix": set(), "domain_keyword": set(), "ip_cidr": set()}
    for rule in obj.get("rules") or []:
        for key in buckets:
            val = rule.get(key)
            if isinstance(val, str):
                buckets[key].add(val.lower())
            elif isinstance(val, list):
                buckets[key].update(str(v).lower() for v in val)
    return buckets


def compile_srs(sing_box: str, json_text: str, target_srs: Path, *, check: bool) -> bool:
    expected = _normalize_singbox_rules(json.loads(json_text))
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_dir = Path(tmpdir)
        src_json = tmp_dir / "source.json"
        out_srs = tmp_dir / "out.srs"
        dec_json = tmp_dir / "decompiled.json"
        src_json.write_text(json_text, encoding="utf-8")

        if check:
            if not target_srs.is_file():
                raise ValueError(f"Missing compiled sing-box binary: {target_srs.relative_to(ROOT)}")
            subprocess.run(
                [sing_box, "rule-set", "decompile", "--output", str(dec_json), str(target_srs)],
                check=True,
                capture_output=True,
                text=True,
            )
            got = _normalize_singbox_rules(json.loads(dec_json.read_text(encoding="utf-8")))
            if got != expected:
                raise ValueError(f"{target_srs.relative_to(ROOT)} is out of sync with source")
            return False

        subprocess.run(
            [sing_box, "rule-set", "compile", "--output", str(out_srs), str(src_json)],
            check=True,
            capture_output=True,
            text=True,
        )
        # Round-trip semantic verification before replacing target.
        subprocess.run(
            [sing_box, "rule-set", "decompile", "--output", str(dec_json), str(out_srs)],
            check=True,
            capture_output=True,
            text=True,
        )
        got = _normalize_singbox_rules(json.loads(dec_json.read_text(encoding="utf-8")))
        if got != expected:
            raise ValueError(f"Round-trip .srs mismatch for {target_srs.name}")
        return atomic_write_bytes(target_srs, out_srs.read_bytes())


def compile_mrs(mihomo: str, domain_lines: list[str], target_mrs: Path, *, check: bool) -> bool:
    expected = set(domain_lines)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_dir = Path(tmpdir)
        src_txt = tmp_dir / "domain.txt"
        out_mrs = tmp_dir / "out.mrs"
        dec_txt = tmp_dir / "decompiled.txt"
        src_txt.write_text("\n".join(domain_lines) + "\n", encoding="utf-8")

        if check:
            if not target_mrs.is_file():
                raise ValueError(f"Missing compiled Mihomo binary: {target_mrs.relative_to(ROOT)}")
            subprocess.run(
                [mihomo, "convert-ruleset", "domain", "mrs", str(target_mrs), str(dec_txt)],
                check=True,
                capture_output=True,
                text=True,
            )
            got = {l.strip().lower() for l in dec_txt.read_text(encoding="utf-8").splitlines() if l.strip()}
            if got != expected:
                raise ValueError(f"{target_mrs.relative_to(ROOT)} is out of sync with source")
            return False

        subprocess.run(
            [mihomo, "convert-ruleset", "domain", "text", str(src_txt), str(out_mrs)],
            check=True,
            capture_output=True,
            text=True,
        )
        # Round-trip semantic verification before replacing target.
        subprocess.run(
            [mihomo, "convert-ruleset", "domain", "mrs", str(out_mrs), str(dec_txt)],
            check=True,
            capture_output=True,
            text=True,
        )
        got = {l.strip().lower() for l in dec_txt.read_text(encoding="utf-8").splitlines() if l.strip()}
        if got != expected:
            raise ValueError(f"Round-trip .mrs mismatch for {target_mrs.name}: expected={len(expected)} got={len(got)}")
        return atomic_write_bytes(target_mrs, out_mrs.read_bytes())


def resolve_tool(explicit: str | None, env_var: str, exe_name: str) -> str | None:
    candidate = explicit or os.environ.get(env_var) or shutil.which(exe_name)
    if candidate and Path(candidate).is_file():
        return str(Path(candidate))
    return shutil.which(candidate) if candidate else None


def build_all(
    *,
    check: bool = False,
    sing_box: str | None = None,
    mihomo: str | None = None,
    require_binaries: bool = False,
) -> list[str]:
    sb_bin = resolve_tool(sing_box, "SING_BOX_BIN", "sing-box")
    mh_bin = resolve_tool(mihomo, "MIHOMO_BIN", "mihomo")
    if require_binaries:
        if not sb_bin:
            raise RuntimeError("sing-box binary not found (pass --sing-box or set SING_BOX_BIN)")
        if not mh_bin:
            raise RuntimeError("mihomo binary not found (pass --mihomo or set MIHOMO_BIN)")

    summary: list[str] = []
    for spec in RULESETS:
        src_path = SOURCES_DIR / f"{spec.name}.txt"
        items = parse_source(src_path, spec)
        rule_count = sum(1 for i in items if i.kind == "rule")
        out_dir = RULES_DIR / spec.name

        text_outputs: dict[Path, str] = {
            out_dir / f"{spec.name}.list": render_list(spec, items),
            out_dir / f"{spec.name}.yaml": render_yaml(spec, items),
            out_dir / f"{spec.name}.qx.list": render_qx(spec, items),
            out_dir / f"{spec.name}.json": render_singbox_json(items),
        }
        if spec.legacy_lsr:
            text_outputs[RULES_DIR / f"{spec.name}.lsr"] = text_outputs[out_dir / f"{spec.name}.list"]

        changed: list[str] = []
        for path, content in text_outputs.items():
            encoded = content.encode("utf-8")
            if check:
                if not path.is_file() or path.read_text(encoding="utf-8") != content:
                    raise ValueError(f"{path.relative_to(ROOT)} is out of sync with {src_path.relative_to(ROOT)}")
            else:
                if atomic_write_bytes(path, encoded):
                    changed.append(path.name)

        if sb_bin:
            srs_path = out_dir / f"{spec.name}.srs"
            if compile_srs(sb_bin, text_outputs[out_dir / f"{spec.name}.json"], srs_path, check=check):
                changed.append(srs_path.name)

        if spec.build_mrs and mh_bin:
            mrs_path = out_dir / f"{spec.name}.mrs"
            if compile_mrs(mh_bin, render_mihomo_domain_text(items), mrs_path, check=check):
                changed.append(mrs_path.name)

        status = "ok" if check else (f"updated: {', '.join(changed)}" if changed else "unchanged")
        summary.append(f"{spec.name}: {rule_count} rules ({status})")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated artifacts match SSOT without modifying files")
    parser.add_argument("--sing-box", help="Path to sing-box executable (or set SING_BOX_BIN)")
    parser.add_argument("--mihomo", help="Path to mihomo executable (or set MIHOMO_BIN)")
    parser.add_argument("--require-binaries", action="store_true", help="Fail if sing-box or mihomo binary is missing")
    args = parser.parse_args()
    try:
        lines = build_all(
            check=args.check,
            sing_box=args.sing_box,
            mihomo=args.mihomo,
            require_binaries=args.require_binaries,
        )
    except (ValueError, RuntimeError, subprocess.CalledProcessError, OSError) as exc:
        print(f"build_rules failed: {exc}", file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
