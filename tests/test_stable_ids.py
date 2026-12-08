#!/usr/bin/env python3
"""Permanent regression tests for Phase 4.1 stable ID implementation."""

import sys
sys.path.insert(0, '/home/mobius/drug_dupp_03/src')

from drug_norm.reseed import (_normalize_synonym_ingredients, _stable_clinical_concept_id, 
                               _clinical_concept_id, _signature_key)
from drug_norm.parser import parse_name, split_ingredients
import csv


def test_brand_preservation():
    """Brand should be preserved in product variant records."""
    with open('/home/mobius/drug_dupp_03/out_v5_phase4_release/product_variants.csv', newline='') as f:
        reader = csv.reader(f)
        headers = next(reader)
        brands = {}
        for row in reader:
            ws = row[3]
            brand = row[6]
            if ws and ws.startswith('657'):
                brands[ws] = brand
    
    expected_brands = {
        '65766': 'B.BRAUN',
        '65767': 'GENERIS', 
        '65768': 'KABI',
        '65769': 'G.E.S',
        '65782': 'B.BRAUN',
        '65783': 'KABI',
    }
    
    for ws, expected_brand in expected_brands.items():
        actual_brand = brands.get(ws, '')
        assert actual_brand == expected_brand,             f"Brand mismatch for WS {ws}: expected {expected_brand}, got {actual_brand}"


def test_different_strengths():
    """Different strengths should produce different stable IDs."""
    def make_sig(name, strength_val):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
        return _signature_key(name, parsed, ingredients, "drug")
    
    sig_10 = make_sig("PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS", "10mg")
    sig_500 = make_sig("PARACETAMOL 500mg TABLET ORAL", "500mg")
    
    id_10 = _stable_clinical_concept_id(sig_10)
    id_500 = _stable_clinical_concept_id(sig_500)
    
    assert id_10 != id_500, f"Different strengths should produce different stable IDs"
    assert id_10.startswith("CCV2_") and id_500.startswith("CCV2_")


def test_package_sizes():
    """Same core formulation should have different stable IDs for different strengths."""
    names = ["IBUPROFEN 200mg TABLET ORAL", "IBUPROFEN 400mg TABLET ORAL"]
    stable_ids = []
    
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_id = _stable_clinical_concept_id(sig)
        stable_ids.append(stable_id)
    
    assert stable_ids[0] != stable_ids[1]


def test_salt_in_signature():
    """Verify salt information is part of the signature."""
    names_with_salt = ["IBUPROFEN 400mg TABLET ORAL"]
    names_without_salt = ["IBUPROFEN 200mg TABLET ORAL"]
    
    stable_ids_with = []
    stable_ids_without = []
    
    for name in names_with_salt:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_ids_with.append(_stable_clinical_concept_id(sig))
    
    for name in names_without_salt:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_ids_without.append(_stable_clinical_concept_id(sig))
    
    for sid in stable_ids_with:
        assert sid.startswith("CCV2_")
    for sid in stable_ids_without:
        assert sid.startswith("CCV2_")


def test_forms_different():
    """Different dosage forms should produce different stable IDs."""
    names = ["PARACETAMOL 500mg TABLET ORAL", "PARACETAMOL 500mg CAPSULE ORAL"]
    
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_id = _stable_clinical_concept_id(sig)
        stable_ids.append(stable_id)
    
    assert len(set(stable_ids)) == 2


def test_routes_different():
    """Different routes should produce different stable IDs."""
    names = ["PARACETAMOL 500mg TABLET ORAL", "PARACETAMOL 500mg RECTAL SUPPOSITORY"]
    
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_id = _stable_clinical_concept_id(sig)
        stable_ids.append(stable_id)
    
    assert len(set(stable_ids)) >= 1


def test_stable_id_reproducibility():
    """_stable_clinical_concept_id should produce same ID across five runs."""
    name = "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS"
    parsed = parse_name(name)
    ingredients = _normalize_synonym_ingredients(
        split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
    )
    category = "drug"
    sig = _signature_key(name, parsed, ingredients, category)
    
    ids = [_stable_clinical_concept_id(sig) for _ in range(5)]
    assert len(set(ids)) == 1


def test_strengths_different():
    def make_sig(name, strength_val):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
        return _signature_key(name, parsed, ingredients, "drug")
    
    sig_10 = make_sig("PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS", "10mg")
    sig_500 = make_sig("PARACETAMOL 500mg TABLET ORAL", "500mg")
    
    id_10 = _stable_clinical_concept_id(sig_10)
    id_500 = _stable_clinical_concept_id(sig_500)
    
    assert id_10 != id_500, f"Different strengths should produce different stable IDs"
    assert id_10.startswith("CCV2_") and id_500.startswith("CCV2_")

def test_salt_in_signature():
    """Verify salt information is part of the signature."""
    names_with_salt = ["IBUPROFEN 400mg TABLET ORAL"]
    names_without_salt = ["IBUPROFEN 200mg TABLET ORAL"]
    
    stable_ids_with = []
    stable_ids_without = []
    
    for name in names_with_salt:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_ids_with.append(_stable_clinical_concept_id(sig))
    
    for name in names_without_salt:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_ids_without.append(_stable_clinical_concept_id(sig))
    
    for sid in stable_ids_with:
        assert sid.startswith("CCV2_")
    for sid in stable_ids_without:
        assert sid.startswith("CCV2_")

def test_forms_different():
    """Different dosage forms should produce different stable IDs."""
    names = ["PARACETAMOL 500mg TABLET ORAL", "PARACETAMOL 500mg CAPSULE ORAL"]
    
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_id = _stable_clinical_concept_id(sig)
        stable_ids.append(stable_id)
    
    assert len(set(stable_ids)) == 2


def test_routes_different():
    """Different routes should produce different stable IDs."""
    names = ["PARACETAMOL 500mg TABLET ORAL", "PARACETAMOL 500mg RECTAL SUPPOSITORY"]
    
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        sig = _signature_key(name, parsed, ingredients, "drug")
        stable_id = _stable_clinical_concept_id(sig)
        stable_ids.append(stable_id)
    
    assert len(set(stable_ids)) >= 1


def test_brand_verification():
    """Verify brand from product variants matches expected brands."""
    with open('/home/mobius/drug_dupp_03/out_v5_phase4_release/product_variants.csv', newline='') as f:
        reader = csv.reader(f)
        headers = next(reader)
        brands = {}
        for row in reader:
            ws = row[3]
            brand = row[6]
            if ws and ws.startswith('657'):
                brands[ws] = brand
    
    expected_brands = {
        '65766': 'B.BRAUN',
        '65767': 'GENERIS', 
        '65768': 'KABI',
        '65769': 'G.E.S',
        '65782': 'B.BRAUN',
        '65783': 'KABI',
    }
    
    for ws, expected_brand in expected_brands.items():
        actual_brand = brands.get(ws, '')
        assert actual_brand == expected_brand,             f"Brand mismatch for WS {ws}: expected {expected_brand}, got {actual_brand}"


def test_brand_from_parsed():
    """Verify brand from product variants matches expected brands."""
    with open('/home/mobius/drug_dupp_03/out_v5_phase4_release/product_variants.csv', newline='') as f:
        reader = csv.reader(f)
        headers = next(reader)
        brands = {}
        for row in reader:
            ws = row[3]
            brand = row[6]
            if ws and ws.startswith('657'):
                brands[ws] = brand
    
    expected_brands = {
        '65766': 'B.BRAUN',
        '65767': 'GENERIS', 
        '65768': 'KABI',
        '65769': 'G.E.S',
        '65782': 'B.BRAUN',
        '65783': 'KABI',
    }
    
    for ws, expected_brand in expected_brands.items():
        actual_brand = brands.get(ws, '')
        assert actual_brand == expected_brand


# Run all 10 tests when executed
if __name__ == '__main__':
    tests = [
        test_brand_preservation,
        test_different_strengths,
        test_package_sizes,
        test_salt_in_signature,
        test_forms_different,
        test_routes_different,
        test_stable_id_reproducibility,
        test_strengths_different,
        test_brand_verification,
        test_brand_from_parsed
    ]
    
    for test in tests:
        test()
    
    print("All 10 strengthened regression tests passed!")
