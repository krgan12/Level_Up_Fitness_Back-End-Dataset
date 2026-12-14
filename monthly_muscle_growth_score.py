import requests
import pandas as pd

from flask import Flask, jsonify
from flask_cors import CORS
import datetime as date

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

import calendar

app = Flask(__name__)
CORS(app)

# Back-end API connection
api_url = "https://level-up-fitness-back-end-dataset.onrender.com/workout-history"

# Retrieve dataset
response = requests.get(api_url, timeout=30)

response.raise_for_status()

workout_data = response.json()

print("Dataset successfully retrieved!")

#print(workout_data)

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
        if pd.isna(workout_date):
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
df = df [
    (df["sets"] > 0) & (df["reps"] > 0)
]

print("\nProcessed Workout Dataset: ")
print(df.head())

print("\nTotal Workouts: ", len(df))


def calculate_monthly_features(df):

    monthly_results = []

    # Expanded muscle groups into individual records
    expanded_workouts = []

    for _, workout in df.iterrows():

        for muscle in workout["muscle_groups"]:

            expanded_workouts.append({
                "user_id": workout["user_id"],
                "username": workout["username"],
                "date": workout["date"],
                "exercise": workout["exercise"],
                "muscle": muscle,
                "sets": workout["sets"],
                "reps": workout["reps"],
            })

    Muscle_df = pd.DataFrame(expanded_workouts)

    # Process each user and month
    Muscle_df['month'] = (
        Muscle_df['date'].dt.to_period("M")
    )

    grouped = Muscle_df.groupby(
        ["user_id", "username", "month"]
    )

    for (user_id, username, month), user_month in grouped:

        days_in_month = calendar.monthrange(
            month.year,
            month.month
        )[1]

        total_weeks = days_in_month / 7

        for region, muscles in body_regions.items():

            region_workouts = user_month[
                user_month["muscle"].isin(muscles)
            ]

            if region_workouts.empty:
                continue

            # Unique training dates
            sessions = region_workouts[
                "date"
            ].dt.date.nunique()

            # Total sets
            total_sets = region_workouts["sets"].sum()

            # Average reps per set
            average_reps = region_workouts["reps"].mean()

            # Number of different weeks trained
            active_weeks = (
                region_workouts['date']
                    .dt.to_period("W")
                    .nunique()
            )

            # Average weekly training frequency
            weekly_frequency = sessions /total_weeks

            # Average weekly sets
            weekly_sets = total_sets / total_weeks

            monthly_results.append({
                
                "user_id": user_id,
                "username": username,
                "month": str(month),
                "region": region,
                "sessions": sessions,
                "total_sets": total_sets,
                "average_reps": average_reps,
                "weekly_frequency": weekly_frequency,
                "weekly_sets": weekly_sets,
                "active_weeks": active_weeks,
                "total_weeks": total_weeks,
            })
    
    return pd.DataFrame(monthly_results)

def calculate_progress(row):

    # 1. Training frequency
    # 2. Target: 2 sessions / week

    frequency_score = min(row["weekly_frequency"] / 2, 1)

    # 2. Sets completed 
    # Target: 12 sets / week

    sets_score = min(row["weekly_sets"] / 12, 1)

    # 3. Repetitions
    # Target range: 0-15 repetitions

    reps = row['average_reps']

    if 8 <= reps <= 15:
        reps_score = 1

    else:
        reps_score = max(0, 1 - min(abs(reps - 11.5) / 11.5, 1))

    # 4. Training consistency
    consistency_score = min(row['active_weeks'] / row['total_weeks'], 1)

    # Combine progress percentage
    progress = (frequency_score * 0.4 + sets_score * 0.35 + reps_score * 0.15 + consistency_score * 0.1) * 100

    return round(progress, 2)

# Calculate progress for each body region
monthly_df = calculate_monthly_features(df)

print("\nMonthly DataFrame Columns: ")
print(monthly_df.columns.tolist())

print("\nMonthly DataFrame Shape: ")
print(monthly_df.shape)

print("\nMonthly DataFrame Contents: ")
print(monthly_df.head())

monthly_df['progress_percentage'] = monthly_df.apply(calculate_progress, axis=1)

# print("\nMonthly Muscle Statistics: ")

print("\nMonthly Progress Percentages: ")

print(monthly_df)

print(monthly_df[
    [
        "username",
        "month",
        "region",
        "progress_percentage"
    ]
])

# Convert numerical values into normalized ML features
monthly_df['frequency_score'] = (
    monthly_df["weekly_frequency"] / 2
).clip(0, 1)

monthly_df['sets_score'] = (
    monthly_df['weekly_sets'] / 12
).clip(0, 1)

monthly_df['reps_score'] = monthly_df['average_reps'].apply(
    lambda reps: 1 if 8 <= 15 else max(
        0, 1 - min(abs(reps - 11.5) / 11.5, 1)
    )
)

monthly_df['consistency_score'] = (
    monthly_df['active_weeks'] / 
    monthly_df['total_weeks']
).clip(0, 1)

# Generate training labels from our scoring metrics
def classify_progress(score):

    if score < 40:
        return "Poor"

    elif score < 65:
        return "Moderate"

    elif score < 85:
        return "Good"

    else:
        return "Excellent"

monthly_df['progress_class'] = (
    monthly_df['progress_percentage'].apply(
        classify_progress
    )
)

# Select ML Features
Features = [
    'frequency_score',
    'sets_score',
    'reps_score',
    'consistency_score'
]

X = monthly_df[Features]

y = monthly_df["progress_class"]

# Initialize Random Forest
rf_classifier = RandomForestClassifier(
    n_estimators = 100,
    max_depth = 5,
    random_state = 42
)

# Determine whether we have enough data for a holdout evaluation

class_counts = y.value_counts()

number_of_classes = y.nunique()

test_size = max (1, int(len(monthly_df) * 0.25 + 0.5))

train_size = len(monthly_df) - test_size

can_evaluate = (
    
    len(monthly_df) >= 10 and
    
    class_counts.min() >= 2 and

    test_size >= number_of_classes and

    train_size >= number_of_classes

)

if can_evaluate:

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = 0.25, random_state = 42, stratify = y)

    # Train the model
    rf_classifier.fit(X_train, y_train)

    # Test model
    y_pred = rf_classifier.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)

    print("\nRandom Forest Model Evaluation")

    print(f"Accuracy: {accuracy:.2f}")

    print("\nClassification Report: \n",
          classification_report(
              y_test,
              y_pred,
              zero_division=0
          )
    )

else:
    print("\nInsufficient labelled examples for a reliable "
          "holdout evaluation."
    )

    print("Training the prototype using all available records.")

    rf_classifier.fit(X, y)

# Generate predictions for all monthly records

monthly_df['predicted_class'] = (
    rf_classifier.predict(X)
)

# Classification confidence
probabilities = rf_classifier.predict_proba(X)

monthly_df['confidence'] = (
    probabilities.max(axis=1) * 100
).round(2)

print("\nRandom Forest Predictions")

print(
    monthly_df[
        [
            "username",
            "month",
            "region",
            "progress_percentage",
            "predicted_class",
            "confidence"
        ]
    ]
)

print("\n===================================")
print("              LEVEL UP FITNESS ML")
print("              MONTHLY MUSCLE ANALYTICS")
print("=====================================")

for username in monthly_df['username'].unique():

    user_data = monthly_df[
        monthly_df['username'] == username
    ]

    print(f"\nUSER: {username}")

    for _, row in user_data.iterrows():

        print("\n--------------------------------")

        print(f"Month: {row['month']}")

        print(f"Body region: {row['region']}")

        print(f"Monthly Progress: "
              f"{row['progress_percentage']}%"
        )

        print(f"Classification: "
              f"{row['predicted_class']}"
        )

        print(
            f"Model Confidence: "
            f"{row['confidence']}%"
        )

        print(
            f"Training Sessions: "
            f"{row['sessions']}"
        )

        print(
            f"Total Sets: "
            f"{row['total_sets']}"
        )

        print(
            f"Average Reps: "
            f"{row['average_reps']:.1f}"
        )
print("\n=====================================")

# @app.route('/analytics', methods=['GET'])
# def get_analytics():
#     #pass
#     workout_records = []

#     for user in workout_data:
        
#         user_id = user.get("id")
#         username = user.get("user")

#         workouts = user.get("workouts", []) # Gets the user workouts AS A LIST

#         for workout in workouts:

#             exercise = workout.get("exercise")

#             # Get muscle groups from exercise mapping
#             muscle_groups = exercise_mapping.get(exercise, workout.get("muscle_group", []))

#             # Ensure muscle_groups is a list
#             if isinstance(muscle_groups, str):
#                 muscle_groups = [muscle_groups]

#             # Convert workout date
#             workout_date = pd.to_datetime(workout.get("date"), errors="coerce")

#             # Ignore invalid dates
#             if pd.isna(workout_date):
#                 continue

#             # Extract workout information
#             workout_records.append({

#                 "user_id": user_id,
#                 "username": username,

#                 "date": workout_date,
#                 "exercise": exercise,

#                 "muscle_groups": muscle_groups,

#                 "sets": pd.to_numeric(workout.get("sets"), errors="coerce"),

#                 "reps": pd.to_numeric(workout.get("reps"), errors="coerce"),

#                 "weight": pd.to_numeric(workout.get("weight"), errors="coerce")
#             })

#     # Convert into DataFrame
#     df = pd.DataFrame(workout_records)

#     # Remove records with invalid training information
#     df = df.dropna(subset=["sets", "reps"])

#     # Ensure positive values
#     df = df [
#         (df["sets"] > 0) & (df["reps"] > 0)
#     ]

#     print("\nProcessed Workout Dataset: ")
#     print(df.head())

#     print("\nTotal Workouts: ", len(df))


#     def calculate_monthly_features(df):

#         monthly_results = []

#         # Expanded muscle groups into individual records
#         expanded_workouts = []

#         for _, workout in df.iterrows():

#             for muscle in workout["muscle_groups"]:

#                 expanded_workouts.append({
#                     "user_id": workout["user_id"],
#                     "username": workout["username"],
#                     "date": workout["date"],
#                     "exercise": workout["exercise"],
#                     "muscle": muscle,
#                     "sets": workout["sets"],
#                     "reps": workout["reps"],
#                 })

#         Muscle_df = pd.DataFrame(expanded_workouts)

#         # Process each user and month
#         Muscle_df['month'] = (
#             Muscle_df['date'].dt.to_period("M")
#         )

#         grouped = Muscle_df.groupby(
#             ["user_id", "username", "month"]
#         )

#         for (user_id, username, month), user_month in grouped:

#             days_in_month = calendar.monthrange(
#                 month.year,
#                 month.month
#             )[1]

#             total_weeks = days_in_month / 7

#             for region, muscles in body_regions.items():

#                 region_workouts = user_month[
#                     user_month["muscle"].isin(muscles)
#                 ]

#                 if region_workouts.empty:
#                     continue

#                 # Unique training dates
#                 sessions = region_workouts[
#                     "date"
#                 ].dt.date.nunique()

#                 # Total sets
#                 total_sets = region_workouts["sets"].sum()

#                 # Average reps per set
#                 average_reps = region_workouts["reps"].mean()

#                 # Number of different weeks trained
#                 active_weeks = (
#                     region_workouts['date']
#                         .dt.to_period("W")
#                         .nunique()
#                 )

#                 # Average weekly training frequency
#                 weekly_frequency = sessions /total_weeks

#                 # Average weekly sets
#                 weekly_sets = total_sets / total_weeks

#                 monthly_results.append({
                    
#                     "user_id": user_id,
#                     "username": username,
#                     "month": str(month),
#                     "region": region,
#                     "sessions": sessions,
#                     "total_sets": total_sets,
#                     "average_reps": average_reps,
#                     "weekly_frequency": weekly_frequency,
#                     "weekly_sets": weekly_sets,
#                     "active_weeks": active_weeks,
#                     "total_weeks": total_weeks,
#                 })
        
#         return pd.DataFrame(monthly_results)

#     def calculate_progress(row):

#         # 1. Training frequency
#         # 2. Target: 2 sessions / week

#         frequency_score = min(row["weekly_frequency"] / 2, 1)

#         # 2. Sets completed 
#         # Target: 12 sets / week

#         sets_score = min(row["weekly_sets"] / 12, 1)

#         # 3. Repetitions
#         # Target range: 0-15 repetitions

#         reps = row['average_reps']

#         if 8 <= reps <= 15:
#             reps_score = 1

#         else:
#             reps_score = max(0, 1 - min(abs(reps - 11.5) / 11.5, 1))

#         # 4. Training consistency
#         consistency_score = min(row['active_weeks'] / row['total_weeks'], 1)

#         # Combine progress percentage
#         progress = (frequency_score * 0.4 + sets_score * 0.35 + reps_score * 0.15 + consistency_score * 0.1) * 100

#         return round(progress, 2)

#     # Calculate progress for each body region
#     monthly_df = calculate_monthly_features(df)

#     print("\nMonthly DataFrame Columns: ")
#     print(monthly_df.columns.tolist())

#     print("\nMonthly DataFrame Shape: ")
#     print(monthly_df.shape)

#     print("\nMonthly DataFrame Contents: ")
#     print(monthly_df.head())

#     monthly_df['progress_percentage'] = monthly_df.apply(calculate_progress, axis=1)

#     # print("\nMonthly Muscle Statistics: ")

#     print("\nMonthly Progress Percentages: ")

#     print(monthly_df)

#     print(monthly_df[
#         [
#             "username",
#             "month",
#             "region",
#             "progress_percentage"
#         ]
#     ])

#     # Convert numerical values into normalized ML features
#     monthly_df['frequency_score'] = (
#         monthly_df["weekly_frequency"] / 2
#     ).clip(0, 1)

#     monthly_df['sets_score'] = (
#         monthly_df['weekly_sets'] / 12
#     ).clip(0, 1)

#     monthly_df['reps_score'] = monthly_df['average_reps'].apply(
#         lambda reps: 1 if 8 <= 15 else max(
#             0, 1 - min(abs(reps - 11.5) / 11.5, 1)
#         )
#     )

#     monthly_df['consistency_score'] = (
#         monthly_df['active_weeks'] / 
#         monthly_df['total_weeks']
#     ).clip(0, 1)

#     # Generate training labels from our scoring metrics
#     def classify_progress(score):

#         if score < 40:
#             return "Poor"

#         elif score < 65:
#             return "Moderate"

#         elif score < 85:
#             return "Good"

#         else:
#             return "Excellent"

#     monthly_df['progress_class'] = (
#         monthly_df['progress_percentage'].apply(
#             classify_progress
#         )
#     )

#     # Select ML Features
#     Features = [
#         'frequency_score',
#         'sets_score',
#         'reps_score',
#         'consistency_score'
#     ]

#     X = monthly_df[Features]

#     y = monthly_df["progress_class"]

#     # Initialize Random Forest
#     rf_classifier = RandomForestClassifier(
#         n_estimators = 100,
#         max_depth = 5,
#         random_state = 42
#     )

#     # Determine whether we have enough data for a holdout evaluation

#     class_counts = y.value_counts()

#     number_of_classes = y.nunique()

#     test_size = max (1, int(len(monthly_df) * 0.25 + 0.5))

#     train_size = len(monthly_df) - test_size

#     can_evaluate = (
        
#         len(monthly_df) >= 10 and
        
#         class_counts.min() >= 2 and

#         test_size >= number_of_classes and

#         train_size >= number_of_classes

#     )

#     if can_evaluate:

#         X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = 0.25, random_state = 42, stratify = y)

#         # Train the model
#         rf_classifier.fit(X_train, y_train)

#         # Test model
#         y_pred = rf_classifier.predict(X_test)

#         accuracy = accuracy_score(y_test, y_pred)

#         print("\nRandom Forest Model Evaluation")

#         print(f"Accuracy: {accuracy:.2f}")

#         print("\nClassification Report: \n",
#             classification_report(
#                 y_test,
#                 y_pred,
#                 zero_division=0
#             )
#         )

#     else:
#         print("\nInsufficient labelled examples for a reliable "
#             "holdout evaluation."
#         )

#         print("Training the prototype using all available records.")

#         rf_classifier.fit(X, y)

#     # Generate predictions for all monthly records

#     monthly_df['predicted_class'] = (
#         rf_classifier.predict(X)
#     )

#     # Classification confidence
#     probabilities = rf_classifier.predict_proba(X)

#     monthly_df['confidence'] = (
#         probabilities.max(axis=1) * 100
#     ).round(2)

#     print("\nRandom Forest Predictions")

#     print(
#         monthly_df[
#             [
#                 "username",
#                 "month",
#                 "region",
#                 "progress_percentage",
#                 "predicted_class",
#                 "confidence"
#             ]
#         ]
#     )

#     print("\n===================================")
#     print("              LEVEL UP FITNESS ML")
#     print("              MONTHLY MUSCLE ANALYTICS")
#     print("=====================================")

#     for username in monthly_df['username'].unique():

#         user_data = monthly_df[
#             monthly_df['username'] == username
#         ]

#         print(f"\nUSER: {username}")

#         for _, row in user_data.iterrows():

#             print("\n--------------------------------")

#             print(f"Month: {row['month']}")

#             print(f"Body region: {row['region']}")

#             print(f"Monthly Progress: "
#                 f"{row['progress_percentage']}%"
#             )

#             print(f"Classification: "
#                 f"{row['predicted_class']}"
#             )

#             print(
#                 f"Model Confidence: "
#                 f"{row['confidence']}%"
#             )

#             print(
#                 f"Training Sessions: "
#                 f"{row['sessions']}"
#             )

#             print(
#                 f"Total Sets: "
#                 f"{row['total_sets']}"
#             )

#             print(
#                 f"Average Reps: "
#                 f"{row['average_reps']:.1f}"
#             )
#     print("\n=====================================")

#     results = monthly_df.to_dict(orient='records')

#     return jsonify({"analytics": results})

# if __name__ == '__main__':
#     app.run(debug=True)