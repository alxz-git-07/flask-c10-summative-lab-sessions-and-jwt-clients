from datetime import datetime, timedelta, timezone

from app import app, db
from models import Exercise, User, Workout, WorkoutExercises


def seed_data():
    with app.app_context():
        db.drop_all()
        db.create_all()

        exercise_names = [
            ("Squats", "Legs", True),
            ("Push-ups", "Upper Body", True),
            ("Lunges", "Legs", False),
            ("Deadlifts", "Back", True),
            ("Planks", "Core", False),
            ("Burpees", "Cardio", True),
            ("Rows", "Back", True),
            ("Shoulder Press", "Shoulders", True),
            ("Bicycle Crunches", "Core", False),
            ("Jump Rope", "Cardio", False),
        ]

        exercises = [
            Exercise(name=name, category=category, equipment_needed=equipment_needed)
            for name, category, equipment_needed in exercise_names
        ]
        db.session.add_all(exercises)
        db.session.flush()

        workouts = []
        for index, exercise in enumerate(exercises):
            workout = Workout(
                date=datetime.now(timezone.utc) - timedelta(days=index),
                duration=30 + (index * 5),
                notes=f"Sample workout {index + 1}: focused on {exercise.category.lower()}.",
            )
            workout.workout_exercises.append(
                WorkoutExercises(
                    exercise=exercise,
                    sets=3 + (index % 3),
                    reps=10 + (index % 5),
                    duration_seconds=45 + (index * 10),
                )
            )
            workouts.append(workout)

        db.session.add_all(workouts)
        db.session.flush()

        users = []
        for username, password in [("alex", "password123"), ("sam", "password123")]:
            user = User(username=username)
            user.set_password(password)
            users.append(user)

        db.session.add_all(users)
        db.session.flush()

        users[0].workouts.extend(workouts[:5])
        users[1].workouts.extend(workouts[5:])

        db.session.commit()


if __name__ == "__main__":
    seed_data()
