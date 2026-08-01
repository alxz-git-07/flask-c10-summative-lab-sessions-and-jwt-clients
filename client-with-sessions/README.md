# Workout Tracker API

## Project title
Workout Tracker API

## Project description
This project is a Flask REST API for managing workouts, exercises, and user authentication using Flask sessions. Users can sign up, log in, check their active session, log out, and manage their own workouts and exercise links.

## Installation
1. Create and activate the virtual environment:
   ```bash
   pipenv install
   pipenv shell
   ```
2. Run database migrations:
   ```bash
   flask db upgrade
   ```
3. Seed the database with sample users, exercises, and workouts:
   ```bash
   python seed.py
   ```

## Run instructions
Start the API with either of the following commands:

```bash
python app.py
```

or

```bash
flask run --port 5555
```

The API runs on port 5555 by default.

## API endpoints
All protected resource endpoints require an active user session.

### Authentication endpoints
- POST /signup
  - Registers a new user, hashes the password, creates a session, and returns the user payload.
- POST /login
  - Authenticates an existing user and creates a session.
- GET /check_session
  - Returns the current authenticated user if a session exists; otherwise returns an empty object.
- DELETE /logout
  - Clears the current session.

### Exercise endpoints
- GET /exercises
  - Returns a list of all exercises.
- POST /exercises
  - Creates a new exercise.
- GET /exercises/<int:exercise_id>
  - Returns a single exercise by ID.
- PATCH /exercises/<int:exercise_id>
  - Updates an exercise by ID.
- DELETE /exercises/<int:exercise_id>
  - Deletes an exercise by ID.

### Workout endpoints
- GET /workouts
  - Returns the workouts belonging to the authenticated user.
- POST /workouts
  - Creates a new workout and associates it with the authenticated user.
- GET /workouts/<int:workout_id>
  - Returns a single workout if it belongs to the authenticated user.
- PATCH /workouts/<int:workout_id>
  - Updates a workout if it belongs to the authenticated user.
- DELETE /workouts/<int:workout_id>
  - Deletes a workout if it belongs to the authenticated user.

### Workout exercise link endpoint
- POST /workouts/<int:workout_id>/exercises/<int:exercise_id>
  - Links an exercise to a workout for the authenticated user’s workout.

## Pipfile
```toml
[[source]]
url = "https://pypi.org/simple"
verify_ssl = true
name = "pypi"

[packages]
flask = "*"
flask-sqlalchemy = "*"
flask-migrate = "*"
marshmallow = "*"
flask-restful = "*"
flask-bcrypt = "*"
python-dotenv = "*"

[dev-packages]

[requires]
python_version = "3.14"
```

## Tests
Tests are included for the authentication and authorization behavior.

- File: test_auth.py
- Run with:
  ```bash
  python -m unittest test_auth.py
  ```
