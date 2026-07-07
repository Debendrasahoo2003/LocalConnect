"use client";

import { useState, useCallback, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { Mail, Smartphone, ArrowLeft, ArrowRight } from "lucide-react";
import { useMutation } from "@tanstack/react-query";

import { routes } from "@/config";
import { apiPost } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import { AuthFormWrapper } from "@/components/forms/auth-form-wrapper";
import { OTPInput } from "@/components/forms/otp-input";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { emailSchema } from "@/lib/validations";

type Step = "email" | "otp";

export default function OTPPage() {
  const router = useRouter();
  const { login } = useAuth();

  const [step, setStep] = useState<Step>("email");
  const [email, setEmail] = useState("");
  const [emailError, setEmailError] = useState<string | null>(null);
  const [otpValue, setOtpValue] = useState<string[]>(Array(6).fill(""));
  const [otpError, setOtpError] = useState<string | null>(null);
  const [formError, setFormError] = useState<string | null>(null);
  const [isEmailLoading, setIsEmailLoading] = useState(false);
  const [isVerifyLoading, setIsVerifyLoading] = useState(false);
  const [resendCooldown, setResendCooldown] = useState(0);

  const requestOTP = useMutation({
    mutationFn: (emailAddr: string) =>
      apiPost<{ message: string }>("/auth/otp/request", { email: emailAddr }),
  });

  const verifyOTP = useMutation({
    mutationFn: (data: { email: string; otp: string }) =>
      apiPost<{ message: string }>("/auth/otp/verify", data),
  });

  useEffect(() => {
    let interval: ReturnType<typeof setInterval>;
    if (resendCooldown > 0) {
      interval = setInterval(() => {
        setResendCooldown((prev) => (prev <= 1 ? 0 : prev - 1));
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [resendCooldown]);

  const handleRequestOTP = useCallback(async () => {
    const result = emailSchema.safeParse(email);
    if (!result.success) {
      setEmailError(result.error.errors[0]?.message || "Invalid email");
      return;
    }

    setEmailError(null);
    setFormError(null);
    setIsEmailLoading(true);

    try {
      await requestOTP.mutateAsync(email);
      setStep("otp");
      setResendCooldown(60);
    } catch (err) {
      setFormError(
        (err as { response?: { data?: { message?: string } } })?.response?.data
          ?.message || "Failed to send OTP. Please try again."
      );
    } finally {
      setIsEmailLoading(false);
    }
  }, [email, requestOTP]);

  const handleVerifyOTP = useCallback(async () => {
    const otpString = otpValue.join("");
    if (otpString.length !== 6) {
      setOtpError("Please enter the complete 6-digit code");
      return;
    }

    setOtpError(null);
    setFormError(null);
    setIsVerifyLoading(true);

    try {
      await verifyOTP.mutateAsync({ email, otp: otpString });
      await login(email, otpString);
      router.push(routes.feed);
    } catch (err) {
      setOtpError(
        (err as { response?: { data?: { message?: string } } })?.response?.data
          ?.message || "Invalid OTP. Please try again."
      );
    } finally {
      setIsVerifyLoading(false);
    }
  }, [email, otpValue, verifyOTP, login, router]);

  const handleResendOTP = useCallback(async () => {
    if (resendCooldown > 0 || requestOTP.isPending) return;

    try {
      await requestOTP.mutateAsync(email);
      setResendCooldown(60);
      setOtpError(null);
    } catch {
      setFormError("Failed to resend OTP. Please try again.");
    }
  }, [email, requestOTP, resendCooldown]);

  const handleBackToEmail = useCallback(() => {
    setStep("email");
    setOtpValue(Array(6).fill(""));
    setOtpError(null);
  }, []);

  return (
    <AuthFormWrapper
      title={step === "email" ? "Sign in with OTP" : "Enter verification code"}
      subtitle={
        step === "email"
          ? "Enter your email to receive a one-time password"
          : `We sent a 6-digit code to ${email}`
      }
      error={formError}
      onClearError={() => setFormError(null)}
      isLoading={isEmailLoading || isVerifyLoading}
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
        {step === "email" ? (
          <motion.div
            key="email-step"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
            className="space-y-4"
          >
            <Input
              label="Email address"
              type="email"
              placeholder="you@example.com"
              error={emailError || undefined}
              icon={<Mail className="h-4 w-4" />}
              value={email}
              onChange={(e) => {
                setEmail(e.target.value);
                setEmailError(null);
              }}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  handleRequestOTP();
                }
              }}
            />

            <Button
              type="button"
              size="xl"
              className="w-full gap-2"
              onClick={handleRequestOTP}
              loading={isEmailLoading}
              disabled={isEmailLoading || !email}
            >
              Send OTP
              <ArrowRight className="h-4 w-4" />
            </Button>
          </motion.div>
        ) : (
          <motion.div
            key="otp-step"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="space-y-6"
          >
            <div className="text-center">
              <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-primary/10">
                <Smartphone className="h-6 w-6 text-primary" />
              </div>
              <p className="text-sm text-muted-foreground">
                Enter the 6-digit code sent to your email
              </p>
            </div>

            <OTPInput
              value={otpValue}
              onChange={setOtpValue}
              error={otpError || undefined}
              disabled={isVerifyLoading}
              loading={isVerifyLoading}
            />

            <div className="space-y-3">
              <Button
                type="button"
                size="xl"
                className="w-full"
                onClick={handleVerifyOTP}
                loading={isVerifyLoading}
                disabled={isVerifyLoading || otpValue.join("").length !== 6}
              >
                Verify code
              </Button>

              <div className="flex items-center justify-between text-sm">
                <button
                  type="button"
                  onClick={handleBackToEmail}
                  className="text-muted-foreground hover:text-foreground transition-colors"
                >
                  Change email
                </button>
                <button
                  type="button"
                  onClick={handleResendOTP}
                  disabled={resendCooldown > 0}
                  className="text-primary hover:underline disabled:text-muted-foreground disabled:no-underline transition-colors"
                >
                  {resendCooldown > 0
                    ? `Resend in ${resendCooldown}s`
                    : "Resend code"}
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </AuthFormWrapper>
  );
}
