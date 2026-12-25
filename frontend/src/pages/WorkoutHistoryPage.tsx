import { useState, type FormEvent } from "react";
import { Clock3, Dumbbell, Save } from "lucide-react";
import { Modal } from "../components/Modal";
import type { Workout } from "../types";

interface WorkoutHistoryPageProps {
  workouts: Workout[];
  onSaveAsRoutine: (workoutId: string, name: string) => Promise<void>;
  onDelete: (workoutId: string) => Promise<void>;
}

function durationLabel(workout: Workout): string {
  if (!workout.ended_at) return "In progress";
  const minutes = Math.max(
    1,
    Math.round(
      (new Date(workout.ended_at).getTime() - new Date(workout.started_at).getTime()) / 60000,
    ),
  );
  const hours = Math.floor(minutes / 60);
  return hours ? `${hours}h ${minutes % 60}m` : `${minutes} min`;
}

export function WorkoutHistoryPage({
  workouts,
  onSaveAsRoutine,
  onDelete,
}: WorkoutHistoryPageProps) {
  const [savingWorkout, setSavingWorkout] = useState<Workout | null>(null);
  const [error, setError] = useState("");

  async function saveRoutine(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!savingWorkout) return;
    const name = String(new FormData(event.currentTarget).get("name") ?? "").trim();
    setError("");
    try {
      await onSaveAsRoutine(savingWorkout.id, name);
      setSavingWorkout(null);
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "Could not save this routine.");
    }
  }

  async function removeWorkout(workout: Workout) {
    if (!window.confirm(`Delete “${workout.name}” from your history? This cannot be undone.`)) return;
    setError("");
    try {
      await onDelete(workout.id);
    } catch (deleteError) {
      setError(deleteError instanceof Error ? deleteError.message : "Could not delete this workout.");
    }
  }

  const completedWorkouts = [...workouts]
    .filter((workout) => workout.ended_at)
    .sort(
      (a, b) =>
        new Date(b.ended_at ?? b.started_at).getTime() -
        new Date(a.ended_at ?? a.started_at).getTime(),
    );
  const totalSets = completedWorkouts.reduce(
    (total, workout) =>
      total + workout.workout_exercises.reduce((count, item) => count + item.sets.length, 0),
    0,
  );

  return (
    <div className="page-stack">
      <section className="page-heading">
        <p className="eyebrow">EVERY SESSION, REMEMBERED</p>
        <h1>Training history.</h1>
        <p className="page-intro">Look back at the work you have put in.</p>
      </section>

      <div className="history-overview">
        <div className="history-metric">
          <span className="metric-label">COMPLETED SESSIONS</span>
          <strong>{completedWorkouts.length}</strong>
          <span className="metric-footnote">All time</span>
        </div>
        <span className="metric-divider" />
        <div className="history-metric">
          <span className="metric-label">SETS LOGGED</span>
          <strong>{totalSets}</strong>
          <span className="metric-footnote">Across completed sessions</span>
        </div>
        <span className="history-metric-icon"><Clock3 size={22} /></span>
      </div>

      {error && <p className="form-error inline-error" role="alert">{error}</p>}
      {completedWorkouts.length ? (
        <section className="history-list">
          <div className="section-heading history-list-heading">
            <div>
              <p className="eyebrow">YOUR SESSIONS</p>
              <h2>Recent workouts</h2>
            </div>
            <span className="subtle">{completedWorkouts.length} total</span>
          </div>
          {completedWorkouts.map((workout) => {
            const setCount = workout.workout_exercises.reduce(
              (count, item) => count + item.sets.length,
              0,
            );
            return (
              <article className="history-row" key={workout.id}>
                <div className="history-date">
                  <strong>
                    {new Date(workout.ended_at ?? workout.started_at).toLocaleDateString([], {
                      day: "2-digit",
                    })}
                  </strong>
                  <span>
                    {new Date(workout.ended_at ?? workout.started_at).toLocaleDateString([], {
                      month: "short",
                    })}
                  </span>
                </div>
                <div className="history-workout-copy">
                  <h3>{workout.name}</h3>
                  <div className="history-meta">
                    <span><Dumbbell size={14} /> {workout.workout_exercises.length} exercises</span>
                    <span>{setCount} sets</span>
                    <span><Clock3 size={14} /> {durationLabel(workout)}</span>
                  </div>
                  <p className="history-exercise-names">
                    {workout.workout_exercises.map((item) => item.exercise.name).join("  ·  ") || "No exercises logged"}
                  </p>
                </div>
                <div className="history-actions">
                  <button
                    aria-label={`Save ${workout.name} as a routine`}
                    className="button button-secondary history-save-button"
                    onClick={() => setSavingWorkout(workout)}
                    title="Save this workout as a routine"
                    type="button"
                  >
                    Save workout as routine
                  </button>
                  <button
                    aria-label={`Delete ${workout.name}`}
                    className="button history-delete-button"
                    onClick={() => void removeWorkout(workout)}
                    title="Delete workout"
                    type="button"
                  >
                    Delete
                  </button>
                </div>
              </article>
            );
          })}
        </section>
      ) : (
        <div className="empty-state compact-empty">
          <span className="empty-mark"><Clock3 size={22} /></span>
          <h2>Your story starts with a session.</h2>
          <p>Once you finish your first workout, you will find it here.</p>
        </div>
      )}

      {savingWorkout && (
        <Modal onClose={() => setSavingWorkout(null)} title="Save workout as a routine">
          <form className="form-stack modal-form" onSubmit={saveRoutine}>
            <p className="muted-copy">
              Create a routine from the exercise order in “{savingWorkout.name}”.
            </p>
            <label className="field">
              <span>Routine name</span>
              <input
                autoFocus
                defaultValue={savingWorkout.name}
                maxLength={100}
                name="name"
                required
              />
            </label>
            {error && <p className="form-error" role="alert">{error}</p>}
            <button className="button button-primary button-wide" type="submit">
              <Save size={17} /> Save as routine
            </button>
          </form>
        </Modal>
      )}
    </div>
  );
}
