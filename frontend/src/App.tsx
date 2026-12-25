import { useCallback, useEffect, useState } from "react";
import { AppShell, type AppSection } from "./components/AppShell";
import { LoginScreen } from "./components/LoginScreen";
import { Toast } from "./components/Toast";
import { api } from "./lib/api";
import { ActiveWorkoutPage } from "./pages/ActiveWorkoutPage";
import { ExerciseLibraryPage } from "./pages/ExerciseLibraryPage";
import { RoutinesPage } from "./pages/RoutinesPage";
import { TodayPage } from "./pages/TodayPage";
import { WorkoutHistoryPage } from "./pages/WorkoutHistoryPage";
import type {
  Exercise,
  Id,
  MuscleGroup,
  Routine,
  User,
  Workout,
} from "./types";
import type { NewSetData } from "./components/SetEntry";
import type { UpdatedSetData } from "./components/LoggedSetRow";

type Screen = AppSection | "workout";
type ToastMessage = { message: string; kind: "success" | "error" };

function getStoredUser(): User | null {
  const value = sessionStorage.getItem("sklira-user");
  if (!value) return null;
  try {
    return JSON.parse(value) as User;
  } catch {
    sessionStorage.removeItem("sklira-user");
    return null;
  }
}

export default function App() {
  const [token, setToken] = useState(() => sessionStorage.getItem("sklira-token"));
  const [user, setUser] = useState<User | null>(getStoredUser);
  const [screen, setScreen] = useState<Screen>("today");
  const [theme, setTheme] = useState<"dark" | "light">(
    () => localStorage.getItem("sklira-theme") === "light" ? "light" : "dark",
  );
  const [workouts, setWorkouts] = useState<Workout[]>([]);
  const [routines, setRoutines] = useState<Routine[]>([]);
  const [exercises, setExercises] = useState<Exercise[]>([]);
  const [muscleGroups, setMuscleGroups] = useState<MuscleGroup[]>([]);
  const [activeWorkout, setActiveWorkout] = useState<Workout | null>(null);
  const [isLoading, setIsLoading] = useState(Boolean(token));
  const [pageError, setPageError] = useState("");
  const [toast, setToast] = useState<ToastMessage | null>(null);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("sklira-theme", theme);
  }, [theme]);

  const refreshData = useCallback(async () => {
    if (!token) return;
    const [userResult, workoutResult, routineResult, exerciseResult, muscleGroupResult] =
      await Promise.all([
        api.get<User>("/users/me", token),
        api.get<Workout[]>("/workouts", token),
        api.get<Routine[]>("/routines", token),
        api.get<Exercise[]>("/exercises", token),
        api.get<MuscleGroup[]>("/muscle-groups", token),
      ]);
    setUser(userResult);
    sessionStorage.setItem("sklira-user", JSON.stringify(userResult));
    setWorkouts(workoutResult);
    setRoutines(routineResult);
    setExercises(exerciseResult);
    setMuscleGroups(muscleGroupResult);
    setActiveWorkout(workoutResult.find((workout) => !workout.ended_at) ?? null);
    setPageError("");
  }, [token]);

  useEffect(() => {
    if (!token) {
      setIsLoading(false);
      return;
    }
    let isCurrent = true;
    setIsLoading(true);
    setPageError("");
    Promise.all([
      api.get<User>("/users/me", token),
      api.get<Workout[]>("/workouts", token),
      api.get<Routine[]>("/routines", token),
      api.get<Exercise[]>("/exercises", token),
      api.get<MuscleGroup[]>("/muscle-groups", token),
    ])
      .then(([userResult, workoutResult, routineResult, exerciseResult, muscleGroupResult]) => {
        if (!isCurrent) return;
        setUser(userResult);
        sessionStorage.setItem("sklira-user", JSON.stringify(userResult));
        setWorkouts(workoutResult);
        setRoutines(routineResult);
        setExercises(exerciseResult);
        setMuscleGroups(muscleGroupResult);
        setActiveWorkout(workoutResult.find((workout) => !workout.ended_at) ?? null);
      })
      .catch((loadError: unknown) => {
        if (!isCurrent) return;
        setPageError(loadError instanceof Error ? loadError.message : "Could not load your training data.");
      })
      .finally(() => {
        if (isCurrent) setIsLoading(false);
      });
    return () => {
      isCurrent = false;
    };
  }, [token]);

  function showSuccess(message: string) {
    setToast({ message, kind: "success" });
  }

  async function refreshAfterChange() {
    await refreshData();
  }

  async function retryLoading() {
    setIsLoading(true);
    setPageError("");
    try {
      await refreshData();
    } catch (loadError) {
      setPageError(loadError instanceof Error ? loadError.message : "Could not load your training data.");
    } finally {
      setIsLoading(false);
    }
  }

  async function startWorkout(routineId?: Id) {
    if (!token) return;
    if (activeWorkout) {
      setScreen("workout");
      showSuccess("Continue your current workout before starting another.");
      return;
    }
    setPageError("");
    try {
      const newWorkout = await api.post<Workout>(
        "/workouts",
        token,
        routineId ? { routine_id: routineId } : {},
      );
      setActiveWorkout(newWorkout);
      setScreen("workout");
      showSuccess("Workout started. Have a good session.");
    } catch (startError) {
      setToast({
        message: startError instanceof Error ? startError.message : "Could not start a workout.",
        kind: "error",
      });
    }
  }

  async function finishWorkout() {
    if (!token || !activeWorkout) return;
    await api.post(`/workouts/${activeWorkout.id}/finish`, token, {
      save_order_to_routine: false,
    });
    setActiveWorkout(null);
    setScreen("history");
    await refreshAfterChange();
    showSuccess("Workout saved to your history.");
  }

  async function addExerciseToWorkout(exerciseId: Id) {
    if (!token || !activeWorkout) return;
    const position =
      Math.max(0, ...activeWorkout.workout_exercises.map((item) => item.position)) + 1;
    await api.post(`/workouts/${activeWorkout.id}/exercises`, token, {
      exercise_id: exerciseId,
      position,
    });
    await refreshAfterChange();
    showSuccess("Exercise added to your workout.");
  }

  async function removeExerciseFromWorkout(workoutExerciseId: Id) {
    if (!token || !activeWorkout) return;
    await api.delete(
      `/workouts/${activeWorkout.id}/exercises/${workoutExerciseId}`,
      token,
    );
    await refreshAfterChange();
    showSuccess("Exercise removed.");
  }

  async function addSet(workoutExerciseId: Id, data: NewSetData) {
    if (!token) return;
    await api.post(`/workout-exercises/${workoutExerciseId}/sets`, token, data);
    await refreshAfterChange();
  }

  async function updateSet(setId: Id, data: UpdatedSetData) {
    if (!token) return;
    await api.patch(`/sets/${setId}`, token, data);
    await refreshAfterChange();
    showSuccess("Set updated.");
  }

  async function deleteSet(setId: Id) {
    if (!token) return;
    await api.delete(`/sets/${setId}`, token);
    await refreshAfterChange();
    showSuccess("Set removed.");
  }

  async function createRoutine(name: string, exerciseIds: Id[]) {
    if (!token) return;
    const routine = await api.post<Routine>("/routines", token, { name });
    for (const [index, exerciseId] of exerciseIds.entries()) {
      await api.post(`/routines/${routine.id}/exercises`, token, {
        exercise_id: exerciseId,
        position: index + 1,
      });
    }
    await refreshAfterChange();
    showSuccess("Routine created.");
  }

  async function renameRoutine(routineId: Id, name: string) {
    if (!token) return;
    await api.patch(`/routines/${routineId}`, token, { name });
    await refreshAfterChange();
    showSuccess("Routine renamed.");
  }

  async function deleteRoutine(routineId: Id) {
    if (!token) return;
    await api.delete(`/routines/${routineId}`, token);
    await refreshAfterChange();
    showSuccess("Routine deleted.");
  }

  async function saveExercise(
    exerciseId: Id | null,
    name: string,
    muscleTargets: { muscle_group_id: Id; role: "primary" | "secondary" }[],
  ): Promise<Exercise> {
    if (!token) throw new Error("Please sign in before saving an exercise.");
    const body = { name, muscle_targets: muscleTargets };
    let savedExercise: Exercise;
    if (exerciseId) {
      savedExercise = await api.patch<Exercise>(`/exercises/${exerciseId}`, token, body);
    } else {
      savedExercise = await api.post<Exercise>("/exercises", token, body);
    }
    await refreshAfterChange();
    showSuccess(exerciseId ? "Exercise updated." : "Exercise added.");
    return savedExercise;
  }

  async function deleteExercise(exerciseId: Id) {
    if (!token) return;
    await api.delete(`/exercises/${exerciseId}`, token);
    await refreshAfterChange();
    showSuccess("Exercise deleted.");
  }

  async function saveWorkoutAsRoutine(workoutId: Id, name: string) {
    if (!token) return;
    await api.post(`/workouts/${workoutId}/save-as-routine`, token, { name });
    await refreshAfterChange();
    showSuccess("Routine saved from your workout.");
  }

  async function deleteWorkout(workoutId: Id) {
    if (!token) return;
    await api.delete(`/workouts/${workoutId}`, token);
    await refreshAfterChange();
    showSuccess("Workout removed from history.");
  }

  function logout() {
    sessionStorage.removeItem("sklira-token");
    sessionStorage.removeItem("sklira-user");
    setToken(null);
    setUser(null);
    setWorkouts([]);
    setRoutines([]);
    setExercises([]);
    setMuscleGroups([]);
    setActiveWorkout(null);
    setScreen("today");
    setPageError("");
    setToast(null);
  }

  function authenticated(tokenValue: string, userValue: User) {
    sessionStorage.setItem("sklira-token", tokenValue);
    sessionStorage.setItem("sklira-user", JSON.stringify(userValue));
    setIsLoading(true);
    setToken(tokenValue);
    setUser(userValue);
    setScreen("today");
  }

  if (!token) {
    return <LoginScreen onAuthenticated={authenticated} />;
  }

  if (isLoading || !user) {
    return (
      <main className="loading-screen">
        <span className="brand-mark"><span className="spinner" /></span>
        <p>{pageError || "Loading your training..."}</p>
        {pageError && <button className="button button-secondary" onClick={() => void retryLoading()} type="button">Try again</button>}
        {pageError && <button className="text-button" onClick={logout} type="button">Sign out</button>}
      </main>
    );
  }

  const section: AppSection = screen === "workout" ? "today" : screen;
  const content =
    screen === "workout" && activeWorkout ? (
      <ActiveWorkoutPage
        exercises={exercises}
        muscleGroups={muscleGroups}
        onAddExercise={addExerciseToWorkout}
        onAddSet={addSet}
        onCreateExercise={saveExercise}
        onDeleteSet={deleteSet}
        onExit={() => setScreen("today")}
        onFinish={finishWorkout}
        onRemoveExercise={removeExerciseFromWorkout}
        onUpdateSet={updateSet}
        workout={activeWorkout}
        workoutHistory={workouts}
      />
    ) : screen === "routines" ? (
      <RoutinesPage
        exercises={exercises}
        onCreate={createRoutine}
        onDelete={deleteRoutine}
        onRename={renameRoutine}
        onStart={(routineId) => void startWorkout(routineId)}
        routines={routines}
      />
    ) : screen === "exercises" ? (
      <ExerciseLibraryPage
        exercises={exercises}
        muscleGroups={muscleGroups}
        onDelete={deleteExercise}
        onSave={saveExercise}
      />
    ) : screen === "history" ? (
      <WorkoutHistoryPage
        onDelete={deleteWorkout}
        onSaveAsRoutine={saveWorkoutAsRoutine}
        workouts={workouts}
      />
    ) : (
      <TodayPage
        activeWorkout={activeWorkout}
        onContinueWorkout={() => setScreen("workout")}
        onNavigate={setScreen}
        onStartWorkout={(routineId) => void startWorkout(routineId)}
        routines={routines}
        workouts={workouts}
      />
    );

  return (
    <AppShell
      focused={screen === "workout"}
      onLogout={logout}
      onNavigate={setScreen}
      onToggleTheme={() => setTheme(theme === "dark" ? "light" : "dark")}
      section={section}
      theme={theme}
      user={user}
    >
      {pageError && (
        <div className="page-alert" role="alert">
          <span>{pageError}</span>
          <button className="text-button" onClick={() => void retryLoading()} type="button">Retry</button>
        </div>
      )}
      {content}
      {toast && (
        <Toast
          kind={toast.kind}
          message={toast.message}
          onDismiss={() => setToast(null)}
        />
      )}
    </AppShell>
  );
}
