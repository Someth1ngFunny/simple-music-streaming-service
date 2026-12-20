"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { GuestOnly } from "@/components/Guard";
import { useAuth } from "@/lib/auth";

export default function LoginPage() {
  const { login } = useAuth();
  const router = useRouter();
  const [error, setError] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      await login(form.get("email"), form.get("password"));
      router.push("/");
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <GuestOnly>
      <h1>Log in</h1>
      <form className="form" onSubmit={handleSubmit}>
        <label>
          Email
          <input name="email" type="email" required autoComplete="email" />
        </label>
        <label>
          Password
          <input name="password" type="password" required autoComplete="current-password" />
        </label>
        {error && <p className="error">{error}</p>}
        <button className="primary">Log in</button>
        <p className="muted">
          No account? <Link href="/register">Register</Link>
        </p>
      </form>
    </GuestOnly>
  );
}
