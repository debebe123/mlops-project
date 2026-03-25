from fastapi import FastAPI, HTTPException
from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List
from datetime import datetime
import json
import os

app = FastAPI(title="NutriTrack API", version="5.0")

if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

DATA_FILE = "nutrition_data.json"

# ─── NUTRIENT METADATA ────────────────────────────────────────────────────────

NUTRIENT_UNITS = {
    "VitaminA": "µg", "VitaminC": "mg", "VitaminD": "µg", "VitaminE": "mg", "VitaminK": "µg",
    "VitaminB6": "mg", "VitaminB12": "µg", "Biotin": "µg", "Folate": "µg", "Riboflavin": "mg",
    "Niacin": "mg", "Thiamine": "mg", "BVitamins": "mg",
    "Iron": "mg", "Zinc": "mg", "Copper": "mg", "Magnesium": "mg", "Calcium": "mg",
    "Potassium": "mg", "Selenium": "µg", "Manganese": "mg", "Phosphorus": "mg", "Iodine": "µg",
    "Omega3": "g", "Collagen": "g", "Glutamine": "g", "Probiotics": "M", "Curcumin": "mg",
    "Gingerol": "mg", "Quercetin": "mg", "Bromelain": "mg", "Papain": "mg", "Catalase": "U",
    "L-Dopa": "mg", "Tyrosine": "mg", "Sulforaphane": "mg", "Silymarin": "mg", "Catechins": "mg",
    "EGCG": "mg", "Anthocyanins": "mg", "Flavonoids": "mg", "Antioxidants": "ORAC", "Taurine": "mg",
    "MSM": "mg", "PABA": "mg", "Lutein": "mg", "BetaCarotene": "µg", "MonounsaturatedFats": "g",
    "Fiber": "g", "Caffeine": "mg", "Inulin": "g", "Choline": "mg", "Citrate": "mg",
    "AceticAcid": "mg", "Allicin": "mg", "Betaine": "mg", "CaprylicAcid": "mg", "Cynarin": "mg",
    "LTheanine": "mg", "Protein": "g", "Carbohydrates": "g", "Calories": "kcal", "Water": "g",
    "Silica": "mg", "Sodium": "mg", "ALA": "g", "Omega6": "g",
}

VITAMINS = ["VitaminA", "VitaminC", "VitaminD", "VitaminE", "VitaminK", "VitaminB6", "VitaminB12",
            "Biotin", "Folate", "Riboflavin", "Niacin", "Thiamine", "BVitamins"]
MINERALS = ["Iron", "Zinc", "Copper", "Magnesium", "Calcium", "Potassium", "Selenium", "Manganese",
            "Phosphorus", "Iodine", "Sodium"]

# ─── FOOD DATABASE ────────────────────────────────────────────────────────────

foods = [
    {"name": "Almond", "Protein": 21.1, "Iron": 3.7, "Zinc": 3.1, "Copper": 1.0, "Manganese": 2.3, "VitaminE": 25.6,
     "Magnesium": 268, "Calcium": 264, "Riboflavin": 1.1, "Niacin": 3.6},
    {"name": "Apple", "Protein": 0.3, "Iron": 0.1, "Zinc": 0.1, "VitaminC": 4.6, "Fiber": 2.4},
    {"name": "Apple Cider Vinegar", "AceticAcid": 5, "Potassium": 73},
    {"name": "Artichoke", "Cynarin": 100, "Fiber": 5.4, "Folate": 68, "VitaminK": 14, "Magnesium": 60},
    {"name": "Asparagus", "Fiber": 2.1, "Folate": 52, "VitaminK": 50, "VitaminA": 38, "Inulin": 15},
    {"name": "Avocado", "Protein": 2.0, "Iron": 0.6, "Zinc": 0.6, "Copper": 0.2, "VitaminC": 10, "VitaminE": 2.1,
     "Omega3": 0.1, "Potassium": 485, "MonounsaturatedFats": 10, "Fiber": 6.7, "VitaminK": 21, "Folate": 81},
    {"name": "Banana", "Protein": 1.1, "Iron": 0.3, "Zinc": 0.2, "Copper": 0.1, "Manganese": 0.3, "VitaminC": 8.7,
     "Potassium": 358, "VitaminB6": 0.4},
    {"name": "Beansprouts", "Protein": 3.0, "Iron": 0.9, "Zinc": 0.4, "VitaminC": 13.2, "Folate": 61, "VitaminK": 33.0,
     "Magnesium": 21, "Potassium": 149, "Fiber": 1.8, "Catalase": 60, "Antioxidants": 45},
    {"name": "Beef (lean)", "Protein": 26.0, "Iron": 2.6, "Zinc": 6.0, "VitaminB12": 2.5, "Selenium": 21.5,
     "Creatine": 4.5},
    {"name": "Beef Liver", "Choline": 420, "VitaminA": 6500, "Iron": 17.9, "Zinc": 4.0, "Selenium": 52},
    {"name": "Beetroot", "Betaine": 130, "Fiber": 2.8, "Folate": 109, "Potassium": 325, "Manganese": 0.3,
     "VitaminC": 4.9},
    {"name": "Bell Pepper", "Protein": 1.0, "Iron": 0.4, "Zinc": 0.3, "Copper": 0.1, "VitaminC": 128, "VitaminA": 157,
     "VitaminE": 1.6},
    {"name": "Black Beans", "Protein": 8.9, "Iron": 2.1, "Zinc": 1.1, "Fiber": 8.7, "Folate": 149},
    {"name": "Black Sesame Seeds", "Catalase": 80, "Copper": 4.1, "Zinc": 7.8, "Calcium": 975, "Iron": 14.6,
     "Antioxidants": 200},
    {"name": "Blackstrap Molasses", "Iron": 4.7, "Copper": 0.6, "Manganese": 1.5, "Calcium": 200, "Magnesium": 50},
    {"name": "Blueberry", "Protein": 0.7, "Iron": 0.3, "Zinc": 0.2, "Copper": 0.1, "Manganese": 0.3, "VitaminC": 9.7,
     "VitaminE": 0.6, "VitaminK": 19.3, "Anthocyanins": 120, "Antioxidants": 200, "Flavonoids": 150},
    {"name": "Bone Broth", "Collagen": 10, "Glycine": 3, "Proline": 2, "Glutamine": 1, "Calcium": 15, "Magnesium": 8},
    {"name": "Brazil Nuts", "Selenium": 1917, "Magnesium": 376, "Zinc": 4.1, "Copper": 1.7, "Manganese": 1.2,
     "Antioxidants": 250},
    {"name": "Broad Beans", "Protein": 7.6, "Iron": 1.5, "Zinc": 0.5, "VitaminC": 19.8, "Folate": 104, "VitaminK": 3.0,
     "Magnesium": 31, "Fiber": 5.4, "L-Dopa": 85, "Antioxidants": 60, "Tyrosine": 50},
    {"name": "Broccoli", "Protein": 2.8, "Iron": 0.7, "Zinc": 0.4, "VitaminA": 623, "VitaminC": 89, "VitaminE": 0.8,
     "VitaminK": 102, "Sulforaphane": 15, "Glutathione": 5, "Indole3Carbinol": 12, "Folate": 63, "Fiber": 2.6},
    {"name": "Brown Fava Beans (Dried)", "Protein": 25.8, "Iron": 4.5, "Zinc": 3.3, "Copper": 0.9, "Manganese": 1.3,
     "Folate": 290, "Magnesium": 125, "Potassium": 820, "Fiber": 16.5, "L-Dopa": 210, "Antioxidants": 160,
     "Tyrosine": 125, "Calcium": 105, "Selenium": 8.5, "Choline": 88.0, "Calories": 345},
    {"name": "Brussels Sprouts", "Protein": 3.4, "VitaminC": 85, "VitaminK": 177, "Fiber": 3.8, "Sulforaphane": 20,
     "Glutathione": 6, "Indole3Carbinol": 18},
    {"name": "Button Mushroom", "Protein": 3.1, "Iron": 0.5, "Zinc": 0.5, "Copper": 0.3, "VitaminC": 2.1,
     "VitaminD": 0.2, "Riboflavin": 0.4, "Niacin": 4.5},
    {"name": "Cabbage", "Glutamine": 0.3, "VitaminK": 76, "VitaminC": 36.6, "Fiber": 2.5, "Folate": 43},
    {"name": "Carrot", "Protein": 0.9, "Iron": 0.3, "Zinc": 0.3, "VitaminA": 835, "VitaminC": 5.9, "Potassium": 320},
    {"name": "Cashew", "Protein": 18.2, "Iron": 6.7, "Copper": 1.7, "Zinc": 5.8, "Manganese": 1.7, "VitaminE": 0.9,
     "Magnesium": 292, "Selenium": 19.9},
    {"name": "Celery", "Sodium": 80, "Potassium": 260, "VitaminK": 29.6, "Folate": 36, "Fiber": 1.6},
    {"name": "Cheese (Cheddar)", "Protein": 25.0, "Iron": 0.7, "Zinc": 3.1, "Calcium": 721, "VitaminB12": 1.1},
    {"name": "Chia Seeds", "Protein": 16.5, "Iron": 7.7, "Zinc": 4.6, "Copper": 0.9, "Manganese": 2.7, "Omega3": 17.8,
     "Fiber": 34.4, "Calcium": 631, "ALA": 17.8},
    {"name": "Chicken Breast", "Protein": 31.0, "Iron": 1.0, "Zinc": 1.0, "VitaminB6": 0.6, "VitaminB12": 0.3,
     "Selenium": 27.6, "Niacin": 12.5},
    {"name": "Chickpeas", "Protein": 8.9, "Iron": 2.9, "Zinc": 1.5, "Copper": 0.4, "Manganese": 1.0, "Fiber": 7.6,
     "Folate": 172, "Magnesium": 48},
    {"name": "Chicory Root", "Fiber": 47, "Inulin": 68, "Potassium": 420, "Manganese": 0.4},
    {"name": "Chlorella", "Catalase": 120, "Chlorophyll": 300, "Iron": 12.0, "Zinc": 0.7, "VitaminB12": 0.1,
     "Antioxidants": 250},
    {"name": "Clam (花甲)", "Protein": 13.0, "Iron": 20.0, "Zinc": 2.5, "Copper": 0.6, "VitaminB12": 98.0,
     "Selenium": 24.0, "Magnesium": 30.0, "Omega3": 0.2, "Taurine": 50.0, "Antioxidants": 80, "Calories": 74},
    {"name": "Coconut Oil", "CaprylicAcid": 700, "VitaminE": 0.1},
    {"name": "Coconut Water", "Potassium": 250, "Sodium": 105, "Magnesium": 25, "Calcium": 24},
    {"name": "Crab", "Protein": 19.4, "Iron": 0.8, "Zinc": 3.0, "Copper": 0.8, "Omega3": 0.6, "VitaminB12": 9.0,
     "Selenium": 37.0},
    {"name": "Cranberry", "VitaminC": 13.3, "Antioxidants": 90},
    {"name": "Cucumber", "Silica": 5.0, "VitaminK": 16.4, "Potassium": 147, "VitaminC": 2.8, "Fiber": 0.5},
    {"name": "Dandelion Greens", "VitaminK": 778, "VitaminA": 508, "Calcium": 187, "Iron": 3.1, "Inulin": 15,
     "Potassium": 397},
    {"name": "Dark Chocolate", "Flavonoids": 150, "Caffeine": 20, "Antioxidants": 200, "Magnesium": 228, "Iron": 11.9,
     "Fiber": 10.9, "Copper": 1.8, "Manganese": 1.9},
    {"name": "Egg (whole)", "Protein": 13.0, "Iron": 1.2, "Zinc": 1.0, "Copper": 0.06, "VitaminA": 140, "Biotin": 10,
     "Omega3": 0.05, "Selenium": 30.7, "VitaminB12": 0.9, "Riboflavin": 0.5, "Choline": 680, "VitaminD": 2.2,
     "VitaminE": 1.0, "Folate": 47},
    {"name": "Egg Yolk", "Choline": 680, "VitaminA": 140, "VitaminD": 2.2, "Biotin": 10},
    {"name": "Fava Beans", "Protein": 7.6, "Iron": 1.5, "Zinc": 0.5, "VitaminC": 19.8, "Folate": 104, "VitaminK": 3.0,
     "Magnesium": 31, "Fiber": 5.4, "L-Dopa": 85, "Antioxidants": 60, "Tyrosine": 50},
    {"name": "Flax Seeds", "Protein": 18.3, "Iron": 5.7, "Zinc": 4.3, "Copper": 1.2, "Manganese": 2.5, "Omega3": 22.8,
     "Fiber": 27.3, "ALA": 22.8},
    {"name": "Garlic", "Protein": 6.4, "Iron": 1.7, "Zinc": 1.2, "Copper": 0.3, "Manganese": 1.7, "VitaminC": 31,
     "Selenium": 14.2, "GarlicCompounds": 500, "Allicin": 5, "Glutathione": 8},
    {"name": "Gelatin", "Collagen": 85, "Glycine": 25, "Proline": 15},
    {"name": "Ginger", "Gingerol": 200, "Magnesium": 43, "Potassium": 415, "VitaminC": 5, "Manganese": 0.2},
    {"name": "Greek Yogurt", "Protein": 10.0, "Zinc": 0.5, "Calcium": 110, "VitaminB12": 0.8},
    {"name": "Green Tea", "Catechins": 120, "EGCG": 80, "Antioxidants": 150, "LTheanine": 8},
    {"name": "He Shou Wu - Traditional gray hair herb", "Catalase": 100, "Antioxidants": 180, "Zinc": 0.5, "Iron": 2.5},
    {"name": "Horsetail Herb", "Silica": 25.0, "Antioxidants": 50, "Flavonoids": 30},
    {"name": "折耳根 (Houttuynia Cordata)", "Protein": 2.1, "Iron": 2.5, "Zinc": 0.8, "VitaminC": 45.0, "VitaminA": 320,
     "VitaminK": 180, "Folate": 85, "Potassium": 380, "Magnesium": 45, "Calcium": 120, "Fiber": 3.2,
     "Antioxidants": 350, "Flavonoids": 120, "Calories": 35},
    {"name": "Jerusalem Artichoke", "Fiber": 17.5, "Iron": 5.5, "Potassium": 644, "Thiamine": 0.4, "Inulin": 16},
    {"name": "Kale", "Protein": 3.3, "Iron": 1.6, "Zinc": 0.4, "VitaminA": 241, "VitaminC": 120, "VitaminE": 1.5,
     "VitaminK": 817, "Sulforaphane": 12, "Glutathione": 8, "Indole3Carbinol": 10, "Lutein": 18, "BetaCarotene": 6,
     "Folate": 29, "Calcium": 254},
    {"name": "Kefir", "Probiotics": 150, "Calcium": 120, "Magnesium": 12, "VitaminB12": 0.5, "Biotin": 3},
    {"name": "Kimchi", "Probiotics": 95, "VitaminC": 22, "VitaminA": 81, "VitaminK": 44, "Fiber": 2.4, "Sodium": 670,
     "Potassium": 250},
    {"name": "Kiwi", "Protein": 1.1, "Iron": 0.3, "Zinc": 0.1, "VitaminC": 93, "VitaminE": 1.5, "Potassium": 312},
    {"name": "Lamb", "Protein": 25.0, "Iron": 1.8, "Zinc": 4.5, "VitaminB12": 2.7, "Selenium": 19.0},
    {"name": "Lemon", "VitaminC": 53, "Citrate": 50, "Potassium": 138},
    {"name": "Lentils", "Protein": 9.0, "Iron": 3.3, "Zinc": 1.3, "Copper": 0.3, "Manganese": 0.5, "Fiber": 7.9,
     "Folate": 181, "Potassium": 369},
    {"name": "Lion's Mane Mushroom", "NerveGrowthFactors": 100, "Antioxidants": 90, "BetaGlucans": 30},
    {"name": "Liver", "Copper": 12, "Iron": 17.9, "Zinc": 4.0, "Selenium": 52, "VitaminA": 6500, "VitaminB12": 70,
     "Folate": 253, "Choline": 420},
    {"name": "Mackerel", "Protein": 19.0, "Iron": 1.6, "Zinc": 1.0, "Omega3": 2.7, "VitaminD": 16.1, "Selenium": 44.1},
    {"name": "Mango", "VitaminC": 36.4, "VitaminA": 54, "Fiber": 1.6, "Potassium": 168},
    {"name": "Microgreens", "Catalase": 150, "Antioxidants": 300, "VitaminC": 80, "VitaminK": 200, "Folate": 85,
     "Zinc": 0.8, "Iron": 2.0},
    {"name": "Milk", "Protein": 3.4, "Zinc": 0.4, "Calcium": 125, "VitaminD": 1.0},
    {"name": "Milk Thistle", "Silymarin": 80, "Antioxidants": 100, "Flavonoids": 60},
    {"name": "Mung Bean Sprouts", "Catalase": 50, "Folate": 61, "Zinc": 0.4, "Antioxidants": 80, "VitaminC": 13.2,
     "Protein": 3.0},
    {"name": "Oats", "Protein": 16.9, "Iron": 4.7, "Zinc": 4.0, "Copper": 0.4, "Manganese": 4.9, "Fiber": 10.6,
     "Magnesium": 177, "Silica": 20.0},
    {"name": "Okra (Boiled or Steamed 秋葵)", "Protein": 1.9, "Iron": 0.6, "Zinc": 0.5, "VitaminB6": 0.2,
     "Selenium": 0.6, "Niacin": 0.8, "Calories": 33, "Fiber": 3.2, "Sodium": 7, "Calcium": 82, "VitaminK": 53.0,
     "VitaminC": 23.0, "Folate": 60.0, "Magnesium": 57, "Potassium": 299, "VitaminA": 36.0},
    {"name": "Olive Oil", "VitaminE": 14.4, "Omega3": 0.13, "Omega6": 9.8, "MonounsaturatedFats": 73,
     "Antioxidants": 30},
    {"name": "Onions", "Fiber": 1.7, "VitaminC": 7.4, "Folate": 19, "Potassium": 146, "Quercetin": 35, "Inulin": 10},
    {"name": "Orange", "Protein": 0.9, "Iron": 0.1, "VitaminC": 53.2, "Folate": 30, "Potassium": 181},
    {"name": "Oyster", "Protein": 9.0, "Iron": 7.0, "Zinc": 16.0, "Copper": 1.8, "Omega3": 0.6, "VitaminB12": 16.0,
     "Selenium": 77.0},
    {"name": "Oyster Mushroom", "Protein": 3.3, "Iron": 1.3, "Zinc": 0.8, "Copper": 0.2, "VitaminD": 0.7},
    {"name": "Papaya", "VitaminC": 60.9, "Folate": 37, "Fiber": 1.7, "Potassium": 182},
    {"name": "Parsley", "VitaminK": 1640, "VitaminC": 133, "Chlorophyll": 20},
    {"name": "Peanuts", "Protein": 25.8, "Niacin": 12.1, "Magnesium": 168, "VitaminE": 8.3, "Fiber": 8.5},
    {"name": "Pineapple", "VitaminC": 47.8, "Manganese": 0.9, "Fiber": 1.4, "Potassium": 109},
    {"name": "Pistachio", "Protein": 20.0, "Iron": 4.0, "Zinc": 2.2, "Copper": 1.3, "Manganese": 1.2, "VitaminE": 2.9,
     "Magnesium": 121, "VitaminB6": 1.7},
    {"name": "Pomegranate", "Protein": 1.7, "Iron": 0.3, "Zinc": 0.3, "Copper": 0.2, "VitaminC": 10.2,
     "Potassium": 236},
    {"name": "Pumpkin Seeds", "Protein": 30.2, "Iron": 8.8, "Zinc": 7.8, "Copper": 1.3, "Manganese": 2.0,
     "Magnesium": 592, "Potassium": 809},
    {"name": "Quinoa", "Protein": 4.4, "Iron": 1.5, "Zinc": 1.1, "Copper": 0.2, "Manganese": 0.6, "Magnesium": 64,
     "Potassium": 172},
    {"name": "Salmon", "Protein": 20.4, "Iron": 0.5, "Zinc": 0.6, "VitaminA": 50, "VitaminD": 10.9, "Omega3": 2.5,
     "Selenium": 36.5, "VitaminB12": 3.2, "VitaminB6": 0.6},
    {"name": "Sardine", "Protein": 25.0, "Iron": 2.9, "Zinc": 1.3, "Copper": 0.2, "VitaminD": 4.8, "Omega3": 1.5,
     "Calcium": 382, "Selenium": 52.7, "VitaminB12": 8.9},
    {"name": "Sauerkraut", "Probiotics": 100, "VitaminC": 15, "VitaminK": 13, "Fiber": 3, "Sodium": 661,
     "Potassium": 170},
    {"name": "Seaweed", "Iodine": 150, "Calcium": 168, "Iron": 2.8, "Magnesium": 121, "Fiber": 3.6},
    {"name": "Seaweed Combo (Kelp + Nori)", "Iodine": 200, "Tyrosine": 80, "Iron": 3.0, "Zinc": 1.5, "Copper": 0.4,
     "Calcium": 150, "Antioxidants": 300, "VitaminB12": 5.0},
    {"name": "Sesame Seeds", "Protein": 17.0, "Iron": 14.6, "Zinc": 7.8, "Copper": 4.1, "Manganese": 2.5,
     "Calcium": 975, "Magnesium": 351},
    {"name": "Shiitake Mushroom", "Protein": 3.3, "Iron": 1.3, "Zinc": 0.9, "Copper": 0.9, "VitaminD": 0.4,
     "Selenium": 5.7, "Riboflavin": 0.5, "Niacin": 5.0},
    {"name": "Shrimp", "Protein": 24.0, "Iron": 2.0, "Zinc": 1.3, "Copper": 0.3, "VitaminE": 2.3, "Omega3": 0.5,
     "Selenium": 49.5},
    {"name": "Spinach", "Protein": 2.9, "Iron": 2.7, "Zinc": 0.5, "Copper": 0.1, "Manganese": 0.9, "VitaminA": 469,
     "VitaminC": 28, "VitaminK": 483, "Folate": 194, "Lutein": 12, "BetaCarotene": 5, "Magnesium": 87, "VitaminE": 2.0},
    {"name": "Spirulina", "Catalase": 110, "Protein": 57.0, "Iron": 28.5, "Copper": 6.1, "Zinc": 2.0,
     "Antioxidants": 280},
    {"name": "Sprouted Peas", "Protein": 8.8, "Iron": 3.2, "Zinc": 1.5, "Copper": 0.3, "Manganese": 0.7,
     "VitaminC": 22.0, "VitaminK": 35, "Folate": 95, "VitaminB6": 0.2, "Thiamine": 0.4, "Riboflavin": 0.2,
     "Niacin": 2.5, "Magnesium": 55, "Potassium": 320, "Fiber": 5.8, "Catalase": 40, "Antioxidants": 180,
     "Calories": 105},
    {"name": "Strawberry", "Protein": 0.7, "Iron": 0.4, "Zinc": 0.1, "VitaminC": 59, "Folate": 24},
    {"name": "Sunflower Seeds", "Protein": 21.0, "Iron": 5.0, "Zinc": 5.0, "Copper": 1.8, "Manganese": 2.0,
     "VitaminE": 35.0, "Selenium": 53.0, "Magnesium": 325, "VitaminB6": 1.3},
    {"name": "Sweet Potato", "Protein": 1.6, "Iron": 0.6, "Zinc": 0.3, "Copper": 0.2, "VitaminA": 961, "VitaminC": 2.4,
     "Potassium": 337, "Fiber": 3.0},
    {"name": "Tofu_Braised (红烧豆腐)", "Protein": 11.0, "Iron": 2.2, "Zinc": 1.1, "VitaminB6": 0.09, "Selenium": 4.5,
     "Niacin": 0.9, "Calories": 170, "Fiber": 1.8, "Sodium": 700, "Calcium": 180},
    {"name": "Tofu_Mapo (麻婆豆腐)", "Protein": 12.0, "Iron": 2.5, "Zinc": 1.2, "Selenium": 5.0, "Niacin": 1.0,
     "Calories": 180, "Sodium": 800, "Calcium": 200},
    {"name": "Tofu_Pudding (豆腐花)", "Protein": 6.0, "Iron": 1.0, "Zinc": 0.6, "Selenium": 2.0, "Niacin": 0.4,
     "Calories": 80, "Calcium": 120},
    {"name": "Tofu_Skin Rolls (豆腐皮卷)", "Protein": 15.0, "Iron": 3.0, "Zinc": 1.5, "Selenium": 6.0, "Niacin": 1.2,
     "Calories": 200, "Calcium": 250},
    {"name": "Tomato", "Protein": 0.9, "Iron": 0.3, "Zinc": 0.2, "VitaminC": 14, "VitaminA": 42},
    {"name": "Tuna", "Protein": 29.0, "Iron": 1.3, "Zinc": 0.8, "VitaminD": 5.7, "Omega3": 1.0, "Selenium": 108.2},
    {"name": "Turkey", "Protein": 29.0, "Iron": 1.5, "Zinc": 2.5, "VitaminB6": 0.8, "Selenium": 29.0},
    {"name": "Turmeric+Black pepper", "Curcumin": 3, "Manganese": 1.9, "Iron": 26, "Potassium": 2080, "Fiber": 21,
     "Antioxidants": 150},
    {"name": "Walnuts", "Protein": 15.2, "Iron": 2.9, "Zinc": 3.1, "Copper": 1.6, "Manganese": 3.4, "VitaminE": 0.7,
     "Omega3": 9.1, "Magnesium": 158, "Antioxidants": 100, "ALA": 9.1},
    {"name": "Watermelon", "Water": 92, "VitaminC": 8.1, "Potassium": 112},
    {"name": "Wheatgrass", "Catalase": 130, "Chlorophyll": 400, "Iron": 2.1, "VitaminC": 13.3, "Antioxidants": 220},
    {"name": "Yogurt", "Probiotics": 100, "Calcium": 110, "Magnesium": 11, "Zinc": 0.5, "Protein": 3.5,
     "Potassium": 141},
]
foods.sort(key=lambda x: x["name"])

goals = {
    "Hair Health": {"Protein": 50, "Iron": 18, "Zinc": 11, "Copper": 0.9, "Manganese": 2.3, "VitaminA": 900,
                    "VitaminC": 90, "VitaminE": 15, "Biotin": 30, "Omega3": 1.6, "Selenium": 55, "Catalase": 30,
                    "Chlorophyll": 100},
    "Brain Health": {"Omega3": 2.0, "VitaminB12": 2.4, "VitaminB6": 1.3, "Folate": 400, "Iron": 16, "Zinc": 11,
                     "Magnesium": 400, "VitaminE": 15, "VitaminD": 15, "VitaminK": 120, "VitaminC": 90, "Choline": 500,
                     "Curcumin": 100, "Flavonoids": 500, "Antioxidants": 300, "MonounsaturatedFats": 50, "Fiber": 30,
                     "Selenium": 55, "Copper": 0.9, "Lutein": 10, "Anthocyanins": 100, "Sulforaphane": 10,
                     "L-Dopa": 50},
    "Gray Hair Prevention & Reversal": {"VitaminB12": 2.4, "Folate": 400, "Biotin": 30, "Copper": 0.9, "Iron": 18,
                                        "Zinc": 11, "VitaminD": 20, "VitaminE": 15, "Catalase": 50, "Antioxidants": 300,
                                        "Tyrosine": 500, "L-Dopa": 50},
    "Skin Health": {"Protein": 45, "VitaminC": 100, "VitaminE": 15, "Zinc": 10, "Copper": 1.0, "Omega3": 2.0,
                    "VitaminA": 900, "Selenium": 55},
    "Energy & Vitality": {"Protein": 55, "Iron": 16, "Zinc": 12, "VitaminB6": 1.3, "VitaminB12": 2.4, "Magnesium": 400,
                          "Potassium": 3500, "Copper": 0.9},
    "Immune Support": {"Protein": 50, "VitaminC": 120, "Zinc": 11, "VitaminA": 900, "VitaminE": 15, "Iron": 18,
                       "Selenium": 55, "VitaminD": 15},
    "Brain Function": {"Omega3": 2.0, "VitaminB12": 2.4, "VitaminB6": 1.3, "Folate": 400, "Iron": 16, "Zinc": 11,
                       "Magnesium": 400, "VitaminE": 15},
    "Muscle Growth": {"Protein": 80, "Zinc": 12, "Magnesium": 420, "Iron": 16, "Potassium": 3500, "Creatine": 5,
                      "VitaminD": 15},
    "Bone Health": {"Calcium": 1000, "VitaminD": 15, "Magnesium": 400, "VitaminK": 120, "Phosphorus": 700, "Zinc": 11,
                    "Copper": 0.9},
    "Heart Health": {"Omega3": 2.0, "Magnesium": 400, "Potassium": 3500, "Fiber": 30, "VitaminE": 15, "Copper": 0.9,
                     "Selenium": 55},
    "Feet Health": {"Zinc": 11, "VitaminA": 900, "VitaminE": 15, "Omega3": 1.6, "VitaminC": 90, "Iron": 18,
                    "Magnesium": 400, "Biotin": 30, "Collagen": 10, "Riboflavin": 1.3, "Niacin": 16, "Silica": 10},
    "Liver Health": {"VitaminC": 120, "Magnesium": 400, "Potassium": 3500, "Zinc": 12, "Selenium": 55, "BVitamins": 2.0,
                     "Choline": 500, "Glutathione": 50, "Sulforaphane": 10, "Betaine": 500, "Allicin": 5,
                     "Curcumin": 100, "AceticAcid": 5, "Silymarin": 50, "Inulin": 10, "Indole3Carbinol": 10,
                     "Cynarin": 50, "Catechins": 100, "EGCG": 50, "Iodine": 150},
    "Kidney Health": {"Magnesium": 400, "Potassium": 3500, "VitaminC": 90, "VitaminB6": 1.3, "Calcium": 1000,
                      "Citrate": 100, "Water": 2000, "Antioxidants": 100},
    "Gut Health - Basic Support": {"Magnesium": 400, "Zinc": 11, "Potassium": 3500, "Fiber": 30, "VitaminD": 15,
                                   "VitaminB12": 2.4},
    "Gut Health - Leaky Gut Repair": {"Zinc": 15, "VitaminA": 900, "VitaminD": 20, "Omega3": 2.0, "Glutamine": 5,
                                      "Collagen": 10},
    "Gut Health - SIBO/Candida": {"Zinc": 12, "VitaminD": 20, "Fiber": 25, "GarlicCompounds": 100, "CaprylicAcid": 500},
    "Gut Health - IBS Support": {"Magnesium": 400, "Fiber": 20, "VitaminD": 15, "Zinc": 11, "Potassium": 3000,
                                 "Gingerol": 100},
    "Gut Health - Stomach Acid Support": {"Zinc": 12, "Sodium": 1500, "Potassium": 3500, "VitaminB6": 1.3},
    "Gut Health - Full Spectrum Minerals": {"Magnesium": 420, "Zinc": 15, "Potassium": 3500, "Selenium": 55,
                                            "Copper": 0.9, "Manganese": 2.3, "Iron": 18, "Calcium": 1000},
    "Gut Health - Anti-Inflammatory": {"Omega3": 2.0, "VitaminC": 100, "VitaminE": 15, "Selenium": 55, "Zinc": 12,
                                       "Magnesium": 400, "Curcumin": 100, "Gingerol": 100},
    "Gut Health - Digestive Enzymes": {"Zinc": 11, "Magnesium": 350, "VitaminB6": 1.3, "Bromelain": 100, "Papain": 100},
}

MEAL_IDEAS = {
    "Hair Health": ["🥗 Salmon & Spinach Salad with pumpkin seeds", "🍳 2-egg omelet with avocado and sunflower seeds",
                    "🥜 Mixed nuts (walnuts, almonds, Brazil nuts)", "🍠 Baked sweet potato with Greek yogurt",
                    "🐟 Grilled salmon with steamed broccoli"],
    "Gray Hair Prevention & Reversal": ["🧠 Microgreen salad with sunflower seeds and broad beans",
                                        "🥑 Salmon with steamed broccoli and shiitake mushrooms",
                                        "🍳 Egg omelet with spinach and pumpkin seeds",
                                        "🌱 Dark chocolate and nut mix for copper and antioxidants"],
    "Brain Health": ["🧠 Salmon with steamed broccoli and walnuts", "🥑 Avocado toast with smoked salmon",
                     "🍳 2-egg omelet with spinach and turmeric", "🍓 Blueberry and walnut Greek yogurt parfait",
                     "🍫 Dark chocolate and mixed nuts"],
    "Skin Health": ["🥑 Avocado toast with sunflower seeds", "🍓 Berry smoothie with Greek yogurt and chia seeds",
                    "🥗 Bell pepper and carrot salad with olive oil", "🐟 Baked salmon with sweet potato"],
    "Liver Health": ["🥦 Steamed broccoli and Brussels sprouts with garlic", "🍋 Lemon water with apple cider vinegar",
                     "🥗 Kale salad with beets and olive oil", "🍵 Green tea with lemon"],
    "Feet Health": ["🥜 Pumpkin seed and almond mix", "🍠 Sweet potato and spinach sauté", "🥑 Avocado and egg salad",
                    "🐟 Salmon with steamed carrots"],
}
DEFAULT_MEALS = ["🥗 Mixed vegetable salad with nuts and seeds", "🍳 Protein-rich breakfast with eggs",
                 "🐟 Fatty fish with steamed vegetables", "🥜 Handful of mixed nuts and seeds"]


# ─── HELPERS ──────────────────────────────────────────────────────────────────

def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"daily_logs": []}


def save_data(data: dict):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def calc_totals(selected: list) -> dict:
    food_map = {f["name"].lower(): f for f in foods}
    totals: dict = {}
    for item in selected:
        food = food_map.get(item["name"].lower())
        if not food:
            continue
        grams = item["grams"]
        for nutrient, val in food.items():
            if nutrient != "name" and isinstance(val, (int, float)):
                totals[nutrient] = totals.get(nutrient, 0) + val * grams / 100
    return totals


def calc_completion(totals: dict, goal_data: dict) -> float:
    completed = sum(1 for n, t in goal_data.items() if t > 0 and totals.get(n, 0) >= t * 0.8)
    total = sum(1 for t in goal_data.values() if t > 0)
    return round((completed / total) * 100, 1) if total else 0.0


def top_foods_for(nutrient: str, limit: int = 4) -> list:
    valid = [f for f in foods if isinstance(f.get(nutrient, 0), (int, float)) and f.get(nutrient, 0) > 0]
    return sorted(valid, key=lambda x: x.get(nutrient, 0), reverse=True)[:limit]


# ─── PYDANTIC MODELS ──────────────────────────────────────────────────────────

class FoodItem(BaseModel):
    name: str
    grams: float


class CalculateRequest(BaseModel):
    goal: str
    foods: List[FoodItem]


# ─── API ROUTES ───────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    user_agent = request.headers.get("user-agent", "").lower()

    if "mobile" in user_agent:
        file_path = "templates/index_mobile_fixed.html"
    else:
        file_path = "templates/index.html"

    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/api/foods")
async def get_foods():
    """Return all food names for autocomplete."""
    return [f["name"] for f in foods]


@app.get("/api/goals")
async def get_goals():
    """Return all available health goals."""
    return list(goals.keys())


@app.post("/api/calculate")
async def calculate(body: CalculateRequest):
    """Calculate nutrient totals and goal progress for selected foods."""
    if not body.foods:
        raise HTTPException(status_code=400, detail="No foods selected")

    goal_data = goals.get(body.goal)
    if not goal_data:
        raise HTTPException(status_code=404, detail=f"Goal '{body.goal}' not found")

    selected = [{"name": f.name, "grams": f.grams} for f in body.foods]
    totals = calc_totals(selected)
    completion = calc_completion(totals, goal_data)

    breakdown = []
    for nutrient, target in goal_data.items():
        if target <= 0:
            continue
        current = totals.get(nutrient, 0)
        percent = min((current / target) * 100, 200) if target else 0
        unit = NUTRIENT_UNITS.get(nutrient, "")
        cat = "vitamin" if nutrient in VITAMINS else "mineral" if nutrient in MINERALS else "special"
        breakdown.append({
            "nutrient": nutrient,
            "current": round(current, 2),
            "target": target,
            "percent": round(percent, 1),
            "unit": unit,
            "category": cat,
            "status": "great" if percent >= 100 else "ok" if percent >= 60 else "low",
        })
    breakdown.sort(key=lambda x: x["percent"])

    suggestions = [
        {"nutrient": item["nutrient"], "foods": [f["name"] for f in top_foods_for(item["nutrient"])]}
        for item in breakdown if item["status"] == "low"
    ]

    # Persist daily log
    data = load_data()
    today = datetime.now().strftime("%Y-%m-%d")
    data["daily_logs"] = [l for l in data["daily_logs"] if not (l["date"] == today and l["goal"] == body.goal)]
    data["daily_logs"].append({
        "date": today,
        "goal": body.goal,
        "totals": {k: round(v, 2) for k, v in totals.items()},
        "completion": completion,
        "selected_foods": selected,
        "timestamp": datetime.now().isoformat(),
    })
    save_data(data)

    return {
        "completion": completion,
        "breakdown": breakdown,
        "suggestions": suggestions,
        "meal_ideas": MEAL_IDEAS.get(body.goal, DEFAULT_MEALS),
        "totals": {k: round(v, 2) for k, v in totals.items()},
    }


@app.get("/api/history")
async def get_history():
    """Return last 30 daily logs, newest first."""
    data = load_data()
    return sorted(data["daily_logs"], key=lambda x: x["date"], reverse=True)[:30]


@app.get("/api/food/{food_name}")
async def food_info(food_name: str):
    """Return full nutrient profile for a specific food."""
    food = next((f for f in foods if f["name"].lower() == food_name.lower()), None)
    if not food:
        raise HTTPException(status_code=404, detail="Food not found")
    return food
