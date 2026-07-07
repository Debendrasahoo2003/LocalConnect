"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import { signupSchema, type SignupFormData } from "@/lib/validations";
import { routes } from "@/config";
import { useAuth } from "@/providers/auth-provider";
import { AuthFormWrapper } from "@/components/forms/auth-form-wrapper";
import { PasswordInput } from "@/components/forms/password-input";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { User, Mail } from "lucide-react";

export default function SignupPage() {
  const router = useRouter();
  const { signup, error: authError, clearError } = useAuth();

  const [isLoading, setIsLoading] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<SignupFormData>({
    resolver: zodResolver(signupSchema),
    defaultValues: {
      firstName: "",
      lastName: "",
      email: "",
      password: "",
      confirmPassword: "",
      agreeToTerms: false as unknown as true,
    },
  });

  const passwordValue = watch("password");
  const confirmPasswordValue = watch("confirmPassword");
  const passwordReg = register("password");
  const confirmPasswordReg = register("confirmPassword");
  const displayError = formError || authError;

  async function onSubmit(data: SignupFormData) {
    setIsLoading(true);
    setFormError(null);
    clearError();

    try {
      await signup({
        first_name: data.firstName,
        last_name: data.lastName,
        email: data.email,
        password: data.password,
      });
      router.push(routes.verifyEmail);
    } catch (err) {
      const message =
        (err as { response?: { data?: { message?: string } } })?.response?.data
          ?.message || "Signup failed. Please try again.";
      setFormError(message);
    } finally {
      setIsLoading(false);
    }
  }

  async function handleGoogleSignup() {
    try {
      const callbackUrl = `${window.location.origin}/auth/callback`;
      window.location.href = `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/auth/google?redirect=${encodeURIComponent(callbackUrl)}`;
    } catch {
      setFormError("Google sign-up failed. Please try again.");
    }
  }

  return (
    <AuthFormWrapper
      title="Create your account"
      subtitle="Join your neighborhood community"
      error={displayError}
      onClearError={() => {
        setFormError(null);
        clearError();
      }}
      isLoading={isLoading}
      showSocial
      onGoogleClick={handleGoogleSignup}
      footer={
        <span>
          Already have an account?{" "}
          <Link
            href={routes.login}
            className="font-semibold text-primary hover:underline"
          >
            Sign in
          </Link>
        </span>
      }
    >
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Input
            label="First name"
            type="text"
            placeholder="John"
            error={errors.firstName?.message}
            icon={<User className="h-4 w-4" />}
            {...register("firstName")}
          />
          <Input
            label="Last name"
            type="text"
            placeholder="Doe"
            error={errors.lastName?.message}
            icon={<User className="h-4 w-4" />}
            {...register("lastName")}
          />
        </div>

        <Input
          label="Email"
          type="email"
          placeholder="you@example.com"
          error={errors.email?.message}
          icon={<Mail className="h-4 w-4" />}
          {...register("email")}
        />

        <PasswordInput
          label="Password"
          placeholder="Create a strong password"
          error={errors.password?.message}
          value={passwordValue || ""}
          onChange={passwordReg.onChange}
          onBlur={passwordReg.onBlur}
          name={passwordReg.name}
          inputRef={passwordReg.ref}
          showStrength
        />

        <PasswordInput
          label="Confirm password"
          placeholder="Re-enter your password"
          error={errors.confirmPassword?.message}
          value={confirmPasswordValue || ""}
          onChange={confirmPasswordReg.onChange}
          onBlur={confirmPasswordReg.onBlur}
          name={confirmPasswordReg.name}
          inputRef={confirmPasswordReg.ref}
          showStrength={false}
        />

        <label className="flex items-start gap-3 text-sm">
          <input
            type="checkbox"
            className="mt-0.5 h-4 w-4 rounded border-input text-primary focus:ring-primary"
            {...register("agreeToTerms")}
          />
          <span className="text-muted-foreground">
            I agree to the{" "}
            <Link
              href="/terms"
              className="font-medium text-primary hover:underline"
            >
              Terms of Service
            </Link>{" "}
            and{" "}
            <Link
              href="/privacy"
              className="font-medium text-primary hover:underline"
            >
              Privacy Policy
            </Link>
          </span>
        </label>
        {errors.agreeToTerms && (
          <p className="text-sm text-destructive" role="alert">
            {errors.agreeToTerms.message}
          </p>
        )}

        <Button
          type="submit"
          size="xl"
          className="w-full"
          loading={isLoading}
          disabled={isLoading}
        >
          Create account
        </Button>
      </form>
    </AuthFormWrapper>
  );
}
