import os

from dotenv import load_dotenv
from flask_migrate import Migrate

from flask import Flask
from flask_restful import Api

from models import db, bcrypt
from resources import (
    CheckSessionResource,
    ExerciseListResource,
    ExerciseResource,
    LoginResource,
    LogoutResource,
    SignupResource,
    WorkoutExerciseLinkResource,
    WorkoutListResource,
    WorkoutResource,
)


def create_app():
    load_dotenv()

    app = Flask(__name__)
    migrate = Migrate(app=app, db=db)

    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///app.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

    db.init_app(app)
    bcrypt.init_app(app)

    api = Api(app)
    api.add_resource(SignupResource, "/signup")
    api.add_resource(LoginResource, "/login")
    api.add_resource(CheckSessionResource, "/check_session")
    api.add_resource(LogoutResource, "/logout")
    api.add_resource(ExerciseListResource, "/exercises")
    api.add_resource(ExerciseResource, "/exercises/<int:exercise_id>")
    api.add_resource(WorkoutListResource, "/workouts")
    api.add_resource(WorkoutResource, "/workouts/<int:workout_id>")
    api.add_resource(
        WorkoutExerciseLinkResource,
        "/workouts/<int:workout_id>/exercises/<int:exercise_id>",
    )

    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(port=5555, debug=True)
