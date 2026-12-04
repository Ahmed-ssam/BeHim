"""Schema tests: valid/invalid DNA fixtures, schema/vocabulary consistency, and an
optional cross-check against the reference `jsonschema` package (dev-only)."""

import unittest

from tests.helpers import DNA_FIX, SKILL, load
from behim_lib import load_schema, validate, validate_dna

# fixture file -> substring expected in at least one error
INVALID = {
    "invalid-missing-principles.json": "missing required property 'principles'",
    "invalid-bad-enum.json": "$.visual_language.color.saturation.value",
    "invalid-numeric-confidence.json": "$.confidence.overall",
    "invalid-unknown-field.json": "unexpected property 'vibe'",
    "invalid-bad-hex.json": "does not match pattern",
    "invalid-dangling-ref.json": "'ref-99' is not defined",
    "invalid-duration-order.json": "min is greater than max",
    "invalid-unmeasured-share.json": "'share' values must come from a measurement",
    "invalid-schema-major.json": "major version 2 is not supported",
    "invalid-bad-id.json": "$.id",
}


class FixtureTests(unittest.TestCase):
    def test_valid_fixtures(self):
        for f in sorted(DNA_FIX.glob("valid-*.json")):
            with self.subTest(f=f.name):
                errors, _ = validate_dna(load(f), strict=True)
                self.assertEqual(errors, [])

    def test_every_invalid_fixture_is_covered(self):
        self.assertEqual(sorted(p.name for p in DNA_FIX.glob("invalid-*.json")), sorted(INVALID))

    def test_invalid_fixtures(self):
        for name, expected in INVALID.items():
            with self.subTest(f=name):
                errors, _ = validate_dna(load(DNA_FIX / name))
                self.assertTrue(errors, "expected errors")
                self.assertTrue(any(expected in e for e in errors), errors)

    def test_strict_gate(self):
        dna = load(DNA_FIX / "valid-geometric.json")
        dna["principles"] = dna["principles"][:1]
        errors, _ = validate_dna(dna, strict=True)
        self.assertTrue(any(">= 3 principles" in e for e in errors))
        self.assertEqual(validate_dna(dna, strict=False)[0], [])

    def test_template_is_valid(self):
        errors, _ = validate_dna(load(SKILL / "templates" / "custom-profile.json"))
        self.assertEqual(errors, [])


class ConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.schema = load_schema("style-dna.schema.json")
        self.vocab = load_schema("vocabulary.json")
        self.defs = self.schema["$defs"]

    def _trait_schema(self, path):
        cat, name = path.split(".")
        node = self.defs[cat]["properties"].get(name)
        self.assertIsNotNone(node, f"{path} missing from schema")
        if "$ref" in node:
            node = self.defs[node["$ref"].split("/")[-1]]
        return node

    def _value_enum(self, path):
        node = self._trait_schema(path)["properties"]["value"]
        if "$ref" in node:
            node = self.defs[node["$ref"].split("/")[-1]]
        if node.get("type") == "array":
            node = node["items"]
        return node.get("enum")

    def test_ordinal_traits_use_scale(self):
        for p in self.vocab["ordinal"]:
            with self.subTest(p=p):
                self.assertEqual(self._value_enum(p), self.vocab["ordinal_scale"])

    def test_set_traits_are_arrays(self):
        for p in self.vocab["set"]:
            with self.subTest(p=p):
                self.assertEqual(self._trait_schema(p)["properties"]["value"]["type"], "array")

    def test_conflict_values_exist(self):
        for p, pairs in self.vocab["conflicts"].items():
            enum = self._value_enum(p)
            for a, b in pairs:
                with self.subTest(p=p, pair=(a, b)):
                    self.assertIn(a, enum)
                    self.assertIn(b, enum)

    def test_level5_matches_scale(self):
        self.assertEqual(self.defs["level5"]["enum"], self.vocab["ordinal_scale"])


class ReferenceValidatorCrossCheck(unittest.TestCase):
    """Runs only when the dev-only `jsonschema` package is installed (CI installs it)."""

    def test_agrees_with_jsonschema(self):
        try:
            import jsonschema  # type: ignore
        except ImportError:
            self.skipTest("jsonschema not installed (dev-only cross-check)")
        schema = load_schema("style-dna.schema.json")
        ref = jsonschema.Draft202012Validator(schema)
        for f in sorted(DNA_FIX.glob("*.json")):
            dna = load(f)
            if f.name in ("invalid-dangling-ref.json", "invalid-duration-order.json",
                          "invalid-unmeasured-share.json", "invalid-schema-major.json"):
                continue  # semantic-only failures; the schema itself accepts them
            with self.subTest(f=f.name):
                ours = not validate(dna, schema)
                theirs = ref.is_valid(dna)
                self.assertEqual(ours, theirs)


if __name__ == "__main__":
    unittest.main()
