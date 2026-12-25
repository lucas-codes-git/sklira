import { useState, type FormEvent } from "react";
import { Modal } from "./Modal";
import type { Exercise, MuscleGroup } from "../types";

export type MuscleTargetInput = {
  muscle_group_id: string;
  role: "primary" | "secondary";
};

export type SaveExercise = (
  id: string | null,
  name: string,
  targets: MuscleTargetInput[],
) => Promise<Exercise>;

interface ExerciseEditorProps {
  exercise: Exercise | null;
  muscleGroups: MuscleGroup[];
  onSave: SaveExercise;
  onClose: () => void;
}

export function ExerciseEditor({
  exercise,
  muscleGroups,
  onSave,
  onClose,
}: ExerciseEditorProps) {
  const [targets, setTargets] = useState<MuscleTargetInput[]>(
    exercise?.muscle_targets.map(({ muscle_group_id, role }) => ({
      muscle_group_id,
      role,
    })) ?? [],
  );
  const [error, setError] = useState("");

  function toggleGroup(groupId: string, checked: boolean) {
    setTargets((current) => {
      if (checked) return [...current, { muscle_group_id: groupId, role: "primary" }];
      return current.filter((target) => target.muscle_group_id !== groupId);
    });
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const name = String(formData.get("name") ?? "").trim();
    setError("");

    try {
      await onSave(exercise?.id ?? null, name, targets);
      onClose();
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "Could not save this exercise.");
    }
  }

  return (
    <Modal onClose={onClose} title={exercise ? "Edit exercise" : "Add an exercise"}>
      <form className="form-stack modal-form" onSubmit={submit}>
        <label className="field">
          <span>Exercise name</span>
          <input
            autoFocus
            defaultValue={exercise?.name ?? ""}
            maxLength={100}
            name="name"
            placeholder="e.g. Barbell row"
            required
          />
        </label>
        <fieldset className="muscle-target-fields">
          <legend>Muscles worked <span className="subtle">(optional)</span></legend>
          {muscleGroups.map((group) => {
            const target = targets.find((item) => item.muscle_group_id === group.id);
            return (
              <div className={`muscle-target-row ${target ? "target-selected" : ""}`} key={group.id}>
                <label className="muscle-check">
                  <input
                    checked={Boolean(target)}
                    onChange={(event) => toggleGroup(group.id, event.target.checked)}
                    type="checkbox"
                  />
                  <span>{group.name}</span>
                </label>
                {target && (
                  <select
                    aria-label={`${group.name} target role`}
                    onChange={(event) => {
                      const role = event.target.value as "primary" | "secondary";
                      setTargets((current) =>
                        current.map((item) =>
                          item.muscle_group_id === group.id ? { ...item, role } : item,
                        ),
                      );
                    }}
                    value={target.role}
                  >
                    <option value="primary">Primary</option>
                    <option value="secondary">Secondary</option>
                  </select>
                )}
              </div>
            );
          })}
          {!muscleGroups.length && (
            <p className="muted-copy">Muscle groups will appear here after the API is connected.</p>
          )}
        </fieldset>
        {error && <p className="form-error" role="alert">{error}</p>}
        <button className="button button-primary button-wide" type="submit">
          {exercise ? "Save changes" : "Add exercise"}
        </button>
      </form>
    </Modal>
  );
}
