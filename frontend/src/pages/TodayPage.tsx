import { ArrowRight, Clock3, Dumbbell, Play, Plus, Sparkles } from "lucide-react";
import type { Routine, Workout } from "../types";

interface TodayPageProps {
  workouts: Workout[];
  routines: Routine[];
  activeWorkout: Workout | null;
  onStartWorkout: (routineId?: string) => void;
  onContinueWorkout: () => void;
  onNavigate: (section: "routines" | "history") => void;
}

function formatDate(dateString: string): string {
  return new Intl.DateTimeFormat("en", {
    weekday: "long",
    month: "long",
    day: "numeric",
  }).format(new Date(dateString));
}

function workoutDuration(workout: Workout): string {
  if (!workout.ended_at) return "In progress";
  const minutes = Math.max(
    1,
    Math.round(
      (new Date(workout.ended_at).getTime() -
        new Date(workout.started_at).getTime()) /
        60000,
    ),
  );
  return `${minutes} min`;
}

export function TodayPage({
  workouts,
  routines,
  activeWorkout,
  onStartWorkout,
  onContinueWorkout,
  onNavigate,
}: TodayPageProps) {
  const completedThisWeek = workouts.filter((workout) => {
    if (!workout.ended_at) return false;
    const age = Date.now() - new Date(workout.ended_at).getTime();
    return age >= 0 && age < 7 * 24 * 60 * 60 * 1000;
  }).length;
  const latestWorkout = workouts
    .filter((workout) => workout.ended_at)
    .sort(
      (a, b) =>
        new Date(b.ended_at ?? b.started_at).getTime() -
        new Date(a.ended_at ?? a.started_at).getTime(),
    )[0];

  return (
    <div className="page-stack">
      <section className="page-heading today-heading">
        <div>
          <p className="eyebrow">{formatDate(new Date().toISOString())}</p>
          <h1>Let's get after it.</h1>
        </div>
        <div className="week-summary">
          <span className="summary-number">{completedThisWeek}</span>
          <span className="summary-copy">
            sessions
            <small>this week</small>
          </span>
          <span className="summary-rule" />
          <Sparkles aria-hidden="true" className="summary-spark" size={18} />
        </div>
      </section>

      <section className="workout-hero">
        <div className="workout-hero-copy">
          <span className="eyebrow">READY WHEN YOU ARE</span>
          <h2>{activeWorkout ? "Pick up where you left off." : "Your next session starts here."}</h2>
          <p>
            {activeWorkout
              ? `${activeWorkout.name} · started ${new Date(activeWorkout.started_at).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}`
              : "Start fresh or choose a saved routine."}
          </p>
          {activeWorkout ? (
            <button className="button button-primary" onClick={onContinueWorkout} type="button">
              <Play fill="currentColor" size={16} />
              Continue workout
            </button>
          ) : (
            <button className="button button-primary" onClick={() => onStartWorkout()} type="button">
              <Plus size={18} />
              Start a workout
            </button>
          )}
        </div>
        <div aria-hidden="true" className="hero-symbol">
          <Dumbbell size={54} strokeWidth={1.2} />
          <span className="hero-symbol-dot" />
        </div>
      </section>

      <div className="today-columns">
        <section className="content-section">
          <div className="section-heading">
            <div>
              <p className="eyebrow">MAKE IT A ROUTINE</p>
              <h2>Saved routines</h2>
            </div>
            <button className="quiet-link" onClick={() => onNavigate("routines")} type="button">
              All routines <ArrowRight size={15} />
            </button>
          </div>
          {routines.length ? (
            <div className="routine-shortcuts">
              {routines.slice(0, 3).map((routine) => (
                <button
                  className="routine-shortcut"
                  key={routine.id}
                  onClick={() => onStartWorkout(routine.id)}
                  type="button"
                >
                  <span className="shortcut-icon"><Dumbbell size={17} /></span>
                  <span className="shortcut-copy">
                    <strong>{routine.name}</strong>
                    <small>{routine.routine_exercises.length} exercises</small>
                  </span>
                  <Play className="shortcut-play" fill="currentColor" size={14} />
                </button>
              ))}
            </div>
          ) : (
            <div className="inline-empty">
              <p>No routines yet. Save a plan you enjoy and make it yours.</p>
              <button className="quiet-link" onClick={() => onNavigate("routines")} type="button">
                Create a routine <ArrowRight size={15} />
              </button>
            </div>
          )}
        </section>

        <section className="content-section recent-section">
          <div className="section-heading">
            <div>
              <p className="eyebrow">KEEP YOUR MOMENTUM</p>
              <h2>Recent session</h2>
            </div>
            <button className="quiet-link" onClick={() => onNavigate("history")} type="button">
              History <ArrowRight size={15} />
            </button>
          </div>
          {latestWorkout ? (
            <div className="recent-session">
              <span className="recent-icon"><Clock3 size={18} /></span>
              <div className="recent-copy">
                <strong>{latestWorkout.name}</strong>
                <small>
                  {new Date(latestWorkout.ended_at ?? latestWorkout.started_at).toLocaleDateString([], {
                    month: "short",
                    day: "numeric",
                  })}{" "}
                  · {latestWorkout.workout_exercises.length} exercises
                </small>
              </div>
              <span className="recent-duration">{workoutDuration(latestWorkout)}</span>
            </div>
          ) : (
            <div className="inline-empty">
              <p>Your finished sessions will show up here.</p>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
