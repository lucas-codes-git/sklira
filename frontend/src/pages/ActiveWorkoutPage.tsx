import { useEffect, useMemo, useState } from "react";
import {
  ArrowLeft,
  Check,
  Clock3,
  Dumbbell,
  Pause,
  Play,
  Plus,
  X,
} from "lucide-react";
import type { SaveExercise } from "../components/ExerciseEditor";
import { ExercisePicker } from "../components/ExercisePicker";
import { LoggedSetRow, type UpdatedSetData } from "../components/LoggedSetRow";
import { SetEntry, type NewSetData } from "../components/SetEntry";
import type { Exercise, MuscleGroup, Workout, WorkoutExercise } from "../types";

interface ActiveWorkoutPageProps {
  workout: Workout;
  exercises: Exercise[];
  muscleGroups: MuscleGroup[];
  workoutHistory: Workout[];
  onCreateExercise: SaveExercise;
  onAddExercise: (exerciseId: string) => Promise<void>;
  onRemoveExercise: (workoutExerciseId: string) => Promise<void>;
  onAddSet: (workoutExerciseId: string, data: NewSetData) => Promise<void>;
  onUpdateSet: (setId: string, data: UpdatedSetData) => Promise<void>;
  onDeleteSet: (setId: string) => Promise<void>;
  onFinish: () => Promise<void>;
  onExit: () => void;
}

function elapsedTime(startedAt: string, now: number): string {
  const totalSeconds = Math.max(0, Math.floor((now - new Date(startedAt).getTime()) / 1000));
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;
  return hours
    ? `${hours}:${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`
    : `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}

function findPreviousWorkoutExercise(
  exerciseId: string,
  currentWorkoutId: string,
  workouts: Workout[],
): WorkoutExercise | null {
  const previousWorkout = [...workouts]
    .filter((workout) => workout.id !== currentWorkoutId && workout.ended_at)
    .sort(
      (a, b) =>
        new Date(b.ended_at ?? b.started_at).getTime() -
        new Date(a.ended_at ?? a.started_at).getTime(),
    )
    .find((workout) => workout.workout_exercises.some((item) => item.exercise_id === exerciseId));

  return previousWorkout?.workout_exercises.find((item) => item.exercise_id === exerciseId) ?? null;
}

export function ActiveWorkoutPage({
  workout,
  exercises,
  muscleGroups,
  workoutHistory,
  onCreateExercise,
  onAddExercise,
  onRemoveExercise,
  onAddSet,
  onUpdateSet,
  onDeleteSet,
  onFinish,
  onExit,
}: ActiveWorkoutPageProps) {
  const [now, setNow] = useState(Date.now());
  const [pickerOpen, setPickerOpen] = useState(false);
  const [restSeconds, setRestSeconds] = useState(0);
  const [restPaused, setRestPaused] = useState(false);
  const [error, setError] = useState("");
  const [isFinishing, setIsFinishing] = useState(false);
  const loggedSets = workout.workout_exercises.reduce(
    (count, item) => count + item.sets.length,
    0,
  );
  const totalExercises = workout.workout_exercises.length;
  const progress = totalExercises
    ? Math.min(1, loggedSets / Math.max(totalExercises * 3, 1))
    : 0;

  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  useEffect(() => {
    if (restSeconds <= 0 || restPaused) return;
    const timer = window.setTimeout(() => setRestSeconds((seconds) => seconds - 1), 1000);
    return () => window.clearTimeout(timer);
  }, [restPaused, restSeconds]);

  const restLabel = useMemo(
    () => `${String(Math.floor(restSeconds / 60)).padStart(2, "0")}:${String(restSeconds % 60).padStart(2, "0")}`,
    [restSeconds],
  );

  async function addSet(workoutExerciseId: string, data: NewSetData) {
    await onAddSet(workoutExerciseId, data);
    setRestSeconds(90);
    setRestPaused(false);
  }

  async function finishWorkout() {
    if (!window.confirm("Finish this workout? You can still review it in your history.")) return;
    setError("");
    setIsFinishing(true);
    try {
      await onFinish();
    } catch (finishError) {
      setError(finishError instanceof Error ? finishError.message : "Could not finish this workout.");
      setIsFinishing(false);
    }
  }

  return (
    <div className="active-workout page-stack">
      <section className="active-heading">
        <div className="active-heading-top">
          <button className="back-link" onClick={onExit} type="button">
            <ArrowLeft size={17} /> Back to today
          </button>
          <span className="live-indicator"><span /> IN PROGRESS</span>
        </div>
        <div className="active-title-row">
          <div>
            <p className="eyebrow">YOUR SESSION</p>
            <h1>{workout.name}</h1>
          </div>
          <div className="workout-clock">
            <Clock3 size={17} />
            <span>{elapsedTime(workout.started_at, now)}</span>
          </div>
        </div>
        <div className="workout-progress">
          <div className="workout-progress-copy">
            <span>{totalExercises} {totalExercises === 1 ? "exercise" : "exercises"}</span>
            <span>{loggedSets} {loggedSets === 1 ? "set" : "sets"} logged</span>
          </div>
          <div aria-label={`${Math.round(progress * 100)} percent of suggested sets logged`} className="progress-track">
            <span style={{ width: `${Math.round(progress * 100)}%` }} />
          </div>
        </div>
      </section>

      {error && <p className="form-error inline-error" role="alert">{error}</p>}

      {workout.workout_exercises.map((workoutExercise) => {
        const previous = findPreviousWorkoutExercise(
          workoutExercise.exercise_id,
          workout.id,
          workoutHistory,
        );
        const primaryMuscles = workoutExercise.exercise.muscle_targets
          .filter((target) => target.role === "primary")
          .map((target) => target.muscle_group.name)
          .join(", ");

        return (
          <article className="active-exercise" key={workoutExercise.id}>
            <div className="active-exercise-heading">
              <span className="active-exercise-icon"><Dumbbell size={18} /></span>
              <div className="active-exercise-title">
                <h2>{workoutExercise.exercise.name}</h2>
                <span>{primaryMuscles || "Exercise"}</span>
              </div>
              <span className="exercise-set-count">
                {workoutExercise.sets.length} {workoutExercise.sets.length === 1 ? "set" : "sets"}
              </span>
              <button
                aria-label={`Remove ${workoutExercise.exercise.name}`}
                className="icon-button danger-icon"
                onClick={async () => {
                  if (!window.confirm(`Remove ${workoutExercise.exercise.name} from this workout?`)) return;
                  try {
                    await onRemoveExercise(workoutExercise.id);
                  } catch (removeError) {
                    setError(removeError instanceof Error ? removeError.message : "Could not remove this exercise.");
                  }
                }}
                type="button"
              >
                <X size={16} />
              </button>
            </div>
            {workoutExercise.sets.length > 0 && (
              <div className="logged-sets">
                {workoutExercise.sets.map((set, index) => (
                  <LoggedSetRow
                    key={set.id}
                    onDelete={() => onDeleteSet(set.id)}
                    onUpdate={(data) => onUpdateSet(set.id, data)}
                    position={index + 1}
                    set={set}
                  />
                ))}
              </div>
            )}
            <SetEntry
              onAdd={(data) => addSet(workoutExercise.id, data)}
              previous={previous}
              workoutExercise={workoutExercise}
            />
          </article>
        );
      })}

      <button className="add-exercise-button" onClick={() => setPickerOpen(true)} type="button">
        <span className="add-exercise-icon"><Plus size={19} /></span>
        <span>
          <strong>Add an exercise</strong>
          <small>Choose from your exercise library</small>
        </span>
        <ArrowLeft className="add-exercise-arrow" size={17} />
      </button>

      {!workout.workout_exercises.length && (
        <div className="empty-workout">
          <span className="empty-mark"><Dumbbell size={23} /></span>
          <h2>Start with your first exercise.</h2>
          <p>Pick a movement from your library and log your first set.</p>
          <button className="button button-primary" onClick={() => setPickerOpen(true)} type="button">
            <Plus size={17} /> Add an exercise
          </button>
        </div>
      )}

      <div className="finish-workout-row">
        <p><Check size={16} /> Your sets save as you go.</p>
        <button
          className="button button-finish"
          disabled={isFinishing}
          onClick={() => void finishWorkout()}
          type="button"
        >
          {isFinishing ? "Finishing…" : "Finish workout"}
          {!isFinishing && <Check size={17} />}
        </button>
      </div>

      {restSeconds > 0 && (
        <aside aria-label="Rest timer" className="rest-timer">
          <div className={`rest-ring ${restSeconds <= 10 ? "rest-near-end" : ""}`}>
            <span>{restLabel}</span>
          </div>
          <div className="rest-copy">
            <span className="eyebrow">REST TIMER</span>
            <strong>{restSeconds <= 10 ? "Almost ready" : "Take your time"}</strong>
          </div>
          <button
            aria-label={restPaused ? "Resume rest timer" : "Pause rest timer"}
            className="icon-button"
            onClick={() => setRestPaused(!restPaused)}
            type="button"
          >
            {restPaused ? <Play size={17} /> : <Pause size={17} />}
          </button>
          <button
            className="rest-skip"
            onClick={() => setRestSeconds(0)}
            type="button"
          >
            Skip
          </button>
        </aside>
      )}

      {pickerOpen && (
        <ExercisePicker
          excludedIds={workout.workout_exercises.map((item) => item.exercise_id)}
          exercises={exercises}
          muscleGroups={muscleGroups}
          onCreateExercise={onCreateExercise}
          onClose={() => setPickerOpen(false)}
          onSelect={onAddExercise}
        />
      )}
    </div>
  );
}
