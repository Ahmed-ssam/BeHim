"""Controlled Style Blending."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import DNA_FIX, load
from behim_lib import load_schema, validate_dna
import blend_styles


def _blend(w_geo=60, w_org=40, constraints=None):
    geo, org = load(DNA_FIX / "valid-geometric.json"), load(DNA_FIX / "valid-organic.json")
    req = {"id": "fixture-blend", "name": "Fixture Blend", "constraints": constraints or {}}
    return blend_styles.blend([("fixture-geometric", w_geo, geo), ("fixture-organic", w_org, org)], req, load_schema("vocabulary.json"))


def _decision(out, trait):
    return next(d for d in out["blend"]["decisions"] if d["trait"] == trait)


class BlendTests(unittest.TestCase):
    def test_output_is_valid_dna(self):
        errors, _ = validate_dna(_blend())
        self.assertEqual(errors, [])

    def test_weights_normalised(self):
        out = _blend(3, 1)
        self.assertEqual([s["weight"] for s in out["blend"]["sources"]], [0.75, 0.25])

    def test_ordinal_weighted_mean(self):
        # saturation high(3)*0.6 + low(1)*0.4 = 2.2 -> moderate
        out = _blend()
        self.assertEqual(out["visual_language"]["color"]["saturation"]["value"], "moderate")
        self.assertEqual(_decision(out, "color.saturation")["action"], "weighted_mean")

    def test_conflict_resolved_by_weight(self):
        out = _blend()
        self.assertEqual(out["visual_language"]["composition"]["balance"]["value"], "asymmetrical")
        d = _decision(out, "composition.balance")
        self.assertEqual(d["action"], "conflict_resolved")
        self.assertEqual(d["rejected"], ["symmetrical"])
        out2 = _blend(30, 70)
        self.assertEqual(out2["visual_language"]["geometry"]["dominant_form"]["value"], "organic")

    def test_compatible_nominal_is_weighted_vote(self):
        out = _blend()  # neutral vs warm: different but not a listed conflict
        self.assertEqual(_decision(out, "color.temperature")["action"], "weighted_vote")

    def test_set_union_threshold(self):
        out = _blend(80, 20)  # organic's primitives carry only 20% < 25%
        prims = out["visual_language"]["geometry"]["primitives"]["value"]
        self.assertEqual(prims, ["circle", "square", "line"])

    def test_range_mean(self):
        out = _blend(50, 50)
        self.assertEqual(out["visual_language"]["motion"]["duration_ms"]["value"], {"min": 210, "max": 470})

    def test_single_source_trait_keeps_evidence_with_remapped_ref(self):
        out = _blend()
        self.assertEqual(_decision(out, "texture.surface")["action"], "single_source")
        ev = out["visual_language"]["color"]["temperature"]["evidence"]
        self.assertEqual(ev["kind"], "inference")
        # principle evidence from geometric source must point to its namespaced ref
        p = next(p for p in out["principles"] if p["statement"].startswith("Form follows"))
        self.assertEqual(p["evidence"]["source"], "ref-fixture-geometric-01")
        self.assertIn("ref-fixture-organic-01", out["source"]["reference_ids"])

    def test_principle_tiers(self):
        out = _blend(60, 40)
        tiers = {p["from"]: p["tier"] for p in out["principles"]}
        self.assertEqual(tiers, {"fixture-geometric": "dominant", "fixture-organic": "secondary"})
        out = _blend(85, 15)
        self.assertIn("supporting", {p["tier"] for p in out["principles"]})

    def test_constraint_override(self):
        out = _blend(constraints={"color.temperature": "cool"})
        self.assertEqual(out["visual_language"]["color"]["temperature"]["value"], "cool")
        self.assertEqual(out["blend"]["decisions"][-1]["action"], "constraint_override")

    def test_invalid_constraint_fails_validation(self):
        out = _blend(constraints={"color.temperature": "lukewarm"})
        errors, _ = validate_dna(out)
        self.assertTrue(errors)

    def test_most_restrictive_originality_and_lowest_confidence(self):
        out = _blend()
        self.assertEqual(out["originality"]["mode"], "homage_with_distance")
        self.assertEqual(out["confidence"]["overall"], "low")

    def test_palette_roles(self):
        out = _blend()
        roles = [s["role"] for s in out["visual_language"]["color"]["palette"]["swatches"]]
        self.assertEqual(roles.count("background"), 1)
        self.assertNotIn("share", json.dumps(out["visual_language"]["color"]["palette"]))

    def test_deterministic(self):
        self.assertEqual(json.dumps(_blend()), json.dumps(_blend()))


class BlendRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="behim-blend-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _req(self, data):
        p = self.tmp / "req.json"
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def test_run_with_paths(self):
        req = self._req({"id": "x-blend", "name": "X Blend", "sources": [
            {"path": str(DNA_FIX / "valid-geometric.json"), "weight": 2},
            {"path": str(DNA_FIX / "valid-organic.json"), "weight": 1}]})
        out, errors = blend_styles.run(req, None)
        self.assertEqual(errors, [])
        self.assertEqual(out["id"], "x-blend")

    def test_request_needs_two_sources(self):
        req = self._req({"id": "x", "name": "X Blend", "sources": [{"path": "a.json", "weight": 1}]})
        out, errors = blend_styles.run(req, None)
        self.assertIsNone(out)
        self.assertTrue(any("at least 2" in e for e in errors))

    def test_same_source_twice_rejected(self):
        p = str(DNA_FIX / "valid-geometric.json")
        req = self._req({"id": "x", "name": "X Blend", "sources": [{"path": p, "weight": 1}, {"path": p, "weight": 1}]})
        out, errors = blend_styles.run(req, None)
        self.assertTrue(any("twice" in e for e in errors))

    def test_invalid_source_dna_rejected(self):
        req = self._req({"id": "x", "name": "X Blend", "sources": [
            {"path": str(DNA_FIX / "invalid-bad-enum.json"), "weight": 1},
            {"path": str(DNA_FIX / "valid-organic.json"), "weight": 1}]})
        with self.assertRaises(blend_styles.InputError):
            blend_styles.run(req, None)


if __name__ == "__main__":
    unittest.main()


def _mini(sid, traits, conf="medium"):
    """A minimal valid DNA with the given {"cat.name": value} traits."""
    vl = {}
    for path, value in traits.items():
        cat, name = path.split(".")
        vl.setdefault(cat, {})[name] = {"value": value, "evidence": {"kind": "inference", "method": "expert_inference", "confidence": conf}}
    return {"schema_version": "1.0.0", "id": sid, "name": sid, "version": "1.0.0", "summary": "test",
            "source": {"type": "custom"}, "visual_language": vl,
            "principles": [{"statement": f"{sid} principle one", "category": "concept"}],
            "originality": {"mode": "transformative"}, "confidence": {"overall": conf}}


def _blend_minis(a, b, wa, wb, constraints=None):
    req = {"id": "mini-blend", "name": "Mini", "constraints": constraints or {}}
    return blend_styles.blend([("a", wa, a), ("b", wb, b)], req, load_schema("vocabulary.json"))


class CoherenceReviewTests(unittest.TestCase):
    def test_muddy_middle_flagged_when_sources_far_apart(self):
        out = _blend_minis(_mini("a", {"composition.density": "very_low"}), _mini("b", {"composition.density": "high"}), 50, 50)
        d = _decision(out, "composition.density")
        self.assertEqual(d["result"], "moderate")
        self.assertIn("muddy middle", d["review"])
        self.assertEqual(validate_dna(out)[0], [])

    def test_close_ordinal_values_not_flagged(self):
        out = _blend_minis(_mini("a", {"composition.density": "low"}), _mini("b", {"composition.density": "high"}), 50, 50)
        self.assertNotIn("review", _decision(out, "composition.density"))

    def test_minority_extreme_flagged(self):
        # Regression for the Phase 3 website blend: biomorphism (30%) supplied very_high curvature alone.
        out = _blend_minis(_mini("a", {"color.contrast": "high"}), _mini("b", {"geometry.curvature": "very_high"}), 70, 30)
        self.assertIn("minority extreme", _decision(out, "geometry.curvature")["review"])

    def test_majority_extreme_not_flagged(self):
        out = _blend_minis(_mini("a", {"geometry.curvature": "very_high"}), _mini("b", {"color.contrast": "high"}), 70, 30)
        self.assertNotIn("review", _decision(out, "geometry.curvature"))

    def test_minority_only_flagged(self):
        out = _blend_minis(_mini("a", {"color.contrast": "high"}), _mini("b", {"texture.surface": "grainy"}), 80, 20)
        self.assertIn("minority only", _decision(out, "texture.surface")["review"])

    def test_near_tie_conflict_flagged(self):
        out = _blend_minis(_mini("a", {"composition.balance": "symmetrical"}), _mini("b", {"composition.balance": "asymmetrical"}), 52, 48)
        d = _decision(out, "composition.balance")
        self.assertEqual(d["action"], "conflict_resolved")
        self.assertIn("near tie", d["review"])

    def test_clear_conflict_not_flagged(self):
        out = _blend_minis(_mini("a", {"composition.balance": "symmetrical"}), _mini("b", {"composition.balance": "asymmetrical"}), 70, 30)
        self.assertNotIn("review", _decision(out, "composition.balance"))

    def test_constraint_clears_review(self):
        out = _blend_minis(_mini("a", {"composition.density": "very_low"}), _mini("b", {"composition.density": "high"}), 50, 50,
                           constraints={"composition.density": "low"})
        self.assertFalse(any(d.get("review") for d in out["blend"]["decisions"] if d["trait"] == "composition.density"))


class UnresolvedReviewValidationTests(unittest.TestCase):
    def test_unresolved_review_warns_and_strict_errors(self):
        out = _blend_minis(_mini("a", {"composition.density": "very_low"}), _mini("b", {"composition.density": "high"}), 50, 50)
        errors, warnings = validate_dna(out)
        self.assertEqual(errors, [])
        self.assertTrue(any("unresolved review note" in w for w in warnings))
        s_errors, _ = validate_dna(out, strict=True)
        self.assertTrue(any("unresolved review note" in e for e in s_errors))
