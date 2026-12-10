import { createContext, useContext, useEffect, useState, ReactNode } from "react";
import { apiFetch } from "../lib/api";

export type UserRole = "FARMER" | "FPO_MANAGER" | "BUYER" | "TRANSPORTER" | "ADMIN";

export interface AuthUser {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  phone: string | null;
  role: UserRole;
  preferred_language: "en" | "ta" | "hi";
  is_verified: boolean;
}

interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = async () => {
    const token = localStorage.getItem("crophive_access_token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiFetch<AuthUser>("/auth/me/");
      setUser(me);
    } catch {
      localStorage.removeItem("crophive_access_token");
      localStorage.removeItem("crophive_refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void refreshUser();
  }, []);

  const login = async (username: string, password: string) => {
    const tokens = await apiFetch<{ access: string; refresh: string }>("/auth/token/", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
    localStorage.setItem("crophive_access_token", tokens.access);
    localStorage.setItem("crophive_refresh_token", tokens.refresh);
    await refreshUser();
  };

  const logout = () => {
    localStorage.removeItem("crophive_access_token");
    localStorage.removeItem("crophive_refresh_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
