import { useState, type FormEvent } from "react";
import { Check, Pencil, Trash2, X } from "lucide-react";
import type { SetType, WorkoutSet } from "../types";

export interface UpdatedSetData {
  weight: number;
  reps: number;
  rir: number | null;
  set_type: SetType;
}

interface LoggedSetRowProps {
  set: WorkoutSet;
  position: number;
  onUpdate: (data: UpdatedSetData) => Promise<void>;
  onDelete: () => Promise<void>;
}

const setTypeLabels: Record<SetType, string> = {
  warmup: "Warm-up",
  working: "Working",
  failure: "Failure",
};

export function LoggedSetRow({ set, position, onUpdate, onDelete }: LoggedSetRowProps) {
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    setSaving(true);
    setError("");
    try {
      await onUpdate({
        weight: Number(formData.get("weight")),
        reps: Number(formData.get("reps")),
        rir: formData.get("rir") === "" ? null : Number(formData.get("rir")),
        set_type: String(formData.get("set_type")) as SetType,
      });
      setEditing(false);
    } catch (updateError) {
      setError(updateError instanceof Error ? updateError.message : "Could not update this set.");
    } finally {
      setSaving(false);
    }
  }

  async function remove() {
    setError("");
    try {
      await onDelete();
    } catch (deleteError) {
      setError(deleteError instanceof Error ? deleteError.message : "Could not delete this set.");
    }
  }

  return (
    <div className="logged-set-block">
      {editing ? (
        <form className="set-edit-form" onSubmit={submit}>
          <span className="set-number">{String(position).padStart(2, "0")}</span>
          <input
            aria-label="Weight"
            min="0.01"
            name="weight"
            required
            step="0.25"
            type="number"
            defaultValue={set.weight}
          />
          <span className="set-multiply">×</span>
          <input
            aria-label="Reps"
            min="1"
            name="reps"
            required
            step="1"
            type="number"
            defaultValue={set.reps}
          />
          <input
            aria-label="Reps in reserve"
            min="0"
            name="rir"
            placeholder="RIR"
            step="1"
            type="number"
            defaultValue={set.rir ?? ""}
          />
          <select aria-label="Set type" defaultValue={set.set_type} name="set_type">
            <option value="warmup">Warm-up</option>
            <option value="working">Working</option>
            <option value="failure">Failure</option>
          </select>
          <button aria-label="Save set" className="icon-button accent-icon" disabled={saving} type="submit">
            <Check size={17} />
          </button>
          <button aria-label="Cancel editing" className="icon-button" onClick={() => setEditing(false)} type="button">
            <X size={17} />
          </button>
        </form>
      ) : (
        <div className={`logged-set-row set-type-${set.set_type}`}>
          <span className="set-number">{String(position).padStart(2, "0")}</span>
          <span className="set-type-label">{setTypeLabels[set.set_type]}</span>
          <strong className="set-result">{set.weight} <span>×</span> {set.reps}</strong>
          <span className="set-rir">{set.rir == null ? "— RIR" : `${set.rir} RIR`}</span>
          <div className="set-actions">
            <button aria-label="Edit set" className="icon-button" onClick={() => setEditing(true)} type="button">
              <Pencil size={15} />
            </button>
            <button aria-label="Delete set" className="icon-button danger-icon" onClick={() => void remove()} type="button">
              <Trash2 size={15} />
            </button>
          </div>
        </div>
      )}
      {error && <p className="form-error set-entry-error" role="alert">{error}</p>}
    </div>
  );
}
