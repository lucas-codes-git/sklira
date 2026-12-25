export type Id = string;
export type NumericValue = number | string;
export type SetType = "warmup" | "working" | "failure";

export interface MuscleGroup {
  id: Id;
  slug: string;
  name: string;
}

export interface MuscleTarget {
  muscle_group_id: Id;
  role: "primary" | "secondary";
  muscle_group: MuscleGroup;
}

export interface Exercise {
  id: Id;
  user_id: Id | null;
  name: string;
  created_at: string;
  updated_at: string;
  muscle_targets: MuscleTarget[];
}

export interface WorkoutSet {
  id: Id;
  workout_exercise_id: Id;
  weight: NumericValue;
  reps: number;
  rir: number | null;
  set_type: SetType;
  created_at?: string;
  updated_at?: string;
}

export interface WorkoutExercise {
  id: Id;
  exercise_id: Id;
  position: number;
  exercise: Exercise;
  sets: WorkoutSet[];
}

export interface Workout {
  id: Id;
  name: string;
  routine_id: Id | null;
  started_at: string;
  ended_at: string | null;
  created_at: string;
  updated_at: string;
  workout_exercises: WorkoutExercise[];
}

export interface RoutineExercise {
  id: Id;
  routine_id: Id;
  exercise_id: Id;
  position: number;
  created_at: string;
  updated_at: string;
  exercise: Exercise;
}

export interface Routine {
  id: Id;
  name: string;
  created_at: string;
  updated_at: string;
  routine_exercises: RoutineExercise[];
}

export interface User {
  id: Id;
  email: string;
  name: string | null;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
}
