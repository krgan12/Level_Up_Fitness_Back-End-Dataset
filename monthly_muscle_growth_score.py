import requests
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# Back-end API connection
api_url = "https://level-up-fitness-back-end-dataset.onrender.com/workout-history"

# Retrieve dataset
response = requests.get(api_url, timeout=30)

response.raise_for_status()

workout_data = response.json()

print("Dataset successfully retrieved!")

print(workout_data)

# Mapping the exercises to the muscle groups
exercise_mapping = {
    
    # Chest
    "Bench Press": ["Chest", "Triceps", "Shoulders"],
    "Cable Fly": ["Chest"],
    "Incline Dumbbell Press": ["Chest", "Shoulders"],
    "Push-Up": ["Triceps"],

    # Back
    "Barbell Row": ["Back", "Biceps"],
    "Deadlift": ["Back", "Hamstrings", "Glutes"],
    "Lat Pulldown": ["Back", "Biceps"],
    "Pull-Up": ["Back", "Biceps"],

    # Shoulders
    "Lateral Raise": ["Shoulders"],
    "Overhead Press": ["Shoulders", "Triceps"],

    # Biceps
    "Biceps Curl": ["Biceps"],
    "Hammer Curl": ["Biceps"],

    # Triceps
    "Skull Crusher": ["Triceps"],
    "Triceps pushdown": ["Triceps"],

    # Lower body
    "Back squat": ["Quadriceps", "Glutes"],
    "Leg Press": ["Quadriceps", "Glutes"],
    "Leg Curl": ["Hamstrings"],
    "Romanian deadlift": ["Hamstrings", "Glutes"],
    "Standing Calf Raise": ["Calves"],

    # Core
    "Cable Crunch": ["Core"],
    "Plank": ["Core"]
}

# 4 body regions
body_regions = {

    "Upper Body": [
        "Back",
        "Shoulders",
        "Biceps",
        "Triceps"
    ],
    "Chest": [
        "Chest",
    ],
    "Midsection": [
        "Core"
    ],
    "Lower Body": [
        "Quadriceps",
        "Glutes",
        "Hamstrings",
        "Calves"
    ]

}

workout_records = []

for user in workout_data:
    
    user_id = user.get("id")
    username = user.get("user")

    