"""Domain knowledge (data only, no logic). Easy to review and extend."""

# --- Washing machines -------------------------------------------------------
# Fabric care limits: which generic program, hottest safe wash, max spin, advice.
FABRICS = {
    "cotton":    {"label": "Cotton / linen",  "program": "cotton",     "max_temp": 60, "spin": 1200, "tip": None},
    "towels":    {"label": "Towels",          "program": "cotton",     "max_temp": 60, "spin": 1200,
                  "tip": "Wash towels on their own and skip fabric softener (it reduces absorbency)."},
    "synthetic": {"label": "Synthetic / mixed", "program": "synthetics", "max_temp": 40, "spin": 1000, "tip": None},
    "sportswear": {"label": "Sportswear",     "program": "synthetics", "max_temp": 30, "spin": 1000,
                  "tip": "No fabric softener: it traps odours in sportswear."},
    "denim":     {"label": "Denim / jeans",   "program": "cotton",     "max_temp": 40, "spin": 800,
                  "tip": "Turn jeans inside out to protect the colour."},
    "wool":      {"label": "Wool",            "program": "wool",       "max_temp": 30, "spin": 600,
                  "tip": "Use wool detergent and never tumble dry."},
    "silk":      {"label": "Silk / delicates", "program": "delicate",  "max_temp": 30, "spin": 400,
                  "tip": "Use a laundry bag and gentle detergent."},
}

# Per machine type: how the programs are called on that kind of machine,
# its spin limit, and how temperature is controlled.
WASHER_TYPES = {
    "front_load": {
        "programs": {"cotton": "Cotton", "synthetics": "Synthetics / Easy-care",
                     "delicate": "Delicates", "wool": "Wool / Hand wash"},
        "max_spin": 1400, "temp_mode": "degrees",
    },
    "washer_dryer": {
        "programs": {"cotton": "Cotton", "synthetics": "Synthetics / Easy-care",
                     "delicate": "Delicates", "wool": "Wool / Hand wash"},
        "max_spin": 1200, "temp_mode": "degrees",
        "note": "In wash+dry mode, load only about half the drum capacity.",
    },
    "top_load_agitator": {
        "programs": {"cotton": "Normal / Heavy duty", "synthetics": "Permanent Press",
                     "delicate": "Delicates", "wool": "Delicates (cold)"},
        "max_spin": 800, "temp_mode": "label",
        "note": "The agitator is rough on fabric: put delicates in a mesh bag.",
    },
    "top_load_impeller": {
        "programs": {"cotton": "Normal", "synthetics": "Easy care",
                     "delicate": "Delicate", "wool": "Delicate (cold)"},
        "max_spin": 900, "temp_mode": "label",
    },
    "arcelik_dial": {
        "programs": {"cotton": "Pamuklu (Cotton)", "synthetics": "Sentetik (Synthetics)",
                     "delicate": "Narin (Delicates)", "wool": "Yünlü (Wool)"},
        "max_spin": 800, "temp_mode": "degrees",
        "dial_temps": [30, 40, 50, 60, 70, 80, 90],
        "spin_text": "automatic (use the Sıkma Yok button to skip the spin)",
        "quick": "Mini 30",
        "extras": {"heavy": "Press the Ön Yıkama (pre-wash) button.",
                   "delicate": "Press the Sıkma Yok (no spin) button for very delicate items."},
        "note": ("Arçelik 5 kg dial machine: turn the left knob to the program and the right knob to the "
                 "temperature (Isıtma Yok = cold). Do not load more than 5 kg. "
                 "Elde Yıkama = hand wash, Durulama = rinse only, Sıkma+Pompa = spin and drain only."),
    },
    "bosch_siemens": {
        "programs": {"cotton": "Cottons", "synthetics": "Easy-Care",
                     "delicate": "Delicates/Silk", "wool": "Wool"},
        "max_spin": 1400, "temp_mode": "degrees", "dial_temps": [20, 30, 40, 60, 90],
        "quick": "Quick 15/30",
        "extras": {"heavy": "Add the Prewash option (if your model has it).",
                   "delicate": "Lower the spin speed to 400-600 rpm for delicate items."},
        "note": "Bosch / Siemens: program names can differ slightly by model year, so check the names on your panel.",
    },
    "samsung": {
        "programs": {"cotton": "Cotton", "synthetics": "Synthetics",
                     "delicate": "Delicates", "wool": "Wool"},
        "max_spin": 1400, "temp_mode": "degrees", "dial_temps": [20, 30, 40, 60, 95],
        "quick": "Quick Wash 15'",
        "extras": {"heavy": "Add the Prewash or Intensive option (if your model has it)."},
        "note": "Samsung: for everyday loads the Eco Bubble option washes well even in cold water. Program names can differ by model.",
    },
    "lg": {
        "programs": {"cotton": "Cotton", "synthetics": "Easy Care",
                     "delicate": "Delicates", "wool": "Wool"},
        "max_spin": 1400, "temp_mode": "degrees", "dial_temps": [20, 30, 40, 60, 95],
        "quick": "Quick 30",
        "extras": {"heavy": "Add the Prewash option (if your model has it)."},
        "note": "LG: the Steam / TurboWash options are not needed for normal loads. Program names can differ by model.",
    },
    "whirlpool_electrolux": {
        "programs": {"cotton": "Cottons", "synthetics": "Synthetics / Easy care",
                     "delicate": "Delicates", "wool": "Wool / Handwash"},
        "max_spin": 1200, "temp_mode": "degrees", "dial_temps": [30, 40, 60, 90],
        "quick": "Quick 30",
        "extras": {"heavy": "Add the Prewash option (if your model has it)."},
        "note": "Whirlpool / Electrolux / Indesit: program names can differ by model, so check your panel.",
    },
    "twin_tub": {
        "programs": {"cotton": "Wash timer 12-15 min", "synthetics": "Wash timer 8-10 min",
                     "delicate": "Wash timer 4-6 min", "wool": "Wash timer 4-6 min (cold)"},
        "max_spin": None, "temp_mode": "manual",
        "note": "Twin tub: fill the water to the temperature shown, then move the clothes to the spin tub for 3-5 min.",
    },
}

# Starting temperature per colour group (°C), before the fabric limit is applied.
GROUP_TEMPS = {"white": {"light": 40, "normal": 60, "heavy": 60},
               "color": {"light": 30, "normal": 30, "heavy": 40},
               "dark":  {"light": 30, "normal": 30, "heavy": 30}}

GROUP_LABELS = {"white": "Whites", "color": "Colours", "dark": "Darks (black / grey / navy)"}


# --- Fridge / kitchen -------------------------------------------------------------------
# Names the user (or the vision model) may write -> canonical ingredient name.
ALIASES = {
    "tomatoes": "tomato", "طماطم": "tomato", "بندورة": "tomato",
    "eggs": "egg", "بيض": "egg", "onions": "onion", "بصل": "onion",
    "potatoes": "potato", "بطاطس": "potato", "بطاطا": "potato",
    "chicken breast": "chicken", "دجاج": "chicken", "فراخ": "chicken",
    "رز": "rice", "أرز": "rice", "معكرونة": "pasta", "spaghetti": "pasta", "macaroni": "pasta",
    "جبن": "cheese", "جبنة": "cheese", "حليب": "milk", "لبن": "milk",
    "دقيق": "flour", "تونة": "tuna", "عدس": "lentils", "lentil": "lentils",
    "جزر": "carrot", "carrots": "carrot", "خيار": "cucumber", "cucumbers": "cucumber",
    "خس": "lettuce", "بامية": "okra", "فول": "beans", "fava beans": "beans", "foul": "beans",
    "ثوم": "garlic", "عيش": "bread", "خبز": "bread", "زبادي": "yogurt", "yoghurt": "yogurt",
    "لحمة": "beef", "لحم": "beef", "meat": "beef", "سبانخ": "spinach",
    "فلفل": "pepper", "bell pepper": "pepper", "peppers": "pepper",
    "ليمون": "lemon", "lemons": "lemon", "باذنجان": "eggplant", "aubergine": "eggplant",
    "طماطة": "tomato", "قوطة": "tomato", "بيضة": "egg", "بصلة": "onion", "بطاطة": "potato", "جداد": "chicken",
    "أرز أبيض": "rice", "مكرونة": "pasta", "روب": "yogurt", "ويكة": "okra", "لحم مفروم": "beef", "minced meat": "beef",
    "ground beef": "beef", "mince": "beef", "أسماك": "fish", "سمك": "fish", "balık": "fish",
    "زبدة": "butter", "tereyağı": "butter", "سكر": "sugar", "şeker": "sugar",
    "حمص": "chickpeas", "كبكبي": "chickpeas", "chickpea": "chickpeas", "nohut": "chickpeas",
    "طحينة": "tahini", "طحنية": "tahini", "tahin": "tahini", "موز": "banana", "muz": "banana",
    "دكوة": "peanut butter", "زبدة الفول السوداني": "peanut butter", "fıstık ezmesi": "peanut butter",
    "كوسة": "zucchini", "courgette": "zucchini", "kabak": "zucchini",
    "فطر": "mushroom", "مشروم": "mushroom", "mantar": "mushroom",
    "كريمة": "cream", "krema": "cream", "شوفان": "oats", "oatmeal": "oats", "yulaf": "oats",
    "بقدونس": "parsley", "maydanoz": "parsley",
}
# Words that only describe an ingredient: "2 fresh red onions" is still "onion".
DESCRIPTORS = {
    "fresh", "frozen", "cooked", "boiled", "raw", "chopped", "sliced", "large", "small", "medium", "big", "ripe",
    "red", "green", "yellow", "white", "brown", "cherry", "sweet", "whole", "plain", "greek", "boneless",
    "breast", "breasts", "thigh", "thighs", "fillet", "fillets", "slice", "slices", "clove", "cloves",
    "canned", "can", "of", "kg", "g", "gram", "grams", "cup", "cups", "some", "a", "an",
    "طازج", "طازجة", "مجمد", "مجمدة", "كبير", "كبيرة", "صغير", "صغيرة", "أحمر", "حمراء", "أخضر", "خضراء",
    "أبيض", "بيضاء", "صدور", "صدر", "أفخاذ", "حبة", "حبات", "كيلو", "شوية", "علبة", "فصوص",
    "taze", "kırmızı", "yeşil", "beyaz", "büyük", "küçük", "göğsü", "adet", "tane", "dilim", "diş",
}
# Things we assume every kitchen has, so recipes never "miss" them.
PANTRY = {"salt", "oil", "water", "spices", "black pepper"}

# requires = must have; optional = nice to have.
RECIPES = [
    {"name": "Shakshuka", "requires": ["egg", "tomato", "onion"], "optional": ["garlic", "pepper"], "minutes": 25,
     "steps": "Sauté onion, add chopped tomato until saucy, make wells, crack eggs in, cover 5-7 min."},
    {"name": "Omelette", "requires": ["egg"], "optional": ["cheese", "onion", "tomato", "spinach"], "minutes": 10,
     "steps": "Whisk eggs with salt, cook in a hot oiled pan, add fillings, fold."},
    {"name": "Chicken and rice", "requires": ["chicken", "rice", "onion"], "optional": ["carrot", "garlic"], "minutes": 45,
     "steps": "Brown chicken with onion, add rice and 2x water, simmer covered until rice is done."},
    {"name": "Lentil soup", "requires": ["lentils", "onion"], "optional": ["carrot", "potato", "lemon", "garlic"], "minutes": 35,
     "steps": "Sauté onion, add rinsed lentils and water, simmer 25 min, blend, finish with lemon."},
    {"name": "Pasta with tomato sauce", "requires": ["pasta", "tomato", "onion"], "optional": ["garlic", "cheese"], "minutes": 25,
     "steps": "Boil pasta; simmer onion and tomato into a sauce; toss together."},
    {"name": "Foul medames", "requires": ["beans", "tomato"], "optional": ["onion", "egg", "lemon", "garlic", "cheese"], "minutes": 15,
     "steps": "Warm the beans, mash lightly, top with chopped tomato, oil and lemon."},
    {"name": "Tuna sandwich", "requires": ["tuna", "bread"], "optional": ["lettuce", "tomato", "cucumber", "lemon"], "minutes": 5,
     "steps": "Mix tuna with lemon, fill bread, add vegetables."},
    {"name": "Fresh salad", "requires": ["tomato", "cucumber"], "optional": ["onion", "lettuce", "lemon", "cheese"], "minutes": 10,
     "steps": "Chop everything, dress with lemon, oil and salt."},
    {"name": "Okra stew (bamia)", "requires": ["okra", "onion", "tomato"], "optional": ["beef", "garlic", "lemon"], "minutes": 50,
     "steps": "Brown onion (and meat), add tomato and okra, simmer until tender."},
    {"name": "Oven potatoes", "requires": ["potato"], "optional": ["garlic", "onion"], "minutes": 40,
     "steps": "Cut, toss with oil and salt, roast at 200°C until golden."},
    {"name": "Egg fried rice", "requires": ["rice", "egg"], "optional": ["carrot", "onion", "pepper"], "minutes": 20,
     "steps": "Stir-fry vegetables, add cooked rice, push aside and scramble eggs in, mix."},
    {"name": "Cheese toast", "requires": ["bread", "cheese"], "optional": ["egg", "tomato"], "minutes": 8,
     "steps": "Top bread with cheese (and tomato), grill until melted."},
    {"name": "Chicken soup", "requires": ["chicken", "onion", "potato", "carrot"], "optional": ["garlic", "lemon"], "minutes": 50,
     "steps": "Boil chicken with onion, add chopped vegetables, simmer until tender."},
    {"name": "Pancakes", "requires": ["flour", "egg", "milk"], "optional": ["yogurt"], "minutes": 20,
     "steps": "Whisk batter, rest 10 min, cook on a lightly oiled pan."},
    {"name": "Eggplant in tomato sauce", "requires": ["eggplant", "tomato", "onion"], "optional": ["garlic", "pepper", "cheese"], "minutes": 40,
     "steps": "Fry eggplant slices, simmer in onion-tomato sauce."},
    {"name": "Eggplant and peanut salad (salatat aswad)", "requires": ["eggplant", "tomato", "peanut butter"], "optional": ["garlic", "lemon", "onion"], "minutes": 30,
     "steps": "Fry or roast the eggplant, mash it, mix with peanut butter, lemon and chopped tomato."},
    {"name": "Hummus", "requires": ["chickpeas", "tahini", "lemon"], "optional": ["garlic"], "minutes": 10,
     "steps": "Blend cooked chickpeas with tahini, lemon and garlic until smooth; top with oil."},
    {"name": "Baba ghanoush", "requires": ["eggplant", "tahini", "lemon"], "optional": ["garlic", "yogurt", "parsley"], "minutes": 40,
     "steps": "Roast the eggplant whole until soft, scoop out, mash with tahini, lemon and garlic."},
    {"name": "Falafel", "requires": ["chickpeas", "onion", "garlic"], "optional": ["parsley", "flour"], "minutes": 40,
     "steps": "Soak dry chickpeas overnight (do not boil), grind with onion and garlic, shape and fry until brown."},
    {"name": "Lentils and rice (mujaddara)", "requires": ["lentils", "rice", "onion"], "optional": ["yogurt"], "minutes": 45,
     "steps": "Fry sliced onion until dark, half-cook the lentils, add rice and water, simmer, top with the onion."},
    {"name": "Menemen", "requires": ["egg", "tomato", "pepper"], "optional": ["onion", "cheese"], "minutes": 15,
     "steps": "Soften the pepper, add chopped tomato and cook down, stir in the eggs until just set."},
    {"name": "Pasta with minced meat", "requires": ["pasta", "beef", "tomato", "onion"], "optional": ["garlic", "cheese", "carrot"], "minutes": 40,
     "steps": "Brown the meat with onion, add tomato and simmer 20 min, serve over boiled pasta."},
    {"name": "Creamy mushroom pasta", "requires": ["pasta", "mushroom", "cream"], "optional": ["garlic", "cheese", "chicken"], "minutes": 25,
     "steps": "Fry the mushrooms until golden, add cream and simmer 3 min, toss with boiled pasta."},
    {"name": "Beef and potato stew", "requires": ["beef", "potato", "onion", "tomato"], "optional": ["carrot", "garlic"], "minutes": 90,
     "steps": "Brown the beef with onion, add tomato and water, simmer 60 min, add potato for the last 25 min."},
    {"name": "Baked fish with lemon", "requires": ["fish", "lemon"], "optional": ["garlic", "tomato", "potato", "parsley"], "minutes": 30,
     "steps": "Season the fish with lemon, garlic and oil, bake at 180°C for about 20 min until it flakes."},
    {"name": "Zucchini fritters", "requires": ["zucchini", "egg", "flour"], "optional": ["cheese", "onion", "parsley"], "minutes": 25,
     "steps": "Grate and squeeze the zucchini, mix with egg and flour, fry spoonfuls until golden."},
    {"name": "Mashed potatoes", "requires": ["potato", "milk", "butter"], "optional": ["garlic", "cheese"], "minutes": 30,
     "steps": "Boil the potatoes until soft, drain, mash with warm milk and butter."},
    {"name": "Cucumber yogurt salad", "requires": ["cucumber", "yogurt"], "optional": ["garlic", "lemon"], "minutes": 5,
     "steps": "Grate or chop the cucumber, mix with yogurt, garlic and salt, serve cold."},
    {"name": "French toast", "requires": ["bread", "egg", "milk"], "optional": ["butter", "sugar", "banana"], "minutes": 12,
     "steps": "Whisk egg and milk, soak the bread, fry in butter or oil until golden on both sides."},
    {"name": "Rice pudding", "requires": ["rice", "milk", "sugar"], "optional": ["butter"], "minutes": 40,
     "steps": "Simmer rice in milk on low heat, stirring often, until thick; add sugar at the end."},
    {"name": "Oatmeal", "requires": ["oats", "milk"], "optional": ["banana", "sugar", "peanut butter"], "minutes": 8,
     "steps": "Simmer oats in milk for 5 min while stirring, then add the toppings."},
    {"name": "Banana smoothie", "requires": ["banana", "milk"], "optional": ["yogurt", "oats", "peanut butter"], "minutes": 5,
     "steps": "Blend everything until smooth and drink it cold."},
]

# Storage advice depends on the fridge type the user picked.
FRIDGE_TIPS = {
    "single_door": ["The small freezer box is for short-term freezing only; don't rely on it for long storage."],
    "top_freezer": ["Keep raw meat and chicken on the bottom shelf so it can't drip onto other food."],
    "bottom_freezer": ["Eye-level shelves are the easiest to see: keep leftovers and things to use soon there."],
    "side_by_side": ["Shelves are narrow: store tall bottles in the door and plan trays instead of big dishes."],
    "french_door": ["Use the wide shelves for platters; keep raw meat in the lowest drawer."],
    "mini": ["No real freezer: don't buy frozen food for this fridge, and keep it for drinks and ready-to-eat items."],
}


# --- Ovens ------------------------------------------------------------------------------
# temp = °C for a *conventional* oven. minutes = fixed time, or fixed + per_kg * weight.
FOODS = {
    "chicken":  {"aliases": ["chicken", "دجاج", "فراخ"], "temp": 200, "fixed": 15, "per_kg": 45, "default_kg": 1.5, "max_kg": 4,
                 "heat": "Top + bottom heat", "rack": "Middle", "preheat": 15,
                 "tips": ["Cooked when the thickest part reaches 75°C (juices run clear).", "Cover with foil if the skin browns too fast."]},
    "fish":     {"aliases": ["fish", "سمك"], "temp": 180, "minutes": 20, "heat": "Top + bottom heat", "rack": "Middle",
                 "preheat": 10, "tips": ["Done at 63°C inside; it should flake easily with a fork."]},
    "potatoes": {"aliases": ["potato", "potatoes", "fries", "بطاطس", "بطاطا"], "temp": 210, "minutes": 40,
                 "heat": "Top + bottom heat", "rack": "Upper-middle", "preheat": 15,
                 "tips": ["Dry the pieces and spread them in one layer so they crisp.", "Turn them halfway."]},
    "vegetables": {"aliases": ["vegetable", "vegetables", "veggies", "خضار", "خضروات"], "temp": 200, "minutes": 25,
                   "heat": "Top + bottom heat", "rack": "Middle", "preheat": 10, "tips": ["Cut to equal sizes for even cooking."]},
    "cake":     {"aliases": ["cake", "كيك", "كيكة"], "temp": 170, "minutes": 35, "heat": "Bottom + top heat (no grill)",
                 "rack": "Middle", "preheat": 15,
                 "tips": ["Don't open the door in the first 20 minutes.", "Done when a skewer comes out clean."]},
    "bread":    {"aliases": ["bread", "عيش", "خبز"], "temp": 220, "minutes": 25, "heat": "Bottom + top heat", "rack": "Lower-middle",
                 "preheat": 20, "tips": ["Place a tray of hot water on the bottom for a crisp crust."]},
    "pizza":    {"aliases": ["pizza", "بيتزا"], "temp": 240, "minutes": 12, "heat": "Bottom heat dominant", "rack": "Lower",
                 "preheat": 20, "tips": ["Preheat the tray too for a crisp base."]},
    "lasagna":  {"aliases": ["lasagna", "lasagne", "لازانيا", "pasta bake"], "temp": 180, "minutes": 40,
                 "heat": "Top + bottom heat", "rack": "Middle", "preheat": 10,
                 "tips": ["Cover with foil for the first 30 minutes, then uncover to brown."]},
    "roast":    {"aliases": ["roast", "beef", "lamb", "meat", "لحمة", "لحم", "ضاني"], "temp": 180, "fixed": 20, "per_kg": 50,
                 "default_kg": 1.0, "max_kg": 6, "heat": "Top + bottom heat", "rack": "Lower-middle", "preheat": 15,
                 "tips": ["Medium is 63°C inside; rest the meat 10 minutes before cutting."]},
    "kofta":    {"aliases": ["kofta", "kebab", "burger", "كفتة", "كباب"], "temp": 200, "minutes": 25,
                 "heat": "Top + bottom heat, grill for the last 3 min", "rack": "Upper-middle", "preheat": 10,
                 "tips": ["Cook through to 71°C inside (minced meat)."]},
    "cookies":  {"aliases": ["cookie", "cookies", "biscuit", "biscuits", "بسكويت", "كعك", "كحك"], "temp": 175, "minutes": 12,
                 "heat": "Top + bottom heat", "rack": "Middle", "preheat": 10,
                 "tips": ["Leave space between them; they firm up as they cool."]},
    "sambusa":  {"aliases": ["sambusa", "samosa", "سمبوسة", "سمبوسه"], "temp": 200, "minutes": 25, "heat": "Top + bottom heat",
                 "rack": "Middle", "preheat": 10, "tips": ["Brush with oil or egg wash and turn once."]},
    "chicken pieces": {"aliases": ["chicken breast", "chicken thigh", "chicken wing", "chicken leg", "drumstick", "صدور دجاج",
                                   "أفخاذ دجاج", "أجنحة دجاج", "tavuk göğsü", "tavuk but", "tavuk kanat"],
                       "temp": 200, "minutes": 35, "heat": "Top + bottom heat", "rack": "Middle", "preheat": 15,
                       "tips": ["Cooked when the thickest part reaches 75°C (juices run clear)."]},
    "turkey":   {"aliases": ["turkey", "ديك رومي", "hindi"], "temp": 170, "fixed": 20, "per_kg": 35, "default_kg": 4, "max_kg": 7,
                 "heat": "Top + bottom heat", "rack": "Lower-middle", "preheat": 15,
                 "tips": ["Cooked when the thickest part reaches 75°C (juices run clear).", "Cover with foil if the skin browns too fast."]},
    "cheesecake": {"aliases": ["cheesecake", "cheese cake", "تشيز كيك", "تشيزكيك"], "temp": 160, "minutes": 55, "dish": True,
                   "heat": "Bottom + top heat (no grill)", "rack": "Middle", "preheat": 15,
                   "tips": ["The centre should still wobble slightly; let it cool slowly in the oven with the door ajar."]},
    "muffins":  {"aliases": ["muffin", "cupcake", "مافن", "كب كيك"], "temp": 180, "minutes": 20, "dish": True,
                 "heat": "Bottom + top heat (no grill)", "rack": "Middle", "preheat": 15,
                 "tips": ["Done when a skewer comes out clean."]},
    "basbousa": {"aliases": ["basbousa", "semolina cake", "بسبوسة", "revani"], "temp": 180, "minutes": 35, "dish": True,
                 "heat": "Bottom + top heat (no grill)", "rack": "Middle", "preheat": 15,
                 "tips": ["Pour the cool syrup over it while it is still hot."]},
    "baklava":  {"aliases": ["baklava", "بقلاوة"], "temp": 170, "minutes": 45, "dish": True,
                 "heat": "Bottom + top heat (no grill)", "rack": "Middle", "preheat": 15,
                 "tips": ["Cut it before baking.", "Pour the cool syrup over it while it is still hot."]},
    "borek":    {"aliases": ["borek", "burek", "börek", "بوريك", "برك"], "temp": 190, "minutes": 35, "dish": True,
                 "heat": "Bottom + top heat", "rack": "Middle", "preheat": 15,
                 "tips": ["Brush the top with egg or yogurt and cut it before baking."]},
    "moussaka": {"aliases": ["moussaka", "musakka", "مسقعة"], "temp": 180, "minutes": 40, "dish": True,
                 "heat": "Top + bottom heat", "rack": "Middle", "preheat": 10,
                 "tips": ["Let it rest 10 minutes before serving so it holds its shape."]},
    "pie":      {"aliases": ["pie", "quiche", "فطيرة", "turta", "tart", "tartlet"], "temp": 190, "minutes": 45, "dish": True,
                 "heat": "Bottom + top heat", "rack": "Lower-middle", "preheat": 15,
                 "tips": ["Cover the edges with foil if they brown too fast."]},
}
# In "chicken pizza" or "بيتزا دجاج" the dish decides the settings, not the ingredient.
for _dish in ("cake", "bread", "pizza", "lasagna", "kofta", "cookies", "sambusa"):
    FOODS[_dish]["dish"] = True
FOODS["kofta"]["aliases"] += ["meatball", "كرات لحم"]
FOODS["lasagna"]["aliases"] += ["مكرونة بالبشاميل", "معكرونة بالبشاميل", "fırın makarna"]
FOODS["chicken"]["aliases"] += ["جداد", "فرخة", "دجاجة"]
FOODS["fish"]["aliases"] += ["salmon", "سمكة", "somon"]
FOODS["vegetables"]["aliases"] += ["eggplant", "zucchini", "باذنجان", "كوسة", "patlıcan", "kabak"]
FOODS["potatoes"]["aliases"] += ["بطاطة"]
FOODS["bread"]["aliases"] += ["رغيف"]
FOODS["sambusa"]["aliases"] += ["سمبوسك", "سنبوسة"]
COOKING_WORDS = {"roast", "kızartma"}  # "roast fish" is fish; on its own "roast" means meat

# How each oven type changes the plan: °C offset, time factor, name of the heating mode, extra tips.
OVEN_TYPES = {
    "conventional": {"offset": 0, "time": 1.0, "mode": None, "tips": ["Preheat fully; the oven's light/beep may come before the walls are hot."]},
    "fan": {"offset": -20, "time": 0.9, "mode": "Fan / convection", "tips": ["The fan cooks faster, so we lowered the temperature by 20°C."]},
    "gas": {"offset": 0, "time": 1.0, "mode": "Gas flame, tray on the middle shelf",
            "tips": ["Heat comes from the bottom: rotate the tray halfway for even browning."]},
    "microwave_combo": {"offset": -20, "time": 0.85, "mode": "Combi / convection (not microwave-only)",
                        "tips": ["Use oven-safe, non-metal dishes in combi mode unless the manual allows the metal rack."]},
    "air_fryer": {"offset": -20, "time": 0.75, "mode": "Air fry / bake",
                  "tips": ["Don't overcrowd the basket; shake or turn halfway."]},
    "arcelik_oven": {"offset": 0, "time": 1.0, "mode": None,
                     "mode_names": {"Top + bottom heat": "Alt-üst ısıtma (static: top + bottom)",
                                    "Bottom + top heat (no grill)": "Alt-üst ısıtma (static: top + bottom)",
                                    "Bottom + top heat": "Alt-üst ısıtma (static: top + bottom)",
                                    "Bottom heat dominant": "Alt ısıtma (bottom heat)",
                                    "Top + bottom heat, grill for the last 3 min": "Alt-üst ısıtma, then Izgara (grill) for the last 3 min"},
                     "tips": ["Arçelik / Beko / Vestel oven: if you use Fanlı (fan) mode instead, lower the temperature by 20°C and check 10% earlier.",
                              "Preheat fully before putting the food in."]},
    "bosch_oven": {"offset": 0, "time": 1.0, "mode": None,
                   "mode_names": {"Top + bottom heat": "Top/bottom heat",
                                  "Bottom + top heat (no grill)": "Top/bottom heat",
                                  "Bottom + top heat": "Top/bottom heat",
                                  "Bottom heat dominant": "Pizza setting (or Bottom heat)",
                                  "Top + bottom heat, grill for the last 3 min": "Top/bottom heat, then Grill for the last 3 min"},
                   "tips": ["Bosch / Siemens oven: if you use 4D Hot Air, lower the temperature by 20°C and check 10% earlier.",
                            "Preheat fully before putting the food in."]},
    "samsung_oven": {"offset": 0, "time": 1.0, "mode": None,
                     "mode_names": {"Top + bottom heat": "Conventional",
                                    "Bottom + top heat (no grill)": "Conventional",
                                    "Bottom + top heat": "Conventional",
                                    "Bottom heat dominant": "Pizza / Bottom heat",
                                    "Top + bottom heat, grill for the last 3 min": "Conventional, then Grill for the last 3 min"},
                     "tips": ["Samsung oven: if you use Convection (fan) mode, lower the temperature by 20°C and check 10% earlier.",
                              "Preheat fully before putting the food in."]},
    "steam_oven": {"offset": -10, "time": 0.9, "mode": "Combi steam (steam + hot air)",
                   "tips": ["Steam keeps food moist: use the Combi Steam mode for meat, fish and bread, and plain Hot Air for crisp roast potatoes."]},
    "toaster": {"offset": 0, "time": 0.9, "mode": None,
                "tips": ["Small ovens have hot spots near the elements: check early and turn the tray."]},
}

GAS_MARKS = [(140, 1), (150, 2), (160, 3), (180, 4), (190, 5), (200, 6), (220, 7), (230, 8), (240, 9)]


# --- Wardrobe -----------------------------------------------------------------------------
# cat: top/bottom/outer/shoes/dress. warmth 0-4, formality 0 casual..2 formal, sport, waterproof, open (open shoes)
CLOTHES = {
    "t-shirt":  {"aliases": ["t-shirt", "tshirt", "tee", "فنيلة", "تيشرت", "تي شيرت", "تيشيرت"], "cat": "top", "warmth": 1, "formality": 0},
    "shirt":    {"aliases": ["shirt", "blouse", "قميص", "بلوزة"], "cat": "top", "warmth": 1, "formality": 2},
    "sweater":  {"aliases": ["sweater", "jumper", "pullover", "sweatshirt", "hoodie", "كنزة", "سويتر", "هودي"], "cat": "top", "warmth": 3, "formality": 1},
    "sport top": {"aliases": ["sport top", "sports top", "jersey", "tank top"], "cat": "top", "warmth": 1, "formality": 0, "sport": True},
    "jeans":    {"aliases": ["jeans", "denim", "جينز"], "cat": "bottom", "warmth": 2, "formality": 0},
    "trousers": {"aliases": ["trousers", "pants", "slacks", "chinos", "بنطلون", "بنطال", "بنطلونات"], "cat": "bottom", "warmth": 2, "formality": 2},
    "shorts":   {"aliases": ["shorts", "شورت"], "cat": "bottom", "warmth": 0, "formality": 0},
    "skirt":    {"aliases": ["skirt", "جيبة", "تنورة"], "cat": "bottom", "warmth": 1, "formality": 2},
    "joggers":  {"aliases": ["joggers", "sweatpants", "track pants", "leggings", "ترينج"], "cat": "bottom", "warmth": 2, "formality": 0, "sport": True},
    "dress":    {"aliases": ["dress", "abaya", "jalabiya", "thobe", "فستان", "عباية", "جلابية", "ثوب", "توب", "عباءة"], "cat": "dress", "warmth": 3, "formality": 2},
    "jacket":   {"aliases": ["jacket", "blazer", "جاكيت", "بدلة"], "cat": "outer", "warmth": 2, "formality": 2},
    "coat":     {"aliases": ["coat", "parka", "palto", "بالطو", "معطف"], "cat": "outer", "warmth": 4, "formality": 2},
    "raincoat": {"aliases": ["raincoat", "windbreaker", "k-way"], "cat": "outer", "warmth": 2, "formality": 0, "waterproof": True},
    "cardigan": {"aliases": ["cardigan", "كارديجان"], "cat": "outer", "warmth": 2, "formality": 1},
    "sneakers": {"aliases": ["sneakers", "trainers", "running shoes", "كوتشي", "حذاء رياضي"], "cat": "shoes", "warmth": 0, "formality": 0, "sport": True},
    "boots":    {"aliases": ["boots", "بوت"], "cat": "shoes", "warmth": 0, "formality": 1, "waterproof": True},
    "sandals":  {"aliases": ["sandals", "slippers", "flip flops", "صندل", "شبشب"], "cat": "shoes", "warmth": 0, "formality": 0, "open": True},
    "formal shoes": {"aliases": ["formal shoes", "loafers", "heels", "oxford", "dress shoes", "leather shoes", "حذاء رسمي", "جزمة رسمية", "كعب"], "cat": "shoes", "warmth": 0, "formality": 2},
    "shoes":    {"aliases": ["shoes", "shoe", "حذاء", "جزمة", "ayakkabı"], "cat": "shoes", "warmth": 0, "formality": 1},
    "hijab":    {"aliases": ["hijab", "headscarf", "head scarf", "طرحة", "حجاب", "başörtüsü", "eşarp"], "cat": "scarf", "warmth": 0, "formality": 1},
    "winter scarf": {"aliases": ["scarf", "شال", "كوفية", "atkı", "şal"], "cat": "scarf", "warmth": 1, "formality": 1, "cold_only": True},
}
COLOURS = {"white": ["white", "أبيض", "ابيض"], "black": ["black", "أسود", "اسود"], "grey": ["grey", "gray", "رمادي", "رمادية"],
           "beige": ["beige", "cream", "بيج", "كريم"], "navy": ["navy", "كحلي"], "blue": ["blue", "أزرق", "ازرق"],
           "red": ["red", "أحمر", "احمر"], "green": ["green", "أخضر", "اخضر"], "yellow": ["yellow", "أصفر", "اصفر"],
           "brown": ["brown", "بني"], "pink": ["pink", "وردي"], "purple": ["purple", "بنفسجي"], "orange": ["orange", "برتقالي"]}
for _name, _word in {"white": "بيضاء", "black": "سوداء", "blue": "زرقاء", "red": "حمراء", "green": "خضراء",
                     "yellow": "صفراء", "brown": "بنية"}.items():
    COLOURS[_name].append(_word)
NEUTRALS = {"white", "black", "grey", "beige", "navy", "brown"}
OCCASION_TARGET = {"daily": 1, "formal": 2, "sport": 0}

# --- Plants -------------------------------------------------------------------------------
PLANTS = {
    "aloe vera":    {"aliases": ["aloe", "صبار الألوة", "ألوفيرا"], "days": 14, "light": "Bright light, some direct sun", "succulent": True},
    "cactus":       {"aliases": ["cactus", "cacti", "صبار", "صبّار"], "days": 21, "light": "Full sun", "succulent": True},
    "snake plant":  {"aliases": ["snake plant", "sansevieria", "لسان الحماة"], "days": 14, "light": "Low to bright indirect light", "succulent": True},
    "pothos":       {"aliases": ["pothos", "money plant", "devil's ivy", "بوتس"], "days": 7, "light": "Indirect light"},
    "peace lily":   {"aliases": ["peace lily", "spathiphyllum"], "days": 6, "light": "Low to medium indirect light"},
    "basil":        {"aliases": ["basil", "ريحان"], "days": 3, "light": "6+ hours of sun"},
    "mint":         {"aliases": ["mint", "peppermint", "spearmint", "نعناع"], "days": 3, "light": "Partial shade to sun"},
    "tomato":       {"aliases": ["tomato plant", "tomatoes plant", "طماطم"], "days": 3, "light": "Full sun"},
    "rose":         {"aliases": ["rose", "roses", "ورد", "وردة"], "days": 4, "light": "6+ hours of sun"},
    "jasmine":      {"aliases": ["jasmine", "ياسمين"], "days": 5, "light": "Sun to partial shade"},
    "fern":         {"aliases": ["fern", "سرخس"], "days": 4, "light": "Indirect light, high humidity"},
    "ficus":        {"aliases": ["ficus", "rubber plant", "فيكس"], "days": 8, "light": "Bright indirect light"},
    "spider plant": {"aliases": ["spider plant", "chlorophytum", "نبات العنكبوت"], "days": 7, "light": "Bright indirect light"},
    "monstera":     {"aliases": ["monstera", "swiss cheese plant", "مونستيرا", "قفص صدري"], "days": 8, "light": "Bright indirect light"},
    "orchid":       {"aliases": ["orchid", "phalaenopsis", "أوركيد", "أوركيدا", "orkide"], "days": 8, "light": "Bright indirect light"},
    "zz plant":     {"aliases": ["zz plant", "zamioculcas", "زاميا", "zamia"], "days": 18, "light": "Low to bright indirect light", "succulent": True},
    "jade plant":   {"aliases": ["jade plant", "crassula", "شجرة اليشم", "yeşim bitkisi"], "days": 14, "light": "Bright light, some direct sun", "succulent": True},
    "rosemary":     {"aliases": ["rosemary", "إكليل الجبل", "روزماري", "biberiye"], "days": 8, "light": "6+ hours of sun"},
    "lavender":     {"aliases": ["lavender", "لافندر", "خزامى", "lavanta"], "days": 8, "light": "6+ hours of sun"},
    "geranium":     {"aliases": ["geranium", "pelargonium", "جيرانيوم", "عطرة", "sardunya"], "days": 6, "light": "6+ hours of sun"},
    "hibiscus":     {"aliases": ["hibiscus", "كركديه", "hibiskus"], "days": 3, "light": "Full sun"},
    "chili pepper": {"aliases": ["chili", "chilli", "pepper plant", "شطة", "فلفل", "biber"], "days": 3, "light": "Full sun"},
    "lemon tree":   {"aliases": ["lemon", "شجرة ليمون", "ليمون", "limon"], "days": 5, "light": "Full sun"},
}
SYMPTOM_ADVICE = {
    "yellow_leaves": {"wet": "Yellow leaves + wet soil: most likely overwatering or poor drainage. Let the soil dry and check the roots for rot.",
                      "dry": "Yellow leaves + dry soil: likely underwatering (or hungry soil). Water well and feed lightly.",
                      "moist": "Yellow leaves: check for too little light or old leaves dropping naturally; remove the yellow ones."},
    "brown_tips": {"any": "Brown tips usually mean dry air, salt build-up from tap water, or irregular watering. Flush the pot with water and keep a steady routine."},
    "drooping": {"dry": "Drooping + dry soil: the plant is thirsty. Water thoroughly; it should perk up within hours.",
                 "wet": "Drooping + wet soil: possible root rot. Stop watering, check the roots and repot in fresh dry soil if they are brown or mushy.",
                 "moist": "Drooping with moist soil: check for heat stress or too much sun and move it out of direct afternoon sun."},
    "spots": {"any": "Leaf spots are often fungal. Remove affected leaves, water the soil (not the leaves) and improve airflow."},
    "pests": {"any": "Wipe leaves with soapy water or neem oil, isolate the plant, and repeat weekly for 3 weeks."},
}


# --- Turkish input aliases (so Turkish users can type in their own language) ---------------
ALIASES.update({
    "domates": "tomato", "yumurta": "egg", "soğan": "onion", "patates": "potato", "tavuk": "chicken",
    "pirinç": "rice", "pilav": "rice", "makarna": "pasta", "peynir": "cheese", "süt": "milk", "un": "flour",
    "ton balığı": "tuna", "ton": "tuna", "mercimek": "lentils", "havuç": "carrot", "salatalık": "cucumber",
    "marul": "lettuce", "bamya": "okra", "fasulye": "beans", "bakla": "beans", "sarımsak": "garlic",
    "ekmek": "bread", "yoğurt": "yogurt", "et": "beef", "kıyma": "beef", "dana eti": "beef",
    "ıspanak": "spinach", "biber": "pepper", "limon": "lemon", "patlıcan": "eggplant",
})
_TR_EXTRA = {
    "CLOTHES": {
        "t-shirt": ["tişört", "tisort"], "shirt": ["gömlek", "gomlek", "bluz"], "sweater": ["kazak"],
        "jeans": ["kot", "kot pantolon", "jean"], "trousers": ["pantolon"], "shorts": ["şort", "sort"],
        "skirt": ["etek"], "joggers": ["eşofman", "esofman", "tayt"], "dress": ["elbise"],
        "jacket": ["ceket"], "coat": ["mont", "kaban"], "raincoat": ["yağmurluk"], "cardigan": ["hırka"],
        "sneakers": ["spor ayakkabı", "spor ayakkabi", "sneaker"], "boots": ["bot", "çizme"],
        "sandals": ["sandalet", "terlik"], "formal shoes": ["klasik ayakkabı", "topuklu"],
    },
    "FOODS": {
        "chicken": ["tavuk"], "fish": ["balık", "balik"], "potatoes": ["patates"], "vegetables": ["sebze"],
        "cake": ["kek"], "bread": ["ekmek"], "lasagna": ["lazanya"],
        "roast": ["kuzu", "dana", "biftek", "kırmızı et", "kızartma"], "kofta": ["köfte", "kofte"],
        "cookies": ["kurabiye", "bisküvi"], "sambusa": ["samsa"],
    },
    "PLANTS": {
        "aloe vera": ["sarısabır"], "cactus": ["kaktüs", "kaktus"], "snake plant": ["paşa kılıcı", "yılan bitkisi"],
        "pothos": ["altın sarmaşık"], "peace lily": ["barış çiçeği"], "basil": ["fesleğen", "feslegen"],
        "mint": ["nane"], "tomato": ["domates"], "rose": ["gül"], "jasmine": ["yasemin"],
        "fern": ["eğrelti"], "ficus": ["kauçuk"], "spider plant": ["örümcek bitkisi"],
    },
}
for _table, _extra in (("CLOTHES", CLOTHES), ("FOODS", FOODS), ("PLANTS", PLANTS)):
    for _key, _words in _TR_EXTRA[_table].items():
        _extra[_key]["aliases"] += _words
for _name, _words in {"white": ["beyaz"], "black": ["siyah"], "grey": ["gri"], "beige": ["bej", "krem"],
                      "navy": ["lacivert"], "blue": ["mavi"], "red": ["kırmızı"], "green": ["yeşil"],
                      "yellow": ["sarı"], "brown": ["kahverengi"], "pink": ["pembe"], "purple": ["mor"],
                      "orange": ["turuncu"]}.items():
    COLOURS[_name] += _words
