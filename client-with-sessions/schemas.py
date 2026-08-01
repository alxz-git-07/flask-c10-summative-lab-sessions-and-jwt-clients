from marshmallow import Schema, fields, validate


class UserBaseSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True, validate=validate.Length(min=3))


class UserSchema(UserBaseSchema):
    workouts = fields.Nested("WorkoutBaseSchema", many=True, dump_only=True)


class ExerciseBaseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1))
    category = fields.Str(required=True, validate=validate.Length(min=1))
    equipment_needed = fields.Bool(load_default=True)


class WorkoutBaseSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.DateTime(dump_only=True)
    duration = fields.Int(required=True, validate=validate.Range(min=1))
    notes = fields.Str(required=True, validate=validate.Length(min=1))


class WorkoutExerciseNestedSchema(Schema):
    id = fields.Int(dump_only=True)
    exercise = fields.Nested(ExerciseBaseSchema, dump_only=True)
    sets = fields.Int(dump_only=True)
    reps = fields.Int(dump_only=True)
    duration_seconds = fields.Int(dump_only=True)


class ExerciseWorkoutNestedSchema(Schema):
    id = fields.Int(dump_only=True)
    workout = fields.Nested("WorkoutBaseSchema", dump_only=True)
    sets = fields.Int(dump_only=True)
    reps = fields.Int(dump_only=True)
    duration_seconds = fields.Int(dump_only=True)


class ExerciseSchema(ExerciseBaseSchema):
    workout_exercises = fields.Nested(
        ExerciseWorkoutNestedSchema, many=True, dump_only=True
    )


class WorkoutSchema(WorkoutBaseSchema):
    workout_exercises = fields.Nested(
        WorkoutExerciseNestedSchema, many=True, dump_only=True
    )


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(required=True)
    exercise_id = fields.Int(required=True)
    sets = fields.Int(required=True, validate=validate.Range(min=1))
    reps = fields.Int(required=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(required=True, validate=validate.Range(min=1))
