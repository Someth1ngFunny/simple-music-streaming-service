"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { RequireAuth } from "@/components/Guard";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useApi } from "@/lib/useApi";

function useAction() {
  const [message, setMessage] = useState(null);
  async function run(action, success) {
    try {
      await action();
      setMessage({ ok: true, text: success });
    } catch (e) {
      setMessage({ ok: false, text: e.message });
    }
  }
  const view = message && <p className={message.ok ? "muted" : "error"}>{message.text}</p>;
  return [run, view];
}

function Profile() {
  const { user, refresh } = useAuth();
  const [run, message] = useAction();

  function save(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    run(async () => {
      await api("/users/me", {
        method: "PATCH",
        json: { email: form.get("email"), username: form.get("username") },
      });
      await refresh();
    }, "Saved");
  }

  return (
    <form className="form card" onSubmit={save}>
      <h2>Profile</h2>
      <label>
        Email
        <input name="email" type="email" defaultValue={user.email} required />
      </label>
      <label>
        Username
        <input name="username" defaultValue={user.username} required minLength={3} />
      </label>
      {message}
      <button className="primary">Save</button>
    </form>
  );
}

function Password() {
  const [run, message] = useAction();

  function change(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    run(async () => {
      await api("/auth/password", {
        method: "PUT",
        json: { old_password: data.get("old"), new_password: data.get("new") },
      });
      form.reset();
    }, "Password changed, other devices were logged out");
  }

  return (
    <form className="form card" onSubmit={change}>
      <h2>Password</h2>
      <label>
        Current password
        <input name="old" type="password" required autoComplete="current-password" />
      </label>
      <label>
        New password
        <input name="new" type="password" required minLength={8} autoComplete="new-password" />
      </label>
      {message}
      <button className="primary">Change password</button>
    </form>
  );
}

function Sessions() {
  const sessions = useApi("/auth/sessions");
  const [run, message] = useAction();

  return (
    <div className="card">
      <h2>Active sessions</h2>
      {message}
      {sessions.data?.map((s) => (
        <div key={s.id} className="row" style={{ marginBottom: "0.5rem" }}>
          <span>
            {s.user_agent || "Unknown device"} · {s.ip} · last seen{" "}
            {new Date(s.last_seen).toLocaleString()}
          </span>
          {s.current ? (
            <strong>(this device)</strong>
          ) : (
            <button
              onClick={() =>
                run(async () => {
                  await api(`/auth/sessions/${s.id}`, { method: "DELETE" });
                  sessions.reload();
                }, "Session ended")
              }
            >
              End
            </button>
          )}
        </div>
      ))}
      <button
        onClick={() =>
          run(async () => {
            await api("/auth/sessions", { method: "DELETE" });
            sessions.reload();
          }, "Logged out everywhere else")
        }
      >
        Log out other devices
      </button>
    </div>
  );
}

function DeleteAccount() {
  const { forget } = useAuth();
  const router = useRouter();
  const [run, message] = useAction();

  function remove(event) {
    event.preventDefault();
    const password = new FormData(event.currentTarget).get("password");
    if (!confirm("Delete your account permanently?")) return;
    run(async () => {
      await api("/auth/account", { method: "DELETE", json: { password } });
      forget();
      router.push("/register");
    }, "Account deleted");
  }

  return (
    <form className="form card" onSubmit={remove}>
      <h2>Delete account</h2>
      <label>
        Password
        <input name="password" type="password" required autoComplete="current-password" />
      </label>
      {message}
      <button className="danger">Delete account</button>
    </form>
  );
}

export default function AccountPage() {
  return (
    <RequireAuth>
      <h1>Account</h1>
      <Profile />
      <Password />
      <Sessions />
      <DeleteAccount />
    </RequireAuth>
  );
}
