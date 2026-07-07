"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiPost, apiPut } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import type { User, AuthTokens, APIResponse } from "@/types";

export function useCurrentUser() {
  return useQuery({
    queryKey: ["current-user"],
    queryFn: () => apiGet<{ user: User }>("/auth/me"),
    staleTime: 5 * 60 * 1000,
    retry: false,
  });
}

export function useSession() {
  const { user, isAuthenticated, isLoading } = useAuth();
  return { user, isAuthenticated, isLoading };
}

export function useLogin() {
  const queryClient = useQueryClient();
  const { login } = useAuth();

  return useMutation({
    mutationFn: ({
      email,
      password,
    }: {
      email: string;
      password: string;
    }) => login(email, password),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["current-user"] });
    },
  });
}

export function useSignup() {
  const queryClient = useQueryClient();
  const { signup } = useAuth();

  return useMutation({
    mutationFn: (data: {
      first_name: string;
      last_name: string;
      email: string;
      password: string;
    }) => signup(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["current-user"] });
    },
  });
}

export function useLogout() {
  const queryClient = useQueryClient();
  const { logout } = useAuth();

  return useMutation({
    mutationFn: () => logout(),
    onSuccess: () => {
      queryClient.clear();
    },
  });
}

export function useGoogleLogin() {
  return useMutation({
    mutationFn: (token: string) =>
      apiPost<{ user: User; tokens: AuthTokens }>("/auth/google", {
        token,
      }),
  });
}

export function useVerifyEmail() {
  return useMutation({
    mutationFn: (token: string) =>
      apiPost<APIResponse<null>>("/auth/verify-email", { token }),
  });
}

export function useForgotPassword() {
  return useMutation({
    mutationFn: (email: string) =>
      apiPost<APIResponse<null>>("/auth/forgot-password", { email }),
  });
}

export function useResetPassword() {
  return useMutation({
    mutationFn: (data: {
      token: string;
      password: string;
      confirm_password: string;
    }) => apiPost<APIResponse<null>>("/auth/reset-password", data),
  });
}

export function useUpdateProfile() {
  const queryClient = useQueryClient();
  const { updateUser } = useAuth();

  return useMutation({
    mutationFn: (data: FormData) =>
      apiPut<{ user: User }>("/auth/profile", data, true),
    onSuccess: (response) => {
      updateUser(response.user);
      queryClient.invalidateQueries({ queryKey: ["current-user"] });
    },
  });
}

export function useChangePassword() {
  return useMutation({
    mutationFn: (data: {
      current_password: string;
      new_password: string;
    }) => apiPost<APIResponse<null>>("/auth/change-password", data),
  });
}

export function useDeleteAccount() {
  const queryClient = useQueryClient();
  const { logout } = useAuth();

  return useMutation({
    mutationFn: () => apiPost<APIResponse<null>>("/auth/delete-account"),
    onSuccess: () => {
      queryClient.clear();
      logout();
    },
  });
}
