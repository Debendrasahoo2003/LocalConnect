"use client";

import {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
  type ReactNode,
} from "react";
import { useRouter, usePathname } from "next/navigation";
import type { User, AuthTokens } from "@/types";
import { apiPost, apiGet } from "@/lib/api-client";
import { routes } from "@/config";

interface AuthContextType {
  user: User | null;
  tokens: AuthTokens | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  signup: (data: {
    first_name: string;
    last_name: string;
    email: string;
    password: string;
  }) => Promise<void>;
  logout: () => Promise<void>;
  updateUser: (user: User) => void;
  clearError: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const publicPaths = [
  "/auth/login",
  "/auth/signup",
  "/auth/forgot-password",
  "/auth/reset-password",
  "/auth/verify-email",
  "/",
  "/about",
  "/privacy",
  "/terms",
  "/help",
];

export function AuthProvider({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [user, setUser] = useState<User | null>(null);
  const [tokens, setTokens] = useState<AuthTokens | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const isPublicPath = publicPaths.some(
    (path) => pathname === path || pathname.startsWith("/auth/")
  );

  const checkSession = useCallback(async () => {
    const accessToken = localStorage.getItem("access_token");
    if (!accessToken) {
      setIsLoading(false);
      if (!isPublicPath) {
        router.push(routes.login);
      }
      return;
    }

    try {
      const response = await apiGet<{ user: User }>("/auth/me");
      setUser(response.user);
      setTokens({
        access_token: accessToken,
        refresh_token: localStorage.getItem("refresh_token") || "",
        expires_in: 3600,
        token_type: "bearer",
      });
    } catch {
      try {
        const refreshToken = localStorage.getItem("refresh_token");
        if (refreshToken) {
          const response = await apiPost<{
            access_token: string;
            refresh_token: string;
          }>("/auth/refresh", { refresh_token: refreshToken });
          localStorage.setItem("access_token", response.access_token);
          localStorage.setItem("refresh_token", response.refresh_token);
          const userResponse = await apiGet<{ user: User }>("/auth/me");
          setUser(userResponse.user);
          setTokens({
            access_token: response.access_token,
            refresh_token: response.refresh_token,
            expires_in: 3600,
            token_type: "bearer",
          });
        } else {
          throw new Error("No refresh token");
        }
      } catch {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        setUser(null);
        setTokens(null);
        if (!isPublicPath) {
          router.push(routes.login);
        }
      }
    } finally {
      setIsLoading(false);
    }
  }, [router, isPublicPath]);

  useEffect(() => {
    checkSession();
  }, [checkSession]);

  const login = async (email: string, password: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await apiPost<{
        user: User;
        tokens: AuthTokens;
      }>("/auth/login", { email, password });
      const { user: userData, tokens: tokenData } = response;
      localStorage.setItem("access_token", tokenData.access_token);
      localStorage.setItem("refresh_token", tokenData.refresh_token);
      setUser(userData);
      setTokens(tokenData);
      router.push(routes.feed);
    } catch (err) {
      const message =
        (err as { response?: { data?: { message?: string } } })?.response?.data
          ?.message || "Login failed";
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  };

  const signup = async (data: {
    first_name: string;
    last_name: string;
    email: string;
    password: string;
  }) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await apiPost<{
        user: User;
        tokens: AuthTokens;
      }>("/auth/signup", data);
      const { user: userData, tokens: tokenData } = response;
      localStorage.setItem("access_token", tokenData.access_token);
      localStorage.setItem("refresh_token", tokenData.refresh_token);
      setUser(userData);
      setTokens(tokenData);
      router.push(routes.feed);
    } catch (err) {
      const message =
        (err as { response?: { data?: { message?: string } } })?.response?.data
          ?.message || "Signup failed";
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  };

  const logout = async () => {
    try {
      await apiPost("/auth/logout", {});
    } catch {
      // Proceed with local logout
    } finally {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      setUser(null);
      setTokens(null);
      router.push(routes.login);
    }
  };

  const updateUser = (updatedUser: User) => {
    setUser(updatedUser);
  };

  const clearError = () => setError(null);

  return (
    <AuthContext.Provider
      value={{
        user,
        tokens,
        isAuthenticated: !!user,
        isLoading,
        error,
        login,
        signup,
        logout,
        updateUser,
        clearError,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
