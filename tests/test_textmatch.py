import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from smarthome import engines, i18n, knowledge as K  # noqa: E402


@pytest.mark.parametrize("typed, key", [
    ("cheesecake", "cheesecake"), ("cake", "cake"), ("chicken pizza", "pizza"), ("بيتزا دجاج", "pizza"),
    ("tavuklu pizza", "pizza"), ("roast fish", "fish"), ("roast", "roast"), ("roast chicken", "chicken"),
    ("الدجاج", "chicken"), ("جداد", "chicken"), ("Balık", "fish"), ("köfteler", "kofta"), ("meatballs", "kofta"),
    ("sushi", None),
])
def test_foods(typed, key):
    assert engines.match_food(typed) == key


@pytest.mark.parametrize("typed, name", [
    ("طماطة", "tomato"), ("بيضة", "egg"), ("الطماطم", "tomato"), ("2 fresh Tomatoes", "tomato"), ("red onions", "onion"),
    ("دكوة", "peanut butter"), ("Yumurta", "egg"), ("un", "flour"), ("eggplant", "eggplant"),
    ("coconut milk", "coconut milk"), ("tomato paste", "tomato paste"),  # different things: left as typed
])
def test_ingredients(typed, name):
    assert engines.normalise_ingredient(typed) == name


@pytest.mark.parametrize("typed, kind, colour", [
    ("طرحة سوداء", "hijab", "black"), ("بلوزة بيضاء", "shirt", "white"), ("توب أبيض", "dress", "white"),
    ("KIRMIZI ETEK", "skirt", "red"), ("sweatshirt", "sweater", None), ("dress shoes", "formal shoes", None),
    ("black shoes", "shoes", "black"),
])
def test_clothes(typed, kind, colour):
    got = engines.parse_clothing(typed)
    assert (got["type"], got["colour"]) == (kind, colour)


@pytest.mark.parametrize("typed, key", [("rosemary", "rosemary"), ("roses", "rose"), ("الصبار", "cactus"), ("limon ağacı", "lemon tree")])
def test_plants(typed, key):
    assert engines.match_plant(typed) == key


def test_every_alias_finds_its_own_entry():
    for table, match in ((K.FOODS, engines.match_food), (K.PLANTS, engines.match_plant),
                         (K.CLOTHES, lambda x: engines.parse_clothing(x)["type"])):
        for key, entry in table.items():
            for alias in [key, *entry["aliases"]]:
                assert match(alias) == key, alias
    for alias, name in K.ALIASES.items():
        assert engines.normalise_ingredient(alias) == name, alias


def test_every_recipe_can_be_found_and_is_translated():
    for r in K.RECIPES:
        found = engines.suggest_recipes("mini", r["requires"] + r["optional"])["recipes"]
        assert r["name"] in [x["name"] for x in found]
        assert r["name"] in i18n.TR and r["steps"] in i18n.TR
        assert all(i in i18n.TR for i in r["requires"] + r["optional"])


def test_hijab_always_worn_scarf_only_when_cold():
    closet = ["white shirt", "black trousers", "shoes", "coat", "طرحة سوداء", "grey scarf"]
    warm = [o["item"] for o in engines.plan_outfit(closet, 30)["outfit"]]
    cold = [o["item"] for o in engines.plan_outfit(closet, 5)["outfit"]]
    assert "طرحة سوداء" in warm and "grey scarf" not in warm
    assert "طرحة سوداء" in cold and "grey scarf" in cold


def test_unused_ingredient_is_reported():
    r = engines.suggest_recipes("mini", ["egg", "dragonfruit"])
    assert any("dragonfruit" in n for n in r["notes"])


def test_hot_white_load_warns_about_beige():
    loads = engines.plan_laundry("lg", {"white": 1, "dark": 0, "color": 0})["loads"]
    assert any("beige" in t for t in loads[0]["tips"])
