import { useState, type FormEvent } from "react";
import { Plus } from "lucide-react";
import type { SetType, WorkoutExercise } from "../types";

export interface NewSetData {
  weight: number;
  reps: number;
  rir: number | null;
  set_type: SetType;
}

interface SetEntryProps {
  workoutExercise: WorkoutExercise;
  previous: WorkoutExercise | null;
  onAdd: (data: NewSetData) => Promise<void>;
}

export function SetEntry({ workoutExercise, previous, onAdd }: SetEntryProps) {
  const latestSet = workoutExercise.sets[workoutExercise.sets.length - 1];
  const previousSet = previous?.sets[previous.sets.length - 1];
  const [weight, setWeight] = useState(
    latestSet ? String(latestSet.weight) : previousSet ? String(previousSet.weight) : "",
  );
  const [reps, setReps] = useState(
    latestSet ? String(latestSet.reps) : previousSet ? String(previousSet.reps) : "",
  );
  const [rir, setRir] = useState(
    latestSet?.rir != null ? String(latestSet.rir) : "",
  );
  const [setType, setSetType] = useState<SetType>("working");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsSaving(true);
    try {
      await onAdd({
        weight: Number(weight),
        reps: Number(reps),
        rir: rir === "" ? null : Number(rir),
        set_type: setType,
      });
      setSetType("working");
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "Could not log this set.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <div className="set-entry-wrap">
      {previousSet && (
        <p className="previous-performance">
          LAST TIME <span>{previousSet.weight} × {previousSet.reps}{previousSet.rir != null ? ` · ${previousSet.rir} RIR` : ""}</span>
        </p>
      )}
      <form className="set-entry" onSubmit={submit}>
        <label className="set-field">
          <span>Weight</span>
          <input
            inputMode="decimal"
            min="0.01"
            onChange={(event) => setWeight(event.target.value)}
            placeholder="0"
            required
            step="0.25"
            type="number"
            value={weight}
          />
        </label>
        <label className="set-field">
          <span>Reps</span>
          <input
            inputMode="numeric"
            min="1"
            onChange={(event) => setReps(event.target.value)}
            placeholder="0"
            required
            step="1"
            type="number"
            value={reps}
          />
        </label>
        <label className="set-field rir-field">
          <span>RIR</span>
          <input
            inputMode="numeric"
            min="0"
            onChange={(event) => setRir(event.target.value)}
            placeholder="—"
            step="1"
            type="number"
            value={rir}
          />
        </label>
        <label className="set-type-field">
          <span className="visually-hidden">Set type</span>
          <select
            aria-label="Set type"
            onChange={(event) => setSetType(event.target.value as SetType)}
            value={setType}
          >
            <option value="working">Working</option>
            <option value="warmup">Warm-up</option>
            <option value="failure">Failure</option>
          </select>
        </label>
        <button
          aria-label={`Log set for ${workoutExercise.exercise.name}`}
          className="button button-log-set"
          disabled={isSaving}
          type="submit"
        >
          <Plus size={19} />
        </button>
      </form>
      {error && <p className="form-error set-entry-error" role="alert">{error}</p>}
    </div>
  );
}
