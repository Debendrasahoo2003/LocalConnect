"use client";

import { useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { motion, AnimatePresence } from "framer-motion";
import { CheckCircle2, XCircle, Lock } from "lucide-react";

import { resetPasswordSchema, type ResetPasswordFormData } from "@/lib/validations";
import { routes } from "@/config";
import { useResetPassword } from "@/hooks/use-auth";
import { AuthFormWrapper } from "@/components/forms/auth-form-wrapper";
import { PasswordInput } from "@/components/forms/password-input";
import { Button } from "@/components/ui/button";

export default function ResetPasswordPage() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token") || "";

  const resetPassword = useResetPassword();
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<ResetPasswordFormData>({
    resolver: zodResolver(resetPasswordSchema),
    defaultValues: {
      token,
      password: "",
      confirmPassword: "",
    },
  });

  const passwordValue = watch("password");
  const confirmPasswordValue = watch("confirmPassword");
  const passwordReg = register("password");
  const confirmPasswordReg = register("confirmPassword");

  async function onSubmit(data: ResetPasswordFormData) {
    if (!token) {
      setFormError("Invalid or missing reset token. Please request a new password reset.");
      return;
    }

    setIsLoading(true);
    setFormError(null);

    try {
      await resetPassword.mutateAsync({
        token: data.token,
        password: data.password,
        confirm_password: data.confirmPassword,
      });
      setIsSubmitted(true);
    } catch (err) {
      setFormError(
        (err as { response?: { data?: { message?: string } } })?.response?.data
          ?.message || "Failed to reset password. The link may be invalid or expired."
      );
    } finally {
      setIsLoading(false);
    }
  }

  if (!token) {
    return (
      <AuthFormWrapper
        title="Invalid link"
        error="This password reset link is invalid or missing. Please request a new one."
        footer={
          <Link
            href={routes.forgotPassword}
            className="font-medium text-primary hover:underline"
          >
            Request new reset link
          </Link>
        }
      >
        <div className="text-center">
          <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-destructive/10">
            <XCircle className="h-8 w-8 text-destructive" />
          </div>
          <p className="mt-4 text-sm text-muted-foreground">
            This link is invalid. Please request a new password reset.
          </p>
        </div>
      </AuthFormWrapper>
    );
  }

  return (
    <AuthFormWrapper
      title="Set new password"
      subtitle="Enter your new password below"
      error={formError}
      onClearError={() => setFormError(null)}
      isLoading={isLoading}
      footer={
        isSubmitted ? undefined : (
          <Link
            href={routes.login}
            className="inline-flex items-center gap-1.5 font-medium text-primary hover:underline"
          >
            Back to sign in
          </Link>
        )
      }
    >
      <AnimatePresence mode="wait">
        {!isSubmitted ? (
          <motion.form
            key="form"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
            onSubmit={handleSubmit(onSubmit)}
            className="space-y-4"
          >
            <input type="hidden" {...register("token")} />

            <PasswordInput
              label="New password"
              placeholder="Enter your new password"
              error={errors.password?.message}
              value={passwordValue || ""}
              onChange={passwordReg.onChange}
              onBlur={passwordReg.onBlur}
              name={passwordReg.name}
              inputRef={passwordReg.ref}
              showStrength
            />

            <PasswordInput
              label="Confirm new password"
              placeholder="Re-enter your new password"
              error={errors.confirmPassword?.message}
              value={confirmPasswordValue || ""}
              onChange={confirmPasswordReg.onChange}
              onBlur={confirmPasswordReg.onBlur}
              name={confirmPasswordReg.name}
              inputRef={confirmPasswordReg.ref}
              showStrength={false}
            />

            <Button
              type="submit"
              size="xl"
              className="w-full"
              loading={isLoading}
              disabled={isLoading}
            >
              <Lock className="h-4 w-4" />
              Reset password
            </Button>
          </motion.form>
        ) : (
          <motion.div
            key="success"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-4 text-center"
          >
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: "spring", stiffness: 200, damping: 15 }}
              className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-success/10"
            >
              <CheckCircle2 className="h-8 w-8 text-success" />
            </motion.div>
            <h2 className="text-lg font-semibold">Password reset successful</h2>
            <p className="text-sm text-muted-foreground">
              Your password has been reset successfully. You can now sign in with your new
              password.
            </p>
            <Button
              size="xl"
              className="w-full mt-2"
              asChild
            >
              <Link href={routes.login}>Sign in with new password</Link>
            </Button>
          </motion.div>
        )}
      </AnimatePresence>
    </AuthFormWrapper>
  );
}
