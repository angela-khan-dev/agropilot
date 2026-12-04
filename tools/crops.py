import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "crops.json")

with open(DATA_PATH, encoding="utf-8") as f:
    CROPS = json.load(f)

ALIASES = {
    "gandum": "wheat", "gehun": "wheat", "gehoon": "wheat",
    "chawal": "rice", "dhan": "rice", "paddy": "rice",
    "kapas": "cotton", "narma": "cotton",
    "ganna": "sugarcane", "sugar cane": "sugarcane",
    "makai": "maize", "corn": "maize",
}

def get_crop_info(crop_name: str) -> dict:
    """Get farming knowledge about a crop: sowing time, water needs, common
    diseases with symptoms and treatment, plus general spraying and irrigation
    rules. Supported crops: wheat, rice, cotton, sugarcane, maize.
    Use this before giving any advice about a crop or its disease.

    Args:
        crop_name: Name of the crop, e.g. "wheat", "gehun", "kapas".
    """
    name = crop_name.strip().lower()
    name = ALIASES.get(name, name)

    if name not in CROPS or name == "general_rules":
        available = [k for k in CROPS if k != "general_rules"]
        return {"error": f"Crop '{crop_name}' not in database", "available_crops": available}

    return {"crop": CROPS[name], "general_rules": CROPS["general_rules"]}