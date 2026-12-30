"""Tests for the parts that don't need TensorFlow or a trained model."""
import itertools

from rules_engine.damage import analyze_damage
from rules_engine.porosity import analyze_porosity
from rules_engine.products import PRODUCT_QUERIES
from rules_engine.recommendation import DAMAGE_TIPS, POROSITY_TIPS, damage_to_level, porosity_to_level
from step3_split import group_by_photo, split_photos


def test_every_result_has_matching_advice_and_products():
    for a, b in itertools.product("123", "1234"):
        answers = {**dict.fromkeys(["q1", "q2", "q3", "q4", "q5"], a), **dict.fromkeys(["q6", "q7", "q8", "q9"], b)}
        damage = damage_to_level(analyze_damage(answers))
        porosity = porosity_to_level(analyze_porosity(answers))
        assert damage in DAMAGE_TIPS
        assert porosity in POROSITY_TIPS
        for hair in ("straight", "wavy", "curly", "coily"):
            assert (hair, damage, porosity) in PRODUCT_QUERIES


def test_damage_levels():
    assert damage_to_level("Healthy") == "low"
    assert damage_to_level("Severe Damage") == "high"


def test_float_test_is_optional():
    base = {"q1": "3", "q2": "3", "q3": "3", "q5": "3"}
    assert analyze_porosity({**base, "q4": "4"}) == "High Porosity"


def test_no_photo_appears_in_two_splits():
    files = [f"original_{i}.jpg" for i in range(50)]
    files += [f"curly_aug_{i}_{n}.jpg" for i in range(50) for n in range(5)]
    parts = split_photos(files)
    ids = {name: set(group_by_photo(part)) for name, part in parts.items()}
    assert not (ids["train"] & ids["test"] or ids["train"] & ids["val"] or ids["val"] & ids["test"])
    assert sorted(f for part in parts.values() for f in part) == sorted(files)
