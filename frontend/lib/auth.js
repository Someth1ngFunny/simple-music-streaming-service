"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";

import { api } from "./api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [state, setState] = useState({ user: null, loading: true });

  const refresh = useCallback(async () => {
    try {
      setState({ user: await api("/users/me"), loading: false });
    } catch {
      setState({ user: null, loading: false });
    }
  }, []);

  useEffect(() => {
    let cancelled = false;
    api("/users/me").then(
      (user) => !cancelled && setState({ user, loading: false }),
      () => !cancelled && setState({ user: null, loading: false }),
    );
    return () => {
      cancelled = true;
    };
  }, []);

  const value = {
    ...state,
    refresh,
    login: async (email, password) => {
      const user = await api("/auth/sessions", { method: "POST", json: { email, password } });
      setState({ user, loading: false });
    },
    register: async (email, username, password) => {
      const user = await api("/auth/register", {
        method: "POST",
        json: { email, username, password },
      });
      setState({ user, loading: false });
    },
    logout: async () => {
      await api("/auth/sessions/current", { method: "DELETE" }).catch(() => {});
      setState({ user: null, loading: false });
    },
    forget: () => setState({ user: null, loading: false }),
  };

  return <AuthContext value={value}>{children}</AuthContext>;
}

export function useAuth() {
  return useContext(AuthContext);
}
