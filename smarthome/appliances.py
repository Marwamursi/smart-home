"""Catalogue of supported appliances and their types (the user chooses from these)."""
from . import engines, knowledge as K, vision
from .base import Appliance, register

MAX_ITEMS = 40  # per list; outfits are compared in every combination, so the list must stay short


def _split(text):
    """'egg, tomato' / 'بيض، طماطم' -> list of names."""
    return [x.strip() for x in text.replace("،", ",").split(",") if x.strip()][:MAX_ITEMS]


def _number(text):
    """float() that also accepts a decimal comma: '28,5'."""
    return float(text.replace(",", ".").replace("٫", "."))


@register
class Washer(Appliance):
    id = "washer"
    name = "Washing machine"
    types = {
        "arcelik_dial": "Arçelik / Beko front-load with dials (Pamuklu, Sentetik, Narin, Yünlü)",
        "bosch_siemens": "Bosch / Siemens front-load",
        "samsung": "Samsung front-load",
        "lg": "LG front-load",
        "whirlpool_electrolux": "Whirlpool / Electrolux / Indesit front-load",
        "front_load": "Front-load (generic)",
        "top_load_agitator": "Top-load (agitator)",
        "top_load_impeller": "Top-load (impeller / no agitator)",
        "twin_tub": "Semi-automatic (twin tub)",
        "washer_dryer": "Washer-dryer combo",
    }
    fields = [
        {"name": "fabric", "label": "Main fabric",
         "options": [[k, v["label"]] for k, v in K.FABRICS.items()]},
        {"name": "dirtiness", "label": "How dirty?",
         "options": [["light", "Lightly worn"], ["normal", "Normal"], ["heavy", "Heavily soiled"]]},
    ]

    def analyze(self, device_type, data, image=None):
        fabric = data.get("fabric", "cotton")
        dirtiness = data.get("dirtiness", "normal")
        if fabric not in K.FABRICS or dirtiness not in ("light", "normal", "heavy"):
            return {"status": "error", "message": "invalid fabric or dirtiness"}
        if image:
            try:
                shares, ignored = vision.analyse_laundry(image)
            except ValueError as e:
                return {"status": "error", "message": str(e)}
        else:
            return {"status": "error", "message": "Please upload a photo of the clothes."}
        result = engines.plan_laundry(device_type, shares, fabric, dirtiness)
        result["detected_colours"] = shares
        if ignored:
            result["notes"].insert(0, "The light surface around the clothes was not counted.")
        return result


@register
class Fridge(Appliance):
    id = "fridge"
    name = "Refrigerator"
    types = {
        "single_door": "Single door",
        "top_freezer": "Double door (top freezer)",
        "bottom_freezer": "Double door (bottom freezer)",
        "side_by_side": "Side-by-side",
        "french_door": "French door",
        "mini": "Mini fridge",
    }
    fields = [{"name": "ingredients", "label": "Ingredients (comma separated, optional if you upload a photo)",
               "type": "text"}]

    def analyze(self, device_type, data, image=None):
        typed = _split(data.get("ingredients", ""))
        detected, note = [], None
        if image:
            try:
                detected = vision.detect_ingredients(image)
            except vision.VisionUnavailable as e:
                note = f"Could not read the photo automatically ({e}) Using the typed ingredients only."
            except ValueError as e:
                return {"status": "error", "message": str(e)}
        if not typed and not detected:
            return {"status": "error", "message": note or "Upload a photo or type your ingredients."}
        result = engines.suggest_recipes(device_type, typed + detected)
        result["detected_from_photo"] = detected
        if note:
            result["notes"].insert(0, note)
        return result


@register
class Oven(Appliance):
    id = "oven"
    name = "Oven"
    types = {
        "arcelik_oven": "Arçelik / Beko / Vestel oven",
        "bosch_oven": "Bosch / Siemens oven",
        "samsung_oven": "Samsung oven",
        "steam_oven": "Steam / combi-steam oven",
        "conventional": "Conventional (top + bottom heat, generic)",
        "fan": "Fan / convection",
        "gas": "Gas oven",
        "microwave_combo": "Microwave combo",
        "air_fryer": "Air-fryer oven",
        "toaster": "Toaster oven",
    }
    fields = [
        {"name": "food", "label": "What are you cooking? (comma separated, optional if you upload a photo)", "type": "text"},
        {"name": "weight_kg", "label": "Weight in kg (optional, for meat and chicken)", "type": "text"},
    ]

    def analyze(self, device_type, data, image=None):
        foods = _split(data.get("food", ""))
        weight = None
        if data.get("weight_kg", "").strip():
            try:
                weight = _number(data["weight_kg"])
                if not 0.1 <= weight <= 15:
                    raise ValueError
            except ValueError:
                return {"status": "error", "message": "Weight must be a number of kg between 0.1 and 15."}
        note = None
        if image:
            try:
                foods += vision.detect_foods(image)
            except vision.VisionUnavailable as e:
                note = f"Could not read the photo automatically ({e}) Using the typed food only."
            except ValueError as e:
                return {"status": "error", "message": str(e)}
        if not foods:
            return {"status": "error", "message": note or "Type what you are cooking or upload a photo."}
        result = engines.plan_oven(device_type, foods, weight)
        if note and result.get("status") == "ok":
            result["notes"].insert(0, note)
        return result


@register
class Wardrobe(Appliance):
    id = "wardrobe"
    name = "Wardrobe"
    types = {"daily": "Daily outfit", "formal": "Formal / events", "sport": "Sport"}
    fields = [
        {"name": "items", "label": "Your clothes (comma separated, e.g. white shirt, black jeans, sneakers)", "type": "text"},
        {"name": "temp_c", "label": "Temperature in °C", "type": "text"},
        {"name": "rain", "label": "Rain?", "options": [["no", "No"], ["yes", "Yes"]]},
    ]

    def analyze(self, device_type, data, image=None):
        items = _split(data.get("items", ""))
        try:
            temp = _number(data.get("temp_c", "").strip() or "25")
            if not -30 <= temp <= 50:  # also rejects nan
                raise ValueError
        except ValueError:
            return {"status": "error", "message": "Temperature must be a number between -30 and 50 °C."}
        note = None
        if image:
            try:
                items = (items + vision.detect_clothes(image))[:MAX_ITEMS]
            except vision.VisionUnavailable as e:
                note = f"Could not read the photo automatically ({e}) Using the typed clothes only."
            except ValueError as e:
                return {"status": "error", "message": str(e)}
        if not items:
            return {"status": "error", "message": note or "Type your clothes or upload a photo."}
        result = engines.plan_outfit(items, temp, data.get("rain") == "yes", device_type)
        if note:
            result.setdefault("warnings", []).insert(0, note)
        return result


@register
class Plants(Appliance):
    id = "plants"
    name = "Plants"
    types = {"indoor": "Indoor", "outdoor": "Outdoor / garden", "succulent": "Succulent / cactus"}
    fields = [
        {"name": "species", "label": "Plant name (optional if you upload a photo)", "type": "text"},
        {"name": "soil", "label": "Soil right now (touch it)", "options": [["dry", "Dry"], ["moist", "Slightly moist"], ["wet", "Wet"]]},
        {"name": "symptom", "label": "Any problem?", "options": [
            ["none", "None"], ["yellow_leaves", "Yellow leaves"], ["brown_tips", "Brown tips"],
            ["drooping", "Drooping / wilting"], ["spots", "Spots on leaves"], ["pests", "Insects / pests"]]},
    ]

    def analyze(self, device_type, data, image=None):
        species, symptom, note = data.get("species", "").strip(), data.get("symptom", "none"), None
        soil = data.get("soil", "moist")
        if soil not in ("dry", "moist", "wet") or symptom not in ("none", *K.SYMPTOM_ADVICE):
            return {"status": "error", "message": "invalid soil or symptom"}
        if image:
            try:
                seen_species, seen_symptom = vision.detect_plant(image)
                species = species or seen_species
                if symptom == "none" and seen_symptom in K.SYMPTOM_ADVICE:
                    symptom = seen_symptom
            except vision.VisionUnavailable as e:
                note = f"Could not read the photo automatically ({e})"
            except ValueError as e:
                return {"status": "error", "message": str(e)}
        result = engines.plan_plant(device_type, species, soil, symptom)
        if note:
            result["notes"].insert(0, note)
        return result
