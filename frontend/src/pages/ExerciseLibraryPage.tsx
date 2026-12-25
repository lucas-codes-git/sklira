import { useMemo, useState } from "react";
import { Dumbbell, Pencil, Plus, Search, Trash2 } from "lucide-react";
import { ExerciseEditor } from "../components/ExerciseEditor";
import type { SaveExercise } from "../components/ExerciseEditor";
import type { Exercise, MuscleGroup } from "../types";

interface ExerciseLibraryPageProps {
  exercises: Exercise[];
  muscleGroups: MuscleGroup[];
  onSave: SaveExercise;
  onDelete: (exerciseId: string) => Promise<void>;
}

export function ExerciseLibraryPage({
  exercises,
  muscleGroups,
  onSave,
  onDelete,
}: ExerciseLibraryPageProps) {
  const [search, setSearch] = useState("");
  const [editorOpen, setEditorOpen] = useState(false);
  const [editing, setEditing] = useState<Exercise | null>(null);
  const [error, setError] = useState("");
  const filteredExercises = useMemo(() => {
    const searchTerm = search.trim().toLocaleLowerCase();
    return exercises.filter((exercise) => {
      const muscleNames = exercise.muscle_targets
        .map((target) => target.muscle_group.name)
        .join(" ");
      return `${exercise.name} ${muscleNames}`.toLocaleLowerCase().includes(searchTerm);
    });
  }, [exercises, search]);

  async function removeExercise(exercise: Exercise) {
    if (!window.confirm(`Delete “${exercise.name}”?`)) return;
    setError("");
    try {
      await onDelete(exercise.id);
    } catch (deleteError) {
      setError(deleteError instanceof Error ? deleteError.message : "Could not delete this exercise.");
    }
  }

  return (
    <div className="page-stack">
      <section className="page-heading heading-with-action">
        <div>
          <p className="eyebrow">YOUR MOVEMENT LIBRARY</p>
          <h1>Exercises.</h1>
          <p className="page-intro">The movements that make up your training.</p>
        </div>
        <button
          className="button button-primary"
          onClick={() => {
            setEditing(null);
            setEditorOpen(true);
          }}
          type="button"
        >
          <Plus size={18} /> Add exercise
        </button>
      </section>

      <label className="search-field">
        <Search aria-hidden="true" size={18} />
        <input
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search exercises or muscle groups"
          type="search"
          value={search}
        />
        <span className="search-count">{filteredExercises.length}</span>
      </label>

      {error && <p className="form-error inline-error" role="alert">{error}</p>}
      {filteredExercises.length ? (
        <div className="exercise-library">
          {filteredExercises.map((exercise) => (
            <article className="exercise-library-row" key={exercise.id}>
              <span className="exercise-icon"><Dumbbell size={18} /></span>
              <div className="exercise-library-copy">
                <div className="exercise-name-row">
                  <strong>{exercise.name}</strong>
                  <span className={`exercise-origin ${exercise.user_id === null ? "origin-shared" : "origin-custom"}`}>
                    {exercise.user_id === null ? "Default" : "Yours"}
                  </span>
                </div>
                <span>
                  {exercise.muscle_targets
                    .map(
                      (target) =>
                        `${target.muscle_group.name}${target.role === "secondary" ? " · secondary" : ""}`,
                    )
                    .join("  /  ") || "No muscle group added"}
                </span>
              </div>
              {exercise.user_id !== null && (
                <div className="exercise-library-actions">
                  <button
                    aria-label={`Edit ${exercise.name}`}
                    className="icon-button"
                    onClick={() => {
                      setEditing(exercise);
                      setEditorOpen(true);
                    }}
                    type="button"
                  >
                    <Pencil size={17} />
                  </button>
                  <button
                    aria-label={`Delete ${exercise.name}`}
                    className="icon-button danger-icon"
                    onClick={() => void removeExercise(exercise)}
                    type="button"
                  >
                    <Trash2 size={17} />
                  </button>
                </div>
              )}
            </article>
          ))}
        </div>
      ) : (
        <div className="empty-state compact-empty">
          <span className="empty-mark"><Dumbbell size={22} /></span>
          <h2>{search ? "No matching exercises." : "Start with a movement."}</h2>
          <p>
            {search
              ? "Try another name or muscle group."
              : "Add the exercises you use most. You can add them to routines and workouts."}
          </p>
          {!search && (
            <button className="button button-secondary" onClick={() => setEditorOpen(true)} type="button">
              <Plus size={17} /> Add exercise
            </button>
          )}
        </div>
      )}

      {editorOpen && (
        <ExerciseEditor
          exercise={editing}
          muscleGroups={muscleGroups}
          onClose={() => {
            setEditorOpen(false);
            setEditing(null);
          }}
          onSave={onSave}
        />
      )}
    </div>
  );
}
