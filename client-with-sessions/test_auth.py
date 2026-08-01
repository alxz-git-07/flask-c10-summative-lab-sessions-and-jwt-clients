import unittest

from app import create_app, db
from models import User, Workout


class AuthResourceTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config.update(
            TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:"
        )
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.drop_all()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_workouts_require_login(self):
        response = self.client.get("/workouts")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json()["error"], "Authentication required")

    def test_user_can_only_access_their_own_workouts(self):
        owner = User(username="owner")
        owner.set_password("password")
        other_user = User(username="other")
        other_user.set_password("password")

        db.session.add_all([owner, other_user])
        db.session.flush()

        workout = Workout(duration=30, notes="Owner workout")
        workout.users.append(owner)
        db.session.add(workout)
        db.session.commit()

        with self.client.session_transaction() as session:
            session["user_id"] = owner.id

        response = self.client.get("/workouts")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 1)
        self.assertEqual(response.get_json()[0]["id"], workout.id)

        response = self.client.get(f"/workouts/{workout.id}")
        self.assertEqual(response.status_code, 200)

        other_workout = Workout(duration=45, notes="Other workout")
        other_workout.users.append(other_user)
        db.session.add(other_workout)
        db.session.commit()

        response = self.client.get(f"/workouts/{other_workout.id}")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.get_json()["error"], "Not authorized")


if __name__ == "__main__":
    unittest.main()
