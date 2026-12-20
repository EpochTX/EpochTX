"""Regression checks for the three published AI ruleset formats."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "rules" / "AI"
FORMATS = ("AI.list", "AI.yaml", "AI.qx.list")
QX_TYPES = {
    "host": "DOMAIN",
    "host-suffix": "DOMAIN-SUFFIX",
    "host-keyword": "DOMAIN-KEYWORD",
    "ip-cidr": "IP-CIDR",
    "ip6-cidr": "IP-CIDR6",
    "ip-cidr6": "IP-CIDR6",
    "ip-asn": "IP-ASN",
}


def rules(filename):
    result = []
    for line in (ROOT / filename).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line == "payload:":
            continue
        if filename.endswith(".yaml"):
            if not line.startswith("- "):
                raise ValueError(f"Invalid YAML entry: {line}")
            line = line[2:]
        fields = [field.strip() for field in line.split(",")]
        if filename.endswith(".qx.list"):
            if fields[2] != "AI服务":
                raise ValueError(f"Unexpected Quantumult X policy: {line}")
            fields[0] = QX_TYPES[fields[0].lower()]
            del fields[2]
        fields[0] = fields[0].upper()
        result.append(tuple(fields))
    return result


class AIRulesTest(unittest.TestCase):
    def test_excludes_shared_vultr_asn(self):
        for filename in FORMATS:
            with self.subTest(filename=filename):
                self.assertFalse(
                    any(rule[0] == "IP-ASN" and rule[1] == "20473"
                        for rule in rules(filename))
                )

    def test_formats_match(self):
        reference = rules(FORMATS[0])
        self.assertTrue(reference)
        for filename in FORMATS[1:]:
            with self.subTest(filename=filename):
                self.assertEqual(reference, rules(filename))


if __name__ == "__main__":
    unittest.main()
