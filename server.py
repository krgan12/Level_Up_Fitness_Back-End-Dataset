from flask import Flask, jsonify
from flask_cors import CORS
import random
import datetime as date

current_time = date.datetime.now()
print(current_time)
current_date = date.date.today()
print(current_date.strftime("%B %d, %Y"))
print(current_date.strftime(f"%B %d, %Y at {current_time}"))

app = Flask(__name__)
CORS(app)

muscle_groups = ["Chest", "Back", "Shoulders", "Biceps", "Triceps", "Quadriceps", "Hamstrings" ,"Glutes", "Calves", "Core"]
equipment = ["Barbell", "Dumbell", "Cable", "Machine", "Bodyweight", "EZ Bar"]
# exercise = ["Back Squat", "Barbell Row", "Bench Press", "Biceps Curl", "Cable Crunch", "Cable Fly", "Deadlift", "Hammer Curl", "Incline Dumbell Press", "Lat Pulldown", "Laterial Raise", "Leg Curl", "Leg Press", "Overhead Press", "Plank", "Pull-Up", "Push-Up", "Romanian Deadlift", "Skull Crusher", "Standing Calf Raise", "Triceps Pushdown"]
exercises = {
    "Bench Press": {
        "muscle_groups": ["Chest", "Triceps", "Shoulders"],
        "equipment": "Barbell"
    },
    "Cable Fly": {
        "muscle_groups": ["Chest"],
        "equipment": "Cable"
    },
    "Incline Dumbbell Press": {
        "muscle_groups": ["Chest", "Shoulders"],
        "equipment": "Dumbbell"
    },
    "Push-Up": {
        "muscle_groups": ["Triceps"],
        "equipment": "Body weight"
    },
    "Barbell Row": {
        "muscle_groups": ["Back", "Biceps"],
        "equipment": "Barbell"
    },
    "Deadlift": {
        "muscle_groups": ["Back", "Hamstrings", "Glutes"],
        "equipment": ["Barbell"]
    },
    "Lat Pulldown" : {
        "muscle_groups": ["Back", "Biceps"],
        "equipment": ["Cable"]
    },
    "Pull-Up": {
        "muscle_groups": ["Back", "Biceps"],
        "equipment": ["Body weight"]
    },
    "Lateral Raise": {
        "muscle_groups": ["Shoulders"],
        "equipment": ["Dumbbell"]
    },
    "Overhead Press": {
        "muscle_groups": ["Shoulders", "Triceps"],
        "equipment": ["Barbell"]
    },
    "Biceps Curl": {
        "muscle_groups": ["Biceps"],
        "equipment": ["Dumbbell"]
    },
    "Hammer Curl": {
        "muscle_groups": ['Biceps'],
        "equipment": ["Dumbbell"]
    },
    "Skull Crusher": {
        "muscle_groups": ['Triceps'],
        "equipment": ["EZ Bar"]
    },
    "Triceps Pushdown": {
        "muscle_groups": ['Triceps'],
        "equipment": ['Cable']
    },
    "Back Squat": {
        "muscle_groups": ['Quadriceps', "Glutes"],
        "equipment": ['Barbell']
    },
    "Leg Press": {
        "muscle_groups": ['Quadriceps', "Glutes"],
        "equipment": ['Machine']
    },
    "Leg Curl": {
        "muscle_groups": ['Hamstrings'],
        "equipment": ['Machine']
    },
    "Romanian deadlift": {
        "muscle_groups": ['Hamstrings', "Glutes"],
        "equipment": ['Barbell']
    },
    "Standing Calf Raise": {
        'muscle_groups': ['Calves'],
        "equipment": ['Machine']
    },
    "Cable Crunch": {
        "muscle_groups": ['Core'],
        "equipment": ['Cable']
    },
    "Plank": {
        "muscle_groups": ['Core'],
        "equipment": ['Bodyweight']
    }

}
user = ["Keagan", "Farbod", "Mir", "Omer", "Rogerio", "Shalini"]

# Assigns User random ID
max_number = 10000000000000000000000000

#for i in range(0, len(user[0:-1])):
#for i in range(len(user)):
    #print(user[i])

id = random.randint(1, max_number)
#print(id)

ids = [
    random.randint(1, max_number),
    random.randint(1, max_number),
    random.randint(1, max_number),
    random.randint(1, max_number),
    random.randint(1, max_number),
    random.randint(1, max_number)
]
# for ids in ids:
#     print(ids)

for i in range(len(user)):
    globals()[f"variable{i}"] = user[i]

#for i in range(0, len(user[0:-1])):
    #print(id)

#for val in user:
    #print(val)
    
duration = random.randint(1, 60)
reps = random.randint(1, 20)
sets = random.randint(1, 20)

users_workout_history = []

def populate_dataset():

    #for i in range(len(user[0:-1])):
    for index in range(len(user)):

        selected_exercise = random.choice(list(exercises.keys()))

        selected_muscle_groups = exercises[selected_exercise]['muscle_groups']

        workout_quantity = random.randint(1, 100)
        
        workouts = []

        for i in range(workout_quantity): 
            select = random.choice(list(exercises.keys()))
            muscle_groups_entry = str(exercises[random.choice(list(exercises.keys()))]["muscle_groups"])
                    #muscle_groups_entry_formatted = muscle_groups_entry.strip("[],'")
            muscle_groups_entry_formatted = muscle_groups_entry.replace("'","").replace("[", "").replace("]","")#.replace(",","")
            
            #selected_equipment = exercises[selected_exercise]['equipment']
            
            equipment_entry = str(exercises[random.choice(list(exercises.keys()))]["equipment"])
            
            equipment_entry_formatted = equipment_entry.replace("'","").replace("[", "").replace("]","")#.replace(",","")

            #random_date = current_date - date.timedelta(days=random.randint(0, 365))
            
            random_hour = random.randint(0, 23)
            random_minute = random.randint(0, 59)

            random_time = date.time(random_hour, random_minute)

            # formatted_date = random_date.strftime("%B %d, %Y")
            # formatted_time = random_date.strftime("%I:%M %p")

            # formatted_date = random_date.strftime("%B %d, %Y")
            # formatted_time = random_date.strftime("%I:%M %p")

            start_date = date.date(2026, 11, 1)
            end_date = date.date(2026, 11, 30)

            date_difference = (end_date - start_date).days

            random_date = start_date + date.timedelta(days=random.randint(0, date_difference))

            formatted_date = random_date.strftime("%B %d, %Y")
            formatted_time = random_date.strftime("%I:%M %p")

            print(random_date.strftime("%B %d, Y"))

            current_time = date.datetime.now()

            current_time.strftime("%I:%M %p")
               
            workout = {
                "date": f"{formatted_date} at {formatted_time}", #current_date.strftime(f"%B %d, %Y at {current_time}"),
                "exercise": random.choice(list(exercises.keys())),
                "duration": f"{random.randint(1, 60)} mins",
                "muscle_group": muscle_groups_entry_formatted,
                "equipment": equipment_entry_formatted,
                "weight": f"{random.randint(1, 100)} kg",
                "sets": random.randint(1, 20),
                "reps": random.randint(1, 20),
            }

            workouts.append(workout)

        team_data = {
            "user": user[index],
            "id": ids[index],
            "workouts": workouts,
            #     {
            #         "date": current_date.strftime(f"%B %d, %Y at {current_time}"),
            #         #"exercise": random.choice(list(exercises.keys())), #random.choice(exercise), 
            #         "exercise": selected_exercise,
            #         "duration": f"{duration} mins",
            #         "muscle_group": muscle_groups_entry,#muscle_groups_entry_formatted,#"[]".strip(str(exercises[random.choice(list(exercises.keys()))]["muscle_groups"])), #random.choice(muscle_groups), # Need a check here to see what exercise is. For example, if the exercise is Bench Press, then the muscle groups would be: Chest, Triceps, and Shoulders. #selected_muscle_groups, #str(exercises[random.choice(list(exercises.keys()))]["muscle_groups"]), #random.choice(muscle_groups), # Need a check here to see what exercise is. For example, if the exercise is Bench Press, then the muscle groups would be: Chest, Triceps, and Shoulders.
            #         "equipment": equipment_entry_formatted, #", ".join(str(exercises[random.choice(list(exercises.keys()))]["equipment"])), #selected_equipment, #random.choice(equipment), # Need a check here to see what the exercise is. For example, if it's Triceps Pushdown, the equipment used should be cable, etc. TODO, map the Exercises to both muscle group and equipment.
            #         "weight": f"{random.randint(1,100)} kg",
            #         "sets": sets, #random.randint(1, 100),
            #         "reps": reps, #random.random
            #     }
            # ],
            "frequency": len(workouts)
        }
        print(len(team_data['workouts']))
      #  jsonified_data = team_data.json()
        users_workout_history.append(team_data)

    # print(users_workout_history)
    return users_workout_history

# Instead of calling populate_dataset() directly, create an endpoint: 
@app.route('/workout-history', methods=["GET"])
def get_workout_history():

    dataset = populate_dataset()

    return jsonify(dataset)

    #return populate_dataset()

# Dec 4, 2026 at 7:50 PM

if __name__ == "__main__":
    app.run(debug=True)