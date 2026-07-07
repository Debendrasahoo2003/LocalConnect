"use client";

import { useState } from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { motion, AnimatePresence } from "framer-motion";
import { Mail, CheckCircle2, ArrowLeft } from "lucide-react";

import { forgotPasswordSchema, type ForgotPasswordFormData } from "@/lib/validations";
import { routes } from "@/config";
import { useForgotPassword } from "@/hooks/use-auth";
import { AuthFormWrapper } from "@/components/forms/auth-form-wrapper";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function ForgotPasswordPage() {
  const forgotPassword = useForgotPassword();
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [submittedEmail, setSubmittedEmail] = useState("");
  const [formError, setFormError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotPasswordFormData>({
    resolver: zodResolver(forgotPasswordSchema),
    defaultValues: { email: "" },
  });

  async function onSubmit(data: ForgotPasswordFormData) {
    setIsLoading(true);
    setFormError(null);

    try {
      await forgotPassword.mutateAsync(data.email);
      setSubmittedEmail(data.email);
      setIsSubmitted(true);
    } catch (err) {
      setFormError(
        (err as { response?: { data?: { message?: string } } })?.response?.data
          ?.message || "Failed to send reset email. Please try again."
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <AuthFormWrapper
      title="Reset your password"
      subtitle={isSubmitted ? undefined : "Enter your email and we'll send you a reset link"}
      error={formError}
      onClearError={() => setFormError(null)}
      isLoading={isLoading}
      footer={
        <Link
          href={routes.login}
          className="inline-flex items-center gap-1.5 font-medium text-primary hover:underline"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to sign in
        </Link>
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
            <Input
              label="Email address"
              type="email"
              placeholder="you@example.com"
              error={errors.email?.message}
              icon={<Mail className="h-4 w-4" />}
              {...register("email")}
            />

            <Button
              type="submit"
              size="xl"
              className="w-full"
              loading={isLoading}
              disabled={isLoading}
            >
              Send reset link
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
            <h2 className="text-lg font-semibold">Check your email</h2>
            <p className="text-sm text-muted-foreground">
              We sent a password reset link to{" "}
              <span className="font-medium text-foreground">{submittedEmail}</span>
            </p>
            <p className="text-xs text-muted-foreground">
              If you don&apos;t see the email, check your spam folder or try again.
            </p>
            <Button
              variant="outline"
              size="lg"
              className="w-full mt-2"
              onClick={() => {
                setIsSubmitted(false);
                forgotPassword.reset();
              }}
            >
              Send again
            </Button>
          </motion.div>
        )}
      </AnimatePresence>
    </AuthFormWrapper>
  );
}
