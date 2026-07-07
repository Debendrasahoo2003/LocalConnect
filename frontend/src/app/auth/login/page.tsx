"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { motion } from "framer-motion";

import { loginSchema, type LoginFormData } from "@/lib/validations";
import { routes } from "@/config";
import { useAuth } from "@/providers/auth-provider";
import { useGoogleLogin } from "@/hooks/use-auth";
import { AuthFormWrapper } from "@/components/forms/auth-form-wrapper";
import { PasswordInput } from "@/components/forms/password-input";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Mail, Lock } from "lucide-react";

export default function LoginPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { login, error: authError, clearError } = useAuth();
  const googleLogin = useGoogleLogin();

  const [isLoading, setIsLoading] = useState(false);
  const [isGoogleLoading, setIsGoogleLoading] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const redirectTo = searchParams.get("redirect") || routes.feed;

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
      rememberMe: false,
    },
  });

  const passwordValue = watch("password");
  const passwordReg = register("password");
  const displayError = formError || authError;

  async function onSubmit(data: LoginFormData) {
    setIsLoading(true);
    setFormError(null);
    clearError();

    try {
      await login(data.email, data.password);
      router.push(redirectTo);
    } catch (err) {
      const message =
        (err as { response?: { data?: { message?: string } } })?.response
          ?.data?.message || "Invalid email or password";
      setFormError(message);
    } finally {
      setIsLoading(false);
    }
  }

  async function handleGoogleLogin() {
    setIsGoogleLoading(true);
    setFormError(null);
    try {
      // Initiate Google OAuth redirect
      const callbackUrl = `${window.location.origin}/auth/callback`;
      window.location.href = `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/auth/google?redirect=${encodeURIComponent(callbackUrl)}`;
    } catch {
      setFormError("Google sign-in failed. Please try again.");
    } finally {
      setIsGoogleLoading(false);
    }
  }

  return (
    <AuthFormWrapper
      title="Welcome back"
      subtitle="Sign in to your LocalConnect account"
      error={displayError}
      onClearError={() => {
        setFormError(null);
        clearError();
      }}
      isLoading={isLoading}
      showSocial
      onGoogleClick={handleGoogleLogin}
      isGoogleLoading={isGoogleLoading}
      footer={
        <span>
          Don&apos;t have an account?{" "}
          <Link
            href={routes.signup}
            className="font-semibold text-primary hover:underline"
          >
            Sign up
          </Link>
        </span>
      }
    >
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <Input
          label="Email or username"
          type="text"
          placeholder="you@example.com"
          error={errors.email?.message}
          icon={<Mail className="h-4 w-4" />}
          {...register("email")}
        />

        <PasswordInput
          label="Password"
          placeholder="Enter your password"
          error={errors.password?.message}
          value={passwordValue || ""}
          onChange={passwordReg.onChange}
          onBlur={passwordReg.onBlur}
          name={passwordReg.name}
          inputRef={passwordReg.ref}
          showStrength={false}
        />

        <div className="flex items-center justify-between">
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              className="h-4 w-4 rounded border-input text-primary focus:ring-primary"
              {...register("rememberMe")}
            />
            <span className="text-muted-foreground">Remember me</span>
          </label>
          <Link
            href={routes.forgotPassword}
            className="text-sm font-medium text-primary hover:underline"
          >
            Forgot password?
          </Link>
        </div>

        <Button
          type="submit"
          size="xl"
          className="w-full"
          loading={isLoading}
          disabled={isLoading}
        >
          Sign in
        </Button>

        <div className="relative pt-2">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t" />
          </div>
          <div className="relative flex justify-center text-xs uppercase">
            <span className="bg-card px-2 text-muted-foreground">More options</span>
          </div>
        </div>

        <Button
          type="button"
          variant="outline"
          size="xl"
          className="w-full"
          onClick={() => router.push("/auth/otp")}
        >
          <Lock className="h-4 w-4" />
          Sign in with OTP
        </Button>
      </form>
    </AuthFormWrapper>
  );
}
