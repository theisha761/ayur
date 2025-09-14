from fastapi import FastAPI
from pydantic import BaseModel
import json

app = FastAPI()
with open("food.json", "r", encoding="utf-8") as f:
    foods_db = json.load(f)

class FoodInput(BaseModel):
    foods: str

def find_food(name):
    for food in foods_db:
        if name.lower() == food["name"].lower() or name.lower() in [s.lower() for s in food.get("synonyms", [])]:
            return food
    return None

def check_combo(mapped_foods):
    for food in mapped_foods:
        if "incompatible_with" in food:
            for other in mapped_foods:
                if other["name"].lower() in [x.lower() for x in food.get("incompatible_with", [])]:
                    return {
                        "zone": "red",
                        "message": f"{food['name']} is incompatible with {other['name']}.",
                        "suggestions": food.get("suggestions", [])
                    }
    
    return {
        "zone": "green",
        "message": "Combo looks Ayurveda-approved!",
        "suggestions": []
    }


@app.post("/check_thali")
def check_thali(input_data: FoodInput):
    foods = [f.strip() for f in input_data.foods.split(",")]
    mapped_foods = [find_food(f) for f in foods if find_food(f)]
    
    if not mapped_foods:
        return {
            "zone": "unknown",
            "message": "No valid foods found in input.",
            "suggestions": []
        }
    
    return check_combo(mapped_foods)
