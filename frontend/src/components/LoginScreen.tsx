import { useState, type FormEvent } from "react";
import { Activity, ArrowRight } from "lucide-react";
import { api, login } from "../lib/api";
import type { AuthToken, User } from "../types";

interface LoginScreenProps {
  onAuthenticated: (token: string, user: User) => void;
}

export function LoginScreen({ onAuthenticated }: LoginScreenProps) {
  const [isRegistering, setIsRegistering] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsSubmitting(true);

    try {
      if (isRegistering) {
        await api.post<User>("/users", "", {
          email,
          plain_password: password,
          name: name.trim() || null,
        });
      }

      const result: AuthToken = await login(email, password);
      const user = await api.get<User>("/users/me", result.access_token);
      onAuthenticated(result.access_token, user);
    } catch (submitError) {
      setError(
        submitError instanceof Error
          ? submitError.message
          : "Unable to sign in right now.",
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-panel">
        <a aria-label="Sklira home" className="brand-lockup" href="/">
          <span className="brand-mark">
            <Activity size={21} strokeWidth={2.2} />
          </span>
          <span>sklira</span>
        </a>
        <p className="eyebrow">TRACK WITH SKLIRA</p>
        <h1>{isRegistering ? "Your progress starts here." : "Good training starts here."}</h1>

        <form className="form-stack" onSubmit={submit}>
          {isRegistering && (
            <label className="field">
              <span>Name <span className="subtle">(optional)</span></span>
              <input
                autoComplete="name"
                maxLength={100}
                onChange={(event) => setName(event.target.value)}
                placeholder="How should we address you?"
                value={name}
              />
            </label>
          )}
          <label className="field">
            <span>Email</span>
            <input
              autoComplete="email"
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@example.com"
              required
              type="email"
              value={email}
            />
          </label>
          <label className="field">
            <span>Password</span>
            <input
              autoComplete={isRegistering ? "new-password" : "current-password"}
              minLength={isRegistering ? 8 : undefined}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="At least 8 characters"
              required
              type="password"
              value={password}
            />
          </label>
          {error && <p className="form-error" role="alert">{error}</p>}
          <button className="button button-primary button-wide" disabled={isSubmitting}>
            {isSubmitting
              ? "Please wait…"
              : isRegistering
                ? "Create your account"
                : "Sign in"}
            {!isSubmitting && <ArrowRight size={17} />}
          </button>
        </form>

        <p className="auth-switch">
          {isRegistering ? "Already have an account?" : "New to Sklira?"}{" "}
          <button
            className="text-button"
            onClick={() => {
              setIsRegistering(!isRegistering);
              setError("");
            }}
            type="button"
          >
            {isRegistering ? "Sign in" : "Create an account"}
          </button>
        </p>
      </section>
      <aside className="auth-aside">
        <div className="aside-orbit" aria-hidden="true">
          <span className="orbit orbit-one" />
          <span className="orbit orbit-two" />
          <span className="orbit-center"><Activity size={36} /></span>
        </div>
        <p className="aside-quote">
          “It starts as a goal, turns into a purpose, fulfilled with intent, ends in results.”
        </p>
      </aside>
    </main>
  );
}
