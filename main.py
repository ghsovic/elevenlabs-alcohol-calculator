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
    "slivovica": 0.52, "gin": 0.40, "tequila": 0.38
}

ELIMINATION_RATE = 0.15

@app.get("/")
def read_root():
    return {"status": "Alcohol Calculator (Slovak Tykanie) is live!"}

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
        total_alcohol_grams += drink.volume_ml * drink.count * strength * 0.8

    # 2. Faktor podľa pohlavia a nastavenie jazykových premenných
    is_male = data.gender.lower() == "male"
    
    if is_male:
        r_factor = 0.68
        word_triezvy = "triezvy"
        word_mal = "mal"
    else:
        r_factor = 0.55
        word_triezvy = "triezva"
        word_mal = "mala"

    # 3. Výpočet počiatočného promile
    if data.weight_kg <= 0:
        return {"result": "Chyba: Váha musí byť viac ako 0."}
        
    bac_initial = total_alcohol_grams / (data.weight_kg * r_factor)
    
    # 4. Aktuálne promile po uplynutí času
    eliminated = ELIMINATION_RATE * data.time_elapsed_hours
    current_bac = max(0, bac_initial - eliminated)

    # 5. Výpočet času do vytriezvenia
    time_to_sober_hours = 0
    hours = 0
    minutes = 0

    if current_bac > 0:
        time_to_sober_hours = current_bac / ELIMINATION_RATE
        hours = int(time_to_sober_hours)
        minutes = int((time_to_sober_hours - hours) * 60)

    # 6. Zostavenie odpovede (Tykanie + Rod)
    result_text = f"Tvoja odhadovaná hladina alkoholu je {current_bac:.2f} promile."

    if current_bac > 0:
        # Info o čase
        time_str = ""
        if hours > 0:
            time_str = f"{hours} hodín a {minutes} minút"
        else:
            time_str = f"{minutes} minút"
            
        result_text += f" Úplne {word_triezvy} by si {word_mal} byť o {time_str}."

        # Varovanie
        if current_bac > 0.3:
            result_text += " Prosím ťa, určite teraz nesadaj za volant."
        elif current_bac > 0:
             result_text += " Radšej ešte nešoféruj."
             
    else:
        result_text += f" Už by si {word_mal} byť {word_triezvy}."
    
    return {
        "result": result_text,
        "bac": current_bac
    }
