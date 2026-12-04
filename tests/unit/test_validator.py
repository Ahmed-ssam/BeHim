"""Unit tests for the stdlib JSON Schema subset validator."""

import unittest

from tests import helpers  # noqa: F401  (sets sys.path)
from behim_lib import SchemaError, validate


class TypeTests(unittest.TestCase):
    def test_integer_rejects_bool_and_accepts_integral_float(self):
        self.assertTrue(validate(True, {"type": "integer"}))
        self.assertEqual(validate(3.0, {"type": "integer"}), [])
        self.assertTrue(validate(3.5, {"type": "integer"}))

    def test_number_rejects_bool(self):
        self.assertTrue(validate(False, {"type": "number"}))

    def test_type_list_and_null(self):
        self.assertEqual(validate(None, {"type": ["integer", "null"]}), [])
        self.assertTrue(validate("x", {"type": ["integer", "null"]}))


class KeywordTests(unittest.TestCase):
    def test_enum_message_lists_allowed(self):
        errs = validate("x", {"enum": ["a", "b"]})
        self.assertEqual(len(errs), 1)
        self.assertIn('"a", "b"', errs[0])

    def test_required_and_additional(self):
        schema = {"type": "object", "required": ["a"], "properties": {"a": {}, "color_temp": {}}, "additionalProperties": False}
        errs = validate({"colortemp": 1}, schema)
        self.assertTrue(any("missing required property 'a'" in e for e in errs))
        self.assertTrue(any("did you mean 'color_temp'" in e for e in errs))

    def test_string_constraints(self):
        s = {"type": "string", "minLength": 2, "maxLength": 3, "pattern": "^[a-z]+$"}
        self.assertEqual(validate("ab", s), [])
        self.assertEqual(len(validate("a", s)), 1)
        self.assertEqual(len(validate("abcd", s)), 1)
        self.assertEqual(len(validate("A1", s)), 1)

    def test_numeric_bounds(self):
        s = {"type": "number", "minimum": 0, "maximum": 1}
        self.assertEqual(validate(0.5, s), [])
        self.assertTrue(validate(-0.1, s))
        self.assertTrue(validate(1.1, s))

    def test_array_constraints(self):
        s = {"type": "array", "minItems": 1, "maxItems": 2, "uniqueItems": True, "items": {"type": "string"}}
        self.assertEqual(validate(["a"], s), [])
        self.assertTrue(validate([], s))
        self.assertTrue(validate(["a", "b", "c"], s))
        self.assertTrue(any("duplicate" in e for e in validate(["a", "a"], s)))
        self.assertTrue(any("[1]" in e for e in validate(["a", 2], s)))

    def test_ref_and_defs(self):
        s = {"$defs": {"x": {"type": "string"}}, "properties": {"v": {"$ref": "#/$defs/x"}}, "type": "object"}
        self.assertEqual(validate({"v": "ok"}, s), [])
        self.assertTrue(validate({"v": 1}, s))

    def test_one_of(self):
        s = {"oneOf": [{"required": ["a"]}, {"required": ["b"]}], "type": "object"}
        self.assertEqual(validate({"a": 1}, s), [])
        self.assertTrue(validate({"a": 1, "b": 2}, s))
        self.assertTrue(validate({}, s))

    def test_any_of_all_of(self):
        self.assertEqual(validate(1, {"anyOf": [{"type": "string"}, {"type": "integer"}]}), [])
        self.assertTrue(validate(1.5, {"anyOf": [{"type": "string"}, {"type": "integer"}]}))
        self.assertTrue(validate(5, {"allOf": [{"minimum": 0}, {"maximum": 3}]}))

    def test_true_and_false_schemas(self):
        self.assertEqual(validate({"anything": 1}, {}), [])
        self.assertTrue(validate(1, False))

    def test_paths_point_to_problem(self):
        s = {"type": "object", "properties": {"a": {"type": "array", "items": {"type": "object", "properties": {"b": {"type": "string"}}}}}}
        errs = validate({"a": [{"b": "x"}, {"b": 3}]}, s)
        self.assertEqual(len(errs), 1)
        self.assertTrue(errs[0].startswith("$.a[1].b:"))


class SafetyTests(unittest.TestCase):
    def test_unsupported_keyword_raises(self):
        with self.assertRaises(SchemaError):
            validate(1, {"multipleOf": 2})

    def test_external_ref_raises(self):
        with self.assertRaises(SchemaError):
            validate(1, {"$ref": "other.json#/x"})

    def test_unresolvable_ref_raises(self):
        with self.assertRaises(SchemaError):
            validate(1, {"$ref": "#/$defs/missing"})


if __name__ == "__main__":
    unittest.main()
