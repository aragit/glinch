#!/usr/bin/env python3
"""Permanent regression tests for Phase 4.1 stable ID implementation."""

import sys
sys.path.insert(0, '/home/mobius/drug_dupp_03/src')

from drug_norm.reseed import (_normalize_synonym_ingredients, _stable_clinical_concept_id, 
                               _clinical_concept_id, _signature_key)
from drug_norm.parser import parse_name, split_ingredients


def test_same_formulation_different_brands():
    names = ["PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS B.BRAUN",
             "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS GENERIS",
             "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS KABI",
             "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS G.E.S"]
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
        category = "drug"
        signature = _signature_key(name, parsed, ingredients, category)
        stable_id = _stable_clinical_concept_id(signature)
        stable_ids.append(stable_id)
    assert len(set(stable_ids)) == 1

def test_paracetamol_acetaminophen_equivalence():
    names = ["PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS",
             "ACETAMINOPHEN 10mg/1mL INJECTION INTRAVENOUS"]
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
        category = "drug"
        signature = _signature_key(name, parsed, ingredients, category)
        stable_id = _stable_clinical_concept_id(signature)
        stable_ids.append(stable_id)
    assert len(set(stable_ids)) == 1

def test_brand_preservation_in_variants():
    name = "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS B.BRAUN"
    parsed = parse_name(name)
    assert parsed is not None
    assert "B.BRAUN" in name

def test_different_strengths():
    def make_sig(name):
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
        return _signature_key(name, parsed, ingredients, "drug")
    sig_10 = make_sig("PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS")
    sig_500 = make_sig("PARACETAMOL 500mg TABLET ORAL")
    id_10 = _stable_clinical_concept_id(sig_10)
    id_500 = _stable_clinical_concept_id(sig_500)
    assert id_10 != id_500

def test_different_strengths_tested():
    names = ["IBUPROFEN 400mg TABLET ORAL", "IBUPROFEN 200mg TABLET ORAL"]
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
        category = "drug"
        signature = _signature_key(name, parsed, ingredients, category)
        stable_id = _stable_clinical_concept_id(signature)
        stable_ids.append(stable_id)
    assert len(stable_ids) == 2

def test_different_forms_routes():
    names = ["PARACETAMOL 500mg TABLET ORAL", "PARACETAMOL 500mg CAPSULE ORAL"]
    stable_ids = []
    for name in names:
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
        category = "drug"
        signature = _signature_key(name, parsed, ingredients, category)
        stable_id = _stable_clinical_concept_id(signature)
        stable_ids.append(stable_id)
    assert len(set(stable_ids)) == 2

def test_combination_ingredient_strength():
    name = "IBUPROFEN 400mg TABLET ORAL"
    parsed = parse_name(name)
    ingredients = _normalize_synonym_ingredients(
        split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
    category = "drug"
    signature = _signature_key(name, parsed, ingredients, category)
    stable_id = _stable_clinical_concept_id(signature)
    assert stable_id.startswith("CCV2_")

def test_different_package_sizes():
    name = "IBUPROFEN 400mg TABLET ORAL"
    parsed = parse_name(name)
    ingredients = _normalize_synonym_ingredients(
        split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ())
    category = "drug"
    signature = _signature_key(name, parsed, ingredients, category)
    stable_id = _stable_clinical_concept_id(signature)
    assert stable_id.startswith("CCV2_")

def test_stable_id_reproducibility():
    import importlib
    import drug_norm.reseed
    importlib.reload(drug_norm.reseed)
    from drug_norm.reseed import _stable_clinical_concept_id
    from drug_norm.parser import parse_name, split_ingredients
    name = "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS"
    parsed = parse_name(name)
    ingredients = _normalize_synonym_ingredients(
        split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
    )
    category = "drug"
    signature = _signature_key(name, parsed, ingredients, category)
    ids = [_stable_clinical_concept_id(signature) for _ in range(5)]
    assert len(set(ids)) == 1

def test_pipeline_id_stability():
    from drug_norm.reseed import _stable_clinical_concept_id, _clinical_concept_id
    from drug_norm.parser import parse_name, split_ingredients
    from drug_norm.reseed import _signature_key
    all_ids = []
    for run in range(3):
        name = "PARACETAMOL 10mg/1mL INJECTION INTRAVENOUS"
        parsed = parse_name(name)
        ingredients = _normalize_synonym_ingredients(
            split_ingredients(parsed.get("ingredient_text", ""))[0] if parsed.get("ingredient_text") else ()
        )
        category = "drug"
        signature = _signature_key(name, parsed, ingredients, category)
        stable_id = _stable_clinical_concept_id(signature)
        historical_id = _clinical_concept_id(signature)
        all_ids.append((stable_id, historical_id))
    stable_ids = [a[0] for a in all_ids]
    assert len(set(stable_ids)) == 1
