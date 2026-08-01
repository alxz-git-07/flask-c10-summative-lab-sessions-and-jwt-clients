from flask import request, session
from flask_restful import Resource
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import Exercise, User, Workout, WorkoutExercises, db
from schemas import ExerciseSchema, UserSchema, WorkoutExerciseSchema, WorkoutSchema

exercise_schema = ExerciseSchema()
user_schema = UserSchema()
exercise_list_schema = ExerciseSchema(many=True)
exercise_detail_schema = ExerciseSchema()
workout_schema = WorkoutSchema()
workout_list_schema = WorkoutSchema(many=True)
workout_detail_schema = WorkoutSchema()
workout_exercise_schema = WorkoutExerciseSchema()


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return db.session.get(User, user_id)


def require_authenticated_user():
    user = get_current_user()
    if not user:
        return None, {"error": "Authentication required"}, 401
    return user, None, None


def get_workout_for_user(current_user, workout_id):
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return None, {"message": "Workout not found"}, 404
    if current_user not in workout.users:
        return None, {"error": "Not authorized"}, 403
    return workout, None, None


class SignupResource(Resource):
    def post(self):
        payload = request.get_json(silent=True) or {}
        username = (payload.get("username") or "").strip()
        password = payload.get("password") or ""
        password_confirmation = payload.get("password_confirmation") or ""

        if not username or not password:
            return {"error": "Username and password are required"}, 400
        if password != password_confirmation:
            return {"error": "Passwords do not match"}, 400
        if User.query.filter_by(username=username).first():
            return {"error": "Username already exists"}, 400

        user = User(username=username)
        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"error": "Could not create user"}, 400
        except ValueError as exc:
            db.session.rollback()
            return {"error": str(exc)}, 400

        session["user_id"] = user.id
        return user.to_dict(), 201


class LoginResource(Resource):
    def post(self):
        payload = request.get_json(silent=True) or {}
        username = (payload.get("username") or "").strip()
        password = payload.get("password") or ""

        if not username or not password:
            return {"error": "Username and password are required"}, 400

        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            return {"error": "Invalid username or password"}, 401
        

        session["user_id"] = user.id
        return user.to_dict(), 200


class CheckSessionResource(Resource):
    def get(self):
        user_id = session.get("user_id")
        if not user_id:
            return {}, 200

        user = User.query.get(user_id)
        if not user:
            session.clear()
            return {}, 200

        return user.to_dict(), 200


class LogoutResource(Resource):
    def delete(self):
        session.clear()
        return {}, 200


class ExerciseListResource(Resource):
    def get(self):
        _, error, status = require_authenticated_user()
        if error:
            return error, status

        exercises = Exercise.query.order_by(Exercise.id).all()
        return exercise_list_schema.dump(exercises), 200

    def post(self):
        user, error, status = require_authenticated_user()
        if error:
            return error, status

        try:
            payload = exercise_schema.load(request.get_json(silent=True) or {})
        except ValidationError as exc:
            return {"errors": exc.messages}, 400

        exercise = Exercise(**payload)
        try:
            db.session.add(exercise)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"message": "Could not create exercise"}, 400
        except ValueError as exc:
            db.session.rollback()
            return {"message": str(exc)}, 400

        return exercise_schema.dump(exercise), 201


class ExerciseResource(Resource):
    def get(self, exercise_id):
        _, error, status = require_authenticated_user()
        if error:
            return error, status

        exercise = Exercise.query.get_or_404(exercise_id)
        return exercise_schema.dump(exercise), 200

    def patch(self, exercise_id):
        _, error, status = require_authenticated_user()
        if error:
            return error, status

        exercise = Exercise.query.get_or_404(exercise_id)

        try:
            payload = exercise_schema.load(
                request.get_json(silent=True) or {}, partial=True
            )
        except ValidationError as exc:
            return {"errors": exc.messages}, 400

        for key, value in payload.items():
            setattr(exercise, key, value)

        try:
            db.session.commit()
        except ValueError as exc:
            db.session.rollback()
            return {"message": str(exc)}, 400

        return exercise_schema.dump(exercise), 200

    def delete(self, exercise_id):
        user, error, status = require_authenticated_user()
        if error:
            return error, status

        exercise = Exercise.query.get_or_404(exercise_id)
        db.session.delete(exercise)
        db.session.commit()
        return {"message": "Exercise deleted"}, 200


class WorkoutListResource(Resource):
    def get(self):
        user, error, status = require_authenticated_user()
        if error:
            return error, status

        workouts = (
            Workout.query.filter(Workout.users.any(User.id == user.id))
            .order_by(Workout.id)
            .all()
        )
        return workout_list_schema.dump(workouts), 200

    def post(self):
        user, error, status = require_authenticated_user()
        if error:
            return error, status

        try:
            payload = workout_schema.load(request.get_json(silent=True) or {})
        except ValidationError as exc:
            return {"errors": exc.messages}, 400

        workout = Workout(**payload)
        user.workouts.append(workout)
        try:
            db.session.add(workout)
            db.session.commit()
        except ValueError as exc:
            db.session.rollback()
            return {"message": str(exc)}, 400

        return workout_schema.dump(workout), 201


class WorkoutResource(Resource):
    def get(self, workout_id):
        user, error, status = require_authenticated_user()
        if error:
            return error, status

        workout, error_payload, error_status = get_workout_for_user(user, workout_id)
        if error_payload:
            return error_payload, error_status
        return workout_detail_schema.dump(workout), 200

    def patch(self, workout_id):
        user, error, status = require_authenticated_user()
        if error:
            return error, status

        workout, error_payload, error_status = get_workout_for_user(user, workout_id)
        if error_payload:
            return error_payload, error_status

        try:
            payload = workout_schema.load(
                request.get_json(silent=True) or {}, partial=True
            )
        except ValidationError as exc:
            return {"errors": exc.messages}, 400

        for key, value in payload.items():
            setattr(workout, key, value)

        try:
            db.session.commit()
        except ValueError as exc:
            db.session.rollback()
            return {"message": str(exc)}, 400

        return workout_detail_schema.dump(workout), 200

    def delete(self, workout_id):
        user, error, status = require_authenticated_user()
        if error:
            return error, status

        workout, error_payload, error_status = get_workout_for_user(user, workout_id)
        if error_payload:
            return error_payload, error_status

        db.session.delete(workout)
        db.session.commit()
        return {"message": "Workout deleted"}, 200


class WorkoutExerciseLinkResource(Resource):
    def post(self, workout_id, exercise_id):
        user, error, status = require_authenticated_user()
        if error:
            return error, status

        try:
            payload = workout_exercise_schema.load(
                request.get_json(silent=True) or {},
                partial=("workout_id", "exercise_id"),
            )
        except ValidationError as exc:
            return {"errors": exc.messages}, 400

        workout, error_payload, error_status = get_workout_for_user(user, workout_id)
        if error_payload:
            return error_payload, error_status

        exercise = Exercise.query.get(exercise_id)
        if not exercise:
            return {"message": "Exercise not found"}, 404

        payload["workout_id"] = workout_id
        payload["exercise_id"] = exercise_id
        link = WorkoutExercises(**payload)

        try:
            db.session.add(link)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"message": "This exercise is already linked to this workout"}, 400
        except ValueError as exc:
            db.session.rollback()
            return {"message": str(exc)}, 400

        return workout_exercise_schema.dump(link), 201
