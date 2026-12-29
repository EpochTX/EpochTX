"""Comprehensive regression checks for SSOT rule sources and all compiled outputs."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "tools"))

import build_rules  # noqa: E402

RULES_ROOT = REPO_ROOT / "rules"
QX_TYPES = {
    "host": "DOMAIN",
    "host-suffix": "DOMAIN-SUFFIX",
    "host-keyword": "DOMAIN-KEYWORD",
    "ip-cidr": "IP-CIDR",
    "ip6-cidr": "IP-CIDR6",
    "ip-cidr6": "IP-CIDR6",
    "ip-asn": "IP-ASN",
}


def parse_published(path: Path, *, qx_policy: str | None = None) -> list[tuple[str, ...]]:
    result: list[tuple[str, ...]] = []
    name = path.name
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line == "payload:":
            continue
        if name.endswith(".yaml"):
            if not line.startswith("- "):
                raise ValueError(f"Invalid YAML entry in {name}: {line}")
            line = line[2:]
        fields = [field.strip() for field in line.split(",")]
        if name.endswith(".qx.list"):
            if fields[2] != qx_policy:
                raise ValueError(f"Unexpected Quantumult X policy in {name}: {line}")
            fields[0] = QX_TYPES[fields[0].lower()]
            del fields[2]
        fields[0] = fields[0].upper()
        result.append(tuple(fields))
    return result


class SSOTRulesTest(unittest.TestCase):
    def test_text_outputs_in_sync_with_sources(self) -> None:
        # Always checks all text/JSON artifacts; verifies .srs/.mrs round-trip too when binaries are on PATH/env.
        summary = build_rules.build_all(check=True)
        self.assertEqual(len(summary), len(build_rules.RULESETS))

    def test_all_rulesets_formats_match_and_binaries_exist(self) -> None:
        for spec in build_rules.RULESETS:
            with self.subTest(ruleset=spec.name):
                base = RULES_ROOT / spec.name
                ref = parse_published(base / f"{spec.name}.list")
                self.assertTrue(ref)
                self.assertEqual(ref, parse_published(base / f"{spec.name}.yaml"))
                self.assertEqual(ref, parse_published(base / f"{spec.name}.qx.list", qx_policy=spec.qx_policy))
                if spec.legacy_lsr:
                    self.assertEqual(ref, parse_published(RULES_ROOT / f"{spec.name}.lsr"))

                # Validate sing-box source JSON and binary .srs header magic bytes.
                sb = json.loads((base / f"{spec.name}.json").read_text(encoding="utf-8"))
                self.assertEqual(sb.get("version"), 2)
                self.assertEqual(len(sb.get("rules", [])), 1)
                rule_obj = sb["rules"][0]
                sb_total = sum(len(v) for v in rule_obj.values())
                self.assertEqual(sb_total, len(ref))
                srs_bytes = (base / f"{spec.name}.srs").read_bytes()
                self.assertTrue(srs_bytes.startswith(b"SRS"), f"{spec.name}.srs missing SRS magic header")

                # Pure-domain sets must ship Mihomo .mrs (zstd magic); mixed sets must NOT ship .mrs.
                mrs_path = base / f"{spec.name}.mrs"
                if spec.build_mrs:
                    mrs_bytes = mrs_path.read_bytes()
                    self.assertTrue(mrs_bytes.startswith(b"\x28\xb5\x2f\xfd"), f"{spec.name}.mrs missing zstd magic")
                else:
                    self.assertFalse(mrs_path.exists(), f"{spec.name} is not pure-domain and must not ship .mrs")

    def test_ai_invariants(self) -> None:
        ai_rules = parse_published(RULES_ROOT / "AI" / "AI.list")
        # AI is now strictly pure-domain so Mihomo compiles it losslessly to .mrs.
        for r in ai_rules:
            self.assertIn(r[0], ("DOMAIN", "DOMAIN-SUFFIX"), f"AI must stay pure-domain, got {r}")
        disallowed_values = {
            "20473",
            "challenges.cloudflare.com",
            "stripe.com",
            "auth0.com",
            "identrust.com",
            "static.cloudflareinsights.com",
            "sentry.io",
            "intercom.io",
            "intercomcdn.com",
            "algolia.net",
            "launchdarkly.com",
            "segment.io",
            "browser-intake-datadoghq.com",
            "observeit.net",
            "featuregates.org",
            "api.statsig.com",
            "events.statsigapi.net",
            "client-api.arkoselabs.com",
            "24.199.123.28/32",
            "64.23.132.171/32",
            "openai",
        }
        for r in ai_rules:
            self.assertNotIn(r[1], disallowed_values, f"Disallowed/generic/stale rule in AI: {r}")
        for required in (
            ("DOMAIN-SUFFIX", "openai.com"),
            ("DOMAIN-SUFFIX", "chatgpt.com"),
            ("DOMAIN-SUFFIX", "sora.com"),
            ("DOMAIN-SUFFIX", "oaistatsig.com"),
            ("DOMAIN", "openai-api.arkoselabs.com"),
            ("DOMAIN-SUFFIX", "chatgpt.livekit.cloud"),
            ("DOMAIN-SUFFIX", "host.livekit.cloud"),
            ("DOMAIN-SUFFIX", "turn.livekit.cloud"),
            ("DOMAIN-SUFFIX", "ai.studio"),
            ("DOMAIN-SUFFIX", "deepmind.google"),
            ("DOMAIN", "labs.google.com"),
            ("DOMAIN-SUFFIX", "flow.google"),
            ("DOMAIN-SUFFIX", "mistral.com"),
            ("DOMAIN-SUFFIX", "windsurf.ai"),
            ("DOMAIN-SUFFIX", "kiro.dev"),
            ("DOMAIN-SUFFIX", "opencode.ai"),
            ("DOMAIN-SUFFIX", "ampcode.com"),
        ):
            self.assertIn(required, ai_rules)
        for workos in (
            "cdn.workos.com",
            "forwarder.workos.com",
            "frontend-apps-multi-region.workos.com",
            "images.workoscdn.com",
            "setup.workos.com",
            "workos.imgix.net",
        ):
            self.assertIn(("DOMAIN", workos), ai_rules)

    def test_agent_excludes_global_cloudflare_challenge(self) -> None:
        agent_rules = parse_published(RULES_ROOT / "Agent" / "Agent.list")
        self.assertEqual(agent_rules, [
            ("DOMAIN-SUFFIX", "muse.ai"),
            ("DOMAIN-SUFFIX", "hark.com"),
            ("DOMAIN-SUFFIX", "metaaivm.com"),
            ("DOMAIN", "hatch-api.meta.ai"),
            ("DOMAIN", "agent.meta.ai"),
            ("DOMAIN", "auth.meta.com"),
            ("DOMAIN", "meta.graph.meta.com"),
            ("DOMAIN", "edge-metaclaw.c10r.facebook.com"),
            ("DOMAIN", "edge-metaclaw-http.c10r.facebook.com"),
            ("DOMAIN-SUFFIX", "metaaiusercontent.com"),
        ])

    def test_adsdk_exact_original_suffixes(self) -> None:
        rules = parse_published(RULES_ROOT / "AdSDK" / "AdSDK.list")
        self.assertEqual(rules, [
            ("DOMAIN-SUFFIX", "applovin.com"),
            ("DOMAIN-SUFFIX", "applvn.com"),
            ("DOMAIN-SUFFIX", "smadex.com"),
            ("DOMAIN-SUFFIX", "impression.link"),
            ("DOMAIN-SUFFIX", "axon.ai"),
            ("DOMAIN-SUFFIX", "appsflyer.com"),
            ("DOMAIN-SUFFIX", "adjust.com"),
            ("DOMAIN-SUFFIX", "sng.link"),
        ])

    def test_steamcn_invariants(self) -> None:
        rules = parse_published(RULES_ROOT / "SteamCN" / "SteamCN.list")
        values = {r[1] for r in rules}
        for required in (
            ("DOMAIN-SUFFIX", "steamcontent.com"),
            ("DOMAIN-SUFFIX", "steamserver.net"),
            ("DOMAIN-SUFFIX", "steamchina.com"),
            ("DOMAIN", "dl.steam.clngaa.com"),
            ("DOMAIN", "st.dl.eccdnx.com"),
        ):
            self.assertIn(required, rules)
        # Keep SNI-throttled community assets and CM control channel proxied under Steam.
        self.assertNotIn("steamusercontent.com", values)
        self.assertNotIn("cm.steampowered.com", values)

    def test_onedrive_invariants(self) -> None:
        rules = parse_published(RULES_ROOT / "OneDrive" / "OneDrive.list")
        values = {r[1] for r in rules}
        for required in (
            ("DOMAIN-SUFFIX", "1drv.ms"),
            ("DOMAIN-SUFFIX", "1drv.com"),
            ("DOMAIN-SUFFIX", "onedrive.live.com"),
            ("DOMAIN-SUFFIX", "onedrive.com"),
            ("DOMAIN-SUFFIX", "livefilestore.com"),
            ("DOMAIN-SUFFIX", "sharepoint.com"),
        ):
            self.assertIn(required, rules)
        # Mainland China 21Vianet SharePoint must remain DIRECT under Microsoft.
        self.assertNotIn("sharepoint.cn", values)

    def test_compiler_guards_disallowed_and_lossy_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.txt"
            p.write_text("IP-ASN,20473,no-resolve\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_rules.parse_source(p, build_rules.RulesetSpec("Test", "DIRECT", build_mrs=False))

            p.write_text("IP-CIDR,1.2.3.4/32\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_rules.parse_source(p, build_rules.RulesetSpec("Test", "DIRECT", build_mrs=False))

            p.write_text("DOMAIN-KEYWORD,openai\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_rules.parse_source(p, build_rules.RulesetSpec("Test", "DIRECT", build_mrs=True))


if __name__ == "__main__":
    unittest.main()
