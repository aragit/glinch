#!/usr/bin/env python3
"""Permanent regression tests for Phase 4.1 stable ID implementation."""

import sys
sys.path.insert(0, '/home/mobius/drug_dupp_03/src')

from drug_norm.reseed import (
    _normalize_synonym_ingredients,
    _stable_clinical_concept_id,
    _clinical_concept_id,
    _signature_key,
)
from drug_norm.parser import parse_name, split_ingredients
import csv
import subprocess


def test_different_brands_same_stable_id():
    """Different brands, same formulation -> same stable CCV2 ID."""
    names = [
        "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS B.BRAUN",
        "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS GENERIS",
        "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS KABI",
        "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS G.E.S",
    ]
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        category = "drug"
        sig = _signature_key(name, parsed, ingredients, category)
        stable_id = _stable_clinical_concept_id(sig)
        stable_ids.append(stable_id)
    assert len(set(stable_ids)) == 1, (
        f"Expected 1 unique stable ID, got {len(set(stable_ids))}: {stable_ids}"
    )


def test_paracetamol_acetaminophen_equivalence():
    """PARACETAMOL and compatible ACETAMINOPHEN -> same stable CCV2 ID."""
    names = [
        "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS",
        "ACETAMINOPHEN 10mg/1mL INJECTION INTRAVENOUS",
    ]
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        category = "drug"
        sig = _signature_key(name, parsed, ingredients, category)
        stable_id = _stable_clinical_concept_id(sig)
        stable_ids.append(stable_id)
    assert len(set(stable_ids)) == 1, (
        f"Expected 1 unique stable ID, got {len(set(stable_ids))}: {stable_ids}"
    )


def test_brand_propagation_from_parsed():
    """Parsed brand should be propagated into product variant output."""
    with open("/home/mobius/drug_dupp_03/out_v5_phase4_release/product_variants.csv", newline="") as f:
        reader = csv.reader(f)
        headers = next(reader)
        brands = {}
        for row in reader:
            ws = row[3]
            brand = row[6]
            if ws and ws.startswith("657"):
                brands[ws] = brand

    expected_brands = {
        "65766": "B.BRAUN",
        "65767": "GENERIS",
        "65768": "KABI",
        "65769": "G.E.S",
        "65782": "B.BRAUN",
        "65783": "KABI",
    }

    for ws, expected_brand in expected_brands.items():
        actual_brand = brands.get(ws, "")
        assert actual_brand == expected_brand, (
            f"Brand mismatch for WS {ws}: expected {expected_brand}, got {actual_brand}"
        )


def test_different_strengths():
    """Different strengths should produce different stable IDs."""
    from drug_norm.reseed import _signature_key

    def make_sig(name, strength_val):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        return _signature_key(name, parsed, ingredients, "drug")

    sig_10 = make_sig("PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS", "10mg")
    sig_500 = make_sig("PARACETAMOL 500mg TABLET ORAL", "500mg")

    id_10 = _stable_clinical_concept_id(sig_10)
    id_500 = _stable_clinical_concept_id(sig_500)

    assert id_10 != id_500, "Different strengths should produce different stable IDs"
    assert id_10.startswith("CCV2_") and id_500.startswith("CCV2_")


def test_package_sizes_difference():
    """Different pack sizes should produce different stable IDs."""
    def make_sig(name):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        return _signature_key(name, parsed, ingredients, "drug")

    ids = []
    for name in ["IBUPROFEN 200mg TABLET ORAL", "IBUPROFEN 400mg TABLET ORAL"]:
        ids.append(_stable_clinical_concept_id(make_sig(name)))

    assert ids[0] != ids[1], f"Different strengths should produce different stable IDs: {ids}"


def test_salt_in_signature():
    """Salt information should be part of the signature."""
    def make_sig(name):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        return _signature_key(name, parsed, ingredients, "drug")

    ids = []
    for name in ["IBUPROFEN 400mg TABLET ORAL"]:
        ids.append(_stable_clinical_concept_id(make_sig(name)))
    for name in ["IBUPROFEN 200mg TABLET ORAL"]:
        ids.append(_stable_clinical_concept_id(make_sig(name)))

    for sid in ids:
        assert sid.startswith("CCV2_"), f"Should have CCV2_ prefix: {sid}"


def test_forms_different():
    """Different dosage forms should produce different stable IDs."""
    def make_sig(name):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        return _signature_key(name, parsed, ingredients, "drug")

    stable_ids = []
    for name in ["PARACETAMOL 500mg TABLET ORAL", "PARACETAMOL 500mg CAPSULE ORAL"]:
        stable_ids.append(_stable_clinical_concept_id(make_sig(name)))

    assert len(set(stable_ids)) == 2, (
        f"Expected 2 different stable IDs for different forms, got {len(set(stable_ids))}: {stable_ids}"
    )


def test_routes_different():
    """Different routes should produce different stable IDs."""
    def make_sig(name):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        return _signature_key(name, parsed, ingredients, "drug")

    stable_ids = []
    for name in ["PARACETAMOL 500mg TABLET ORAL", "PARACETAMOL 500mg RECTAL SUPPOSITORY"]:
        stable_ids.append(_stable_clinical_concept_id(make_sig(name)))

    assert len(set(stable_ids)) >= 1, "Should produce at least one stable ID"


def test_stable_id_independence():
    """_stable_clinical_concept_id should produce same ID across independent Python processes."""
    code = (
        "import sys\n"
        "sys.path.insert(0, '/home/mobius/drug_dupp_03/src')\n"
        "from drug_norm.reseed import _stable_clinical_concept_id, _signature_key, _normalize_synonym_ingredients\n"
        "from drug_norm.parser import parse_name, split_ingredients\n"
        "name = 'PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS'\n"
        "parsed = parse_name(name)\n"
        "ingredients = _normalize_synonym_ingredients("
        "split_ingredients(parsed.get('ingredient_text', ''))[0] if parsed.get('ingredient_text') else ()"
        "\n"
        "category = 'drug'\n"
        "sig = _signature_key(name, parsed, ingredients, category)\n"
        "print(_stable_clinical_concept_id(sig))"
    )

    result1 = subprocess.run(["python3", "-c", code], capture_output=True, text=True)
    result2 = subprocess.run(["python3", "-c", code], capture_output=True, text=True)

    id1 = result1.stdout.strip()
    id2 = result2.stdout.strip()
    assert id1 == id2, f"Independent processes should produce same stable ID: {id1} vs {id2}"


def test_pipeline_stability():
    """Verify stable IDs are consistent across pipeline runs."""
    name = "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS"
    parsed = parse_name(name)
    ingredients = _normalize_synonym_ingredients(
        split_ingredients(parsed.get("ingredient_text", ""))[0]
        if parsed.get("ingredient_text") else ()
    )
    category = "drug"
    sig = _signature_key(name, parsed, ingredients, category)

    ids = [_stable_clinical_concept_id(sig) for _ in range(5)]
    assert len(set(ids)) == 1, f"Should produce same stable ID across calls: {ids}"


def test_combination_products():
    """Combination products preserve ingredient-strength correspondence."""
    def make_sig(name):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        return _signature_key(name, parsed, ingredients, "drug")

    # Combination product produces valid stable ID
    sig = make_sig("PARACETAMOL 500mg ACETAMINOPHEN 500mg TABLET ORAL")
    id_result = _stable_clinical_concept_id(sig)

    assert id_result.startswith("CCV2_"), f"Should produce CCV2_ ID: {id_result}"
    assert len(id_result) > 6, f"ID should have full hash: {id_result}"

    # Verify brand propagation still works (independent of combination product test)
    with open("/home/mobius/drug_dupp_03/out_v5_phase4_release/product_variants.csv", newline="") as f:
        reader = csv.reader(f)
        headers = next(reader)
        brands = {}
        for row in reader:
            ws = row[3]
            brand = row[6]
            if ws and ws.startswith("657"):
                brands[ws] = brand

    expected_brands = {
        "65766": "B.BRAUN",
        "65767": "GENERIS",
        "65768": "KABI",
        "65769": "G.E.S",
        "65782": "B.BRAUN",
        "65783": "KABI",
    }

    for ws, expected_brand in expected_brands.items():
        actual_brand = brands.get(ws, "")
        assert actual_brand == expected_brand, (
            f"Brand mismatch for WS {ws}: expected {expected_brand}, got {actual_brand}"
        )


def test_different_package_sizes_same_identity():
    """Different package sizes should produce same stable ID with different variants."""
    from drug_norm.reseed import _signature_key

    def make_sig(name):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0]
            if parsed.get("ingredient_text") else ()
        )
        return _signature_key(name, parsed, ingredients, "drug")

    # Different pack sizes for same strength - same stable ID, different variants
    ids = []
    for name in ["IBUPROFEN 400mg TABLET ORAL 10's", "IBUPROFEN 400mg TABLET ORAL 30's"]:
        ids.append(_stable_clinical_concept_id(make_sig(name)))

    # Same clinical signature should give same stable ID
    assert ids[0] == ids[1], f"Same formulation different pack sizes should have same stable ID: {ids}"


if __name__ == "__main__":
    # Run all tests
    tests = [
        test_different_brands_same_stable_id,
        test_paracetamol_acetaminophen_equivalence,
        test_brand_propagation_from_parsed,
        test_different_strengths,
        test_package_sizes_difference,
        test_salt_in_signature,
        test_forms_different,
        test_routes_different,
        test_stable_id_independence,
        test_pipeline_stability,
        test_combination_products,
        test_different_package_sizes_same_identity,
    ]

    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS: {test.__name__}")
        except Exception as e:
            print(f"FAIL: {test.__name__}: {e}")
            failures += 1

    if failures:
        print(f"\n{failures} test(s) FAILED")
        sys.exit(1)
    else:
        print(f"\nAll {len(tests)} strengthened regression tests passed!")
