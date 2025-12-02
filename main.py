import os
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI()

# --- Dátové modely ---
class Drink(BaseModel):
    type: str
    volume_ml: float
    count: float

class BACRequest(BaseModel):
    gender: str
    weight_kg: float
    drinks: List[Drink]
    time_elapsed_hours: float

# --- Konštanty ---
ALCOHOL_CONTENT = {
    "pivo": 0.05, "beer": 0.05,
    "víno": 0.12, "wine": 0.12,
    "tvrdé": 0.40, "vodka": 0.40, "whiskey": 0.40, "rum": 0.40, "borovička": 0.40,
    "slivovica": 0.52, "domáca": 0.52
}

@app.get("/")
def read_root():
    return {"status": "Alcohol Calculator is live on Render!"}

@app.post("/calculate_bac")
async def calculate_bac(data: BACRequest):
    # 1. Výpočet gramov alkoholu
    total_alcohol_grams = 0
    for drink in data.drinks:
        strength = 0.05 # Default
        for key, val in ALCOHOL_CONTENT.items():
            if key in drink.type.lower():
                strength = val
                break
        # Vzorec: Objem * Počet * Sila * 0.8
        total_alcohol_grams += drink.volume_ml * drink.count * strength * 0.8

    # 2. Faktor podľa pohlavia
    r_factor = 0.68 if data.gender.lower() == "male" else 0.55

    # 3. Výpočet promile
    if data.weight_kg <= 0:
        return {"result": "Chyba: Váha musí byť viac ako 0."}
        
    bac_initial = total_alcohol_grams / (data.weight_kg * r_factor)
    
    # 4. Odbúravanie (0.15 za hodinu)
    eliminated = 0.15 * data.time_elapsed_hours
    current_bac = max(0, bac_initial - eliminated) # Nesmie byť záporné

    # 5. Odpoveď pre agenta
    result_text = f"Odhadovaná hladina alkoholu je {current_bac:.2f} promile."
    if current_bac > 0.5:
        result_text += " Prosím, nesadajte za volant."
    
    return {"result": result_text}
