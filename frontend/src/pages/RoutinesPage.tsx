import { useState, type FormEvent } from "react";
import { ArrowRight, Check, Dumbbell, Pencil, Play, Plus, Trash2 } from "lucide-react";
import { Modal } from "../components/Modal";
import type { Exercise, Routine } from "../types";

interface RoutinesPageProps {
  routines: Routine[];
  exercises: Exercise[];
  onStart: (routineId: string) => void;
  onCreate: (name: string, exerciseIds: string[]) => Promise<void>;
  onRename: (routineId: string, name: string) => Promise<void>;
  onDelete: (routineId: string) => Promise<void>;
}

export function RoutinesPage({
  routines,
  exercises,
  onStart,
  onCreate,
  onRename,
  onDelete,
}: RoutinesPageProps) {
  const [creating, setCreating] = useState(false);
  const [editing, setEditing] = useState<Routine | null>(null);
  const [error, setError] = useState("");

  async function saveRoutine(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const name = String(formData.get("name") ?? "").trim();
    const exerciseIds = formData
      .getAll("exercise")
      .map(String);
    setError("");

    try {
      if (editing) {
        await onRename(editing.id, name);
        setEditing(null);
      } else {
        await onCreate(name, exerciseIds);
        setCreating(false);
      }
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "Could not save this routine.");
    }
  }

  async function removeRoutine(routine: Routine) {
    if (!window.confirm(`Delete “${routine.name}”? This will not delete past workouts.`)) return;
    setError("");
    try {
      await onDelete(routine.id);
    } catch (deleteError) {
      setError(deleteError instanceof Error ? deleteError.message : "Could not delete this routine.");
    }
  }

  return (
    <div className="page-stack">
      <section className="page-heading heading-with-action">
        <div>
          <p className="eyebrow">BUILT AROUND YOU</p>
          <h1>Your routines.</h1>
          <p className="page-intro">A plan you can return to, and make progress with.</p>
        </div>
        <button className="button button-primary" onClick={() => setCreating(true)} type="button">
          <Plus size={18} /> New routine
        </button>
      </section>

      {error && <p className="form-error inline-error" role="alert">{error}</p>}
      {routines.length ? (
        <div className="routine-list">
          {routines.map((routine) => (
            <article className="routine-card" key={routine.id}>
              <div className="routine-card-heading">
                <span className="routine-card-mark"><Dumbbell size={20} /></span>
                <div className="routine-card-title">
                  <h2>{routine.name}</h2>
                  <span>{routine.routine_exercises.length} exercises</span>
                </div>
                <div className="routine-card-actions">
                  <button
                    aria-label={`Rename ${routine.name}`}
                    className="icon-button"
                    onClick={() => setEditing(routine)}
                    type="button"
                  >
                    <Pencil size={17} />
                  </button>
                  <button
                    aria-label={`Delete ${routine.name}`}
                    className="icon-button danger-icon"
                    onClick={() => void removeRoutine(routine)}
                    type="button"
                  >
                    <Trash2 size={17} />
                  </button>
                </div>
              </div>
              <div className="routine-exercise-list">
                {routine.routine_exercises.map((item, index) => (
                  <div className="routine-exercise-row" key={item.id}>
                    <span className="exercise-index">{String(index + 1).padStart(2, "0")}</span>
                    <span>{item.exercise.name}</span>
                    <span className="exercise-target">
                      {item.exercise.muscle_targets
                        .filter((target) => target.role === "primary")
                        .map((target) => target.muscle_group.name)
                        .join(", ") || "No muscle group"}
                    </span>
                  </div>
                ))}
                {!routine.routine_exercises.length && (
                  <p className="muted-copy">Add exercises when you are ready.</p>
                )}
              </div>
              <button
                className="button button-secondary routine-start"
                onClick={() => onStart(routine.id)}
                type="button"
              >
                <Play fill="currentColor" size={15} />
                Start a workout with this routine
                <ArrowRight size={15} />
              </button>
            </article>
          ))}
        </div>
      ) : (
        <div className="empty-state">
          <span className="empty-mark"><Dumbbell size={23} /></span>
          <h2>A good plan is one you can repeat.</h2>
          <p>Create a routine and keep the exercises you want to come back to in one place.</p>
          <button className="button button-primary" onClick={() => setCreating(true)} type="button">
            <Plus size={18} /> Create a routine
          </button>
        </div>
      )}

      {(creating || editing) && (
        <Modal
          onClose={() => {
            setCreating(false);
            setEditing(null);
            setError("");
          }}
          title={editing ? "Rename routine" : "Create a routine"}
        >
          <form className="form-stack modal-form" onSubmit={saveRoutine}>
            <label className="field">
              <span>Routine name</span>
              <input
                autoFocus
                defaultValue={editing?.name ?? ""}
                maxLength={100}
                name="name"
                placeholder="e.g. Upper body A"
                required
              />
            </label>
            {!editing && (
              <fieldset className="exercise-checklist">
                <legend>Choose exercises <span className="subtle">(optional)</span></legend>
                {exercises.map((exercise) => (
                  <label className="check-row" key={exercise.id}>
                    <input name="exercise" type="checkbox" value={exercise.id} />
                    <span className="check-custom"><Check size={14} /></span>
                    <span className="check-row-copy">
                      <strong>{exercise.name}</strong>
                      <small>
                        {exercise.muscle_targets
                          .filter((target) => target.role === "primary")
                          .map((target) => target.muscle_group.name)
                          .join(", ")}
                      </small>
                    </span>
                  </label>
                ))}
                {!exercises.length && (
                  <p className="muted-copy">Add exercises from the exercise library first.</p>
                )}
              </fieldset>
            )}
            {error && <p className="form-error" role="alert">{error}</p>}
            <button className="button button-primary button-wide" type="submit">
              {editing ? "Save name" : "Create routine"}
            </button>
          </form>
        </Modal>
      )}
    </div>
  );
}
