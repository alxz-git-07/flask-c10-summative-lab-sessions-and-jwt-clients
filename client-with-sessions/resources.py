from flask import request
from flask_restful import Resource
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import Exercise, Workout, WorkoutExercises, db
from schemas import (
    ExerciseSchema,
    WorkoutExerciseSchema,
    WorkoutSchema,
)

exercise_schema = ExerciseSchema()
exercise_list_schema = ExerciseSchema(many=True)
exercise_detail_schema = ExerciseSchema()
workout_schema = WorkoutSchema()
workout_list_schema = WorkoutSchema(many=True)
workout_detail_schema = WorkoutSchema()
workout_exercise_schema = WorkoutExerciseSchema()


class ExerciseListResource(Resource):
    def get(self):
        exercises = Exercise.query.order_by(Exercise.id).all()
        return exercise_list_schema.dump(exercises), 200

    def post(self):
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
        exercise = Exercise.query.get_or_404(exercise_id)
        return exercise_schema.dump(exercise), 200

    def patch(self, exercise_id):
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
        exercise = Exercise.query.get_or_404(exercise_id)
        db.session.delete(exercise)
        db.session.commit()
        return {"message": "Exercise deleted"}, 200


class WorkoutListResource(Resource):
    def get(self):
        workouts = Workout.query.order_by(Workout.id).all()
        return workout_list_schema.dump(workouts), 200

    def post(self):
        try:
            payload = workout_schema.load(request.get_json(silent=True) or {})
        except ValidationError as exc:
            return {"errors": exc.messages}, 400

        workout = Workout(**payload)
        try:
            db.session.add(workout)
            db.session.commit()
        except ValueError as exc:
            db.session.rollback()
            return {"message": str(exc)}, 400

        return workout_schema.dump(workout), 201


class WorkoutResource(Resource):
    def get(self, workout_id):
        workout = Workout.query.get_or_404(workout_id)
        return workout_detail_schema.dump(workout), 200

    def patch(self, workout_id):
        workout = Workout.query.get_or_404(workout_id)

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
        workout = Workout.query.get_or_404(workout_id)
        db.session.delete(workout)
        db.session.commit()
        return {"message": "Workout deleted"}, 200


class WorkoutExerciseLinkResource(Resource):
    def post(self, workout_id, exercise_id):
        try:
            payload = workout_exercise_schema.load(
                request.get_json(silent=True) or {},
                partial=("workout_id", "exercise_id"),
            )
        except ValidationError as exc:
            return {"errors": exc.messages}, 400

        workout = Workout.query.get(workout_id)
        exercise = Exercise.query.get(exercise_id)

        if not workout:
            return {"message": "Workout not found"}, 404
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
