"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { GuestOnly } from "@/components/Guard";
import { useAuth } from "@/lib/auth";

export default function RegisterPage() {
  const { register } = useAuth();
  const router = useRouter();
  const [error, setError] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      await register(form.get("email"), form.get("username"), form.get("password"));
      router.push("/");
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <GuestOnly>
      <h1>Register</h1>
      <form className="form" onSubmit={handleSubmit}>
        <label>
          Email
          <input name="email" type="email" required autoComplete="email" />
        </label>
        <label>
          Username
          <input name="username" required minLength={3} maxLength={50} autoComplete="username" />
        </label>
        <label>
          Password
          <input
            name="password"
            type="password"
            required
            minLength={8}
            maxLength={128}
            autoComplete="new-password"
          />
        </label>
        {error && <p className="error">{error}</p>}
        <button className="primary">Create account</button>
        <p className="muted">
          Have an account? <Link href="/login">Log in</Link>
        </p>
      </form>
    </GuestOnly>
  );
}
