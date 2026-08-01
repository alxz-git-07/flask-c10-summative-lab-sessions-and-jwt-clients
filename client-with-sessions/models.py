from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData
from sqlalchemy.orm import validates

metadata = MetaData(
    naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }
)

db = SQLAlchemy(metadata=metadata)


class Exercise(db.Model):
    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    equipment_needed = db.Column(db.Boolean, default=True, nullable=False)

    workout_exercises = db.relationship(
        "WorkoutExercises",
        back_populates="exercise",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self):
        return f"<Exercise {self.name}>"

    @validates("name", "category")
    def validate_required_strings(self, key, value):
        if not value or not str(value).strip():
            raise ValueError(f"{key} cannot be empty")
        return value.strip()


class Workout(db.Model):
    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    duration = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=False)

    workout_exercises = db.relationship(
        "WorkoutExercises",
        back_populates="workout",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self):
        return f"<Workout {self.id} {self.date}>"

    @validates("notes")
    def validate_notes(self, key, value):
        if not value or not str(value).strip():
            raise ValueError("notes cannot be empty")
        return value.strip()

    @validates("duration")
    def validate_duration(self, key, value):
        if value <= 0:
            raise ValueError("duration must be greater than 0")
        return value


class WorkoutExercises(db.Model):
    __tablename__ = "workout_exercises"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(
        db.Integer,
        db.ForeignKey("workouts.id", ondelete="CASCADE"),
        nullable=False,
    )
    exercise_id = db.Column(
        db.Integer,
        db.ForeignKey("exercises.id", ondelete="CASCADE"),
        nullable=False,
    )
    sets = db.Column(db.Integer, nullable=False)
    reps = db.Column(db.Integer, nullable=False)
    duration_seconds = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.UniqueConstraint(
            "workout_id", "exercise_id", name="uq_workout_exercise_pair"
        ),
    )

    workout = db.relationship(
        "Workout",
        back_populates="workout_exercises",
        foreign_keys=[workout_id],
        lazy="selectin",
    )
    exercise = db.relationship(
        "Exercise",
        back_populates="workout_exercises",
        foreign_keys=[exercise_id],
        lazy="selectin",
    )

    def __repr__(self):
        return f"<WorkoutExercises workout_id={self.workout_id} exercise_id={self.exercise_id}>"

    @validates("sets", "reps", "duration_seconds")
    def validate_positive_counts(self, key, value):
        if value <= 0:
            raise ValueError(f"{key} must be greater than 0")
        return value
