import { useMemo, useState } from "react";
import { Check, Plus, Search } from "lucide-react";
import { ExerciseEditor } from "./ExerciseEditor";
import type { SaveExercise } from "./ExerciseEditor";
import { Modal } from "./Modal";
import type { Exercise, MuscleGroup } from "../types";

interface ExercisePickerProps {
  exercises: Exercise[];
  muscleGroups: MuscleGroup[];
  onCreateExercise: SaveExercise;
  onSelect: (exerciseId: string) => Promise<void>;
  onClose: () => void;
  excludedIds: string[];
}

export function ExercisePicker({
  exercises,
  muscleGroups,
  onCreateExercise,
  onSelect,
  onClose,
  excludedIds,
}: ExercisePickerProps) {
  const [search, setSearch] = useState("");
  const [selectingId, setSelectingId] = useState("");
  const [error, setError] = useState("");
  const [creating, setCreating] = useState(false);
  const availableExercises = useMemo(() => {
    const excluded = new Set(excludedIds);
    const searchTerm = search.trim().toLocaleLowerCase();
    return exercises.filter((exercise) => {
      if (excluded.has(exercise.id)) return false;
      const muscles = exercise.muscle_targets
        .map((target) => target.muscle_group.name)
        .join(" ");
      return `${exercise.name} ${muscles}`.toLocaleLowerCase().includes(searchTerm);
    });
  }, [exercises, excludedIds, search]);

  async function selectExercise(exerciseId: string) {
    setSelectingId(exerciseId);
    setError("");
    try {
      await onSelect(exerciseId);
      onClose();
    } catch (selectError) {
      setError(selectError instanceof Error ? selectError.message : "Could not add this exercise.");
      setSelectingId("");
    }
  }

  if (creating) {
    return (
      <ExerciseEditor
        exercise={null}
        muscleGroups={muscleGroups}
        onClose={() => setCreating(false)}
        onSave={async (_id, name, targets) => {
          const exercise = await onCreateExercise(null, name, targets);
          await selectExercise(exercise.id);
          return exercise;
        }}
      />
    );
  }

  return (
    <Modal onClose={onClose} title="Add an exercise">
      <label className="search-field picker-search">
        <Search aria-hidden="true" size={18} />
        <input
          autoFocus
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search exercises"
          type="search"
          value={search}
        />
      </label>
      {error && <p className="form-error picker-error" role="alert">{error}</p>}
      <div className="picker-list">
        {availableExercises.map((exercise) => (
          <button
            className="picker-row"
            disabled={Boolean(selectingId)}
            key={exercise.id}
            onClick={() => void selectExercise(exercise.id)}
            type="button"
          >
            <span className="exercise-icon"><span className="exercise-icon-dot" /></span>
            <span className="picker-row-copy">
              <strong>{exercise.name}</strong>
              <small>
                {exercise.muscle_targets
                  .filter((target) => target.role === "primary")
                  .map((target) => target.muscle_group.name)
                  .join(", ") || "No muscle group"}
              </small>
            </span>
            {selectingId === exercise.id ? <span className="spinner" /> : <Check className="picker-check" size={17} />}
          </button>
        ))}
        {!availableExercises.length && (
          <p className="picker-empty">
            {exercises.length
              ? "No exercises match your search, or everything is already in this workout."
              : "Your library is empty. Create your first exercise below."}
          </p>
        )}
      </div>
      <button
        className="picker-create-button"
        onClick={() => setCreating(true)}
        type="button"
      >
        <Plus size={16} />
        Don’t see it? Create a custom exercise
      </button>
    </Modal>
  );
}
