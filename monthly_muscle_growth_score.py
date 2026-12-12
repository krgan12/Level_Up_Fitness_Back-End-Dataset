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

    workouts = user.get("workouts", []) # Gets the user workouts AS A LIST

    for workout in workouts:

        exercise = workout.get("exercise")

        # Get muscle groups from exercise mapping
        muscle_groups = exercise_mapping.get(exercise, workout.get("muscle_group", []))

        # Ensure muscle_groups is a list
        if isinstance(muscle_groups, str):
            muscle_groups = [muscle_groups]

        # Convert workout date
        workout_date = pd.to_datetime(workout.get("date"), errors="coerce")

        # Ignore invalid dates
        if pd.isna(workout_data):
            continue

        # Extract workout information
        workout_records.append({

            "user_id": user_id,
            "username": username,

            "date": workout_date,
            "exercise": exercise,

            "muscle_groups": muscle_groups,

            "sets": pd.to_numeric(workout.get("sets"), errors="coerce"),

            "reps": pd.to_numeric(workout.get("reps"), errors="coerce"),

            "weight": pd.to_numeric(workout.get("weight"), errors="coerce")
        })

# Convert into DataFrame
df = pd.DataFrame(workout_records)

# Remove records with invalid training information
df = df.dropna(subset=["sets", "reps"])

# Ensure positive values
df = df[(df["sets" > 0]) & (df["reps"] > 0)]

print("\nProcessed Workout Dataset: ")
print(df.head())

print("\nTotal Workouts: ", len(df))

