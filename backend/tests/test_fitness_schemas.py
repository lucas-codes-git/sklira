import unittest
from decimal import Decimal
from uuid import uuid4

from pydantic import ValidationError

from app.schemas.exercises import ExerciseCreate, MuscleTargetWrite
from app.schemas.routines import RoutineCreate, RoutineExerciseCreate
from app.schemas.sets import SetCreate, SetUpdate
from app.schemas.workout_exercises import WorkoutExercisesSwap
from app.schemas.workouts import WorkoutCreate


class FitnessSchemaTests(unittest.TestCase):
    def test_names_cannot_be_blank(self):
        with self.assertRaises(ValidationError):
            ExerciseCreate(name="   ")

        with self.assertRaises(ValidationError):
            RoutineCreate(name="   ")

    def test_workout_name_defaults_when_blank(self):
        workout = WorkoutCreate(name="   ")

        self.assertIsNone(workout.name)

    def test_routine_exercise_position_starts_at_one(self):
        with self.assertRaises(ValidationError):
            RoutineExerciseCreate(exercise_id=uuid4(), position=0)

    def test_workout_exercises_must_swap_distinct_positions(self):
        with self.assertRaises(ValidationError):
            WorkoutExercisesSwap(from_position=2, to_position=2)

    def test_set_weight_and_reps_must_be_positive(self):
        with self.assertRaises(ValidationError):
            SetCreate(weight=Decimal("0"), reps=8)

        with self.assertRaises(ValidationError):
            SetCreate(weight=Decimal("50"), reps=0)

    def test_set_update_requires_a_valid_field(self):
        with self.assertRaises(ValidationError):
            SetUpdate()

        with self.assertRaises(ValidationError):
            SetUpdate(weight=None)

    def test_set_type_is_limited_to_supported_values(self):
        for set_type in ("warmup", "working", "failure"):
            self.assertEqual(
                SetCreate(weight=Decimal("50"), reps=8, set_type=set_type).set_type,
                set_type,
            )

        with self.assertRaises(ValidationError):
            SetCreate.model_validate(
                {"weight": Decimal("50"), "reps": 8, "set_type": "drop"}
            )

    def test_exercise_cannot_target_one_muscle_group_twice(self):
        muscle_group_id = uuid4()
        targets = [
            MuscleTargetWrite(muscle_group_id=muscle_group_id, role="primary"),
            MuscleTargetWrite(muscle_group_id=muscle_group_id, role="secondary"),
        ]

        with self.assertRaises(ValidationError):
            ExerciseCreate(name="Bench press", muscle_targets=targets)


if __name__ == "__main__":
    unittest.main()
