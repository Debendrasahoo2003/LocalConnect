"use client";

import { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { CheckCircle2, XCircle, Loader2, Mail, RefreshCw } from "lucide-react";

import { routes } from "@/config";
import { useVerifyEmail } from "@/hooks/use-auth";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { apiPost } from "@/lib/api-client";

export default function VerifyEmailPage() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token");
  const email = searchParams.get("email");

  const verifyEmail = useVerifyEmail();
  const [status, setStatus] = useState<"idle" | "verifying" | "success" | "error">(
    token ? "verifying" : "idle"
  );
  const [errorMessage, setErrorMessage] = useState("");
  const [resendCooldown, setResendCooldown] = useState(0);
  const [resendLoading, setResendLoading] = useState(false);
  const [resendSent, setResendSent] = useState(false);

  useEffect(() => {
    if (token) {
      verifyEmail.mutate(token, {
        onSuccess: () => setStatus("success"),
        onError: (err) => {
          setStatus("error");
          setErrorMessage(
            (err as { response?: { data?: { message?: string } } })?.response
              ?.data?.message || "Verification failed. The link may be invalid or expired."
          );
        },
      });
    }
  }, [token]);

  const handleResend = useCallback(async () => {
    if (!email || resendCooldown > 0 || resendLoading) return;

    setResendLoading(true);
    try {
      await apiPost("/auth/resend-verification", { email });
      setResendSent(true);
      setResendCooldown(60);
      const interval = setInterval(() => {
        setResendCooldown((prev) => {
          if (prev <= 1) {
            clearInterval(interval);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } catch {
      setErrorMessage("Failed to resend verification email. Please try again.");
    } finally {
      setResendLoading(false);
    }
  }, [email, resendCooldown, resendLoading]);

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md"
      >
        <Card className="border-border/50 shadow-lg">
          <CardContent className="p-6 sm:p-8 text-center">
            <AnimatePresence mode="wait">
              {status === "verifying" && (
                <motion.div
                  key="verifying"
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.9 }}
                  className="space-y-4"
                >
                  <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
                    <Loader2 className="h-8 w-8 animate-spin text-primary" />
                  </div>
                  <h1 className="text-2xl font-bold">Verifying your email</h1>
                  <p className="text-muted-foreground">
                    Please wait while we verify your email address...
                  </p>
                </motion.div>
              )}

              {status === "success" && (
                <motion.div
                  key="success"
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.9 }}
                  className="space-y-4"
                >
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    transition={{ type: "spring", stiffness: 200, damping: 15 }}
                    className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-success/10"
                  >
                    <CheckCircle2 className="h-8 w-8 text-success" />
                  </motion.div>
                  <h1 className="text-2xl font-bold">Email verified!</h1>
                  <p className="text-muted-foreground">
                    Your email has been successfully verified. You can now access all
                    features of LocalConnect.
                  </p>
                  <Button
                    size="xl"
                    className="w-full mt-4"
                    asChild
                  >
                    <Link href={routes.login}>Continue to sign in</Link>
                  </Button>
                </motion.div>
              )}

              {status === "error" && (
                <motion.div
                  key="error"
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.9 }}
                  className="space-y-4"
                >
                  <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-destructive/10">
                    <XCircle className="h-8 w-8 text-destructive" />
                  </div>
                  <h1 className="text-2xl font-bold">Verification failed</h1>
                  <p className="text-muted-foreground">{errorMessage}</p>
                  <div className="flex flex-col gap-3 mt-4">
                    <Button
                      variant="outline"
                      size="xl"
                      className="w-full"
                      asChild
                    >
                      <Link href={routes.login}>Back to sign in</Link>
                    </Button>
                  </div>
                </motion.div>
              )}

              {status === "idle" && (
                <motion.div
                  key="idle"
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.9 }}
                  className="space-y-4"
                >
                  <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
                    <Mail className="h-8 w-8 text-primary" />
                  </div>
                  <h1 className="text-2xl font-bold">Check your email</h1>
                  <p className="text-muted-foreground">
                    {email
                      ? `We sent a verification link to ${email}`
                      : "We sent you a verification link. Please check your email and click the link to verify your account."}
                  </p>
                </motion.div>
              )}
            </AnimatePresence>

            {(status === "idle" || status === "error") && (
              <div className="mt-6 pt-4 border-t">
                <p className="text-sm text-muted-foreground mb-3">
                  Didn&apos;t receive the email?
                </p>
                <Button
                  variant="outline"
                  size="lg"
                  className="w-full gap-2"
                  onClick={handleResend}
                  disabled={resendCooldown > 0 || resendLoading || !email}
                  loading={resendLoading}
                >
                  <RefreshCw className="h-4 w-4" />
                  {resendCooldown > 0
                    ? `Resend in ${resendCooldown}s`
                    : resendSent
                    ? "Resend verification email"
                    : "Send verification email"}
                </Button>
                {resendSent && (
                  <p className="mt-2 text-xs text-success">
                    Verification email sent! Please check your inbox.
                  </p>
                )}
              </div>
            )}
          </CardContent>
        </Card>

        <div className="mt-6 text-center text-sm text-muted-foreground">
          <Link
            href={routes.login}
            className="font-medium text-primary hover:underline"
          >
            Back to sign in
          </Link>
        </div>
      </motion.div>
    </div>
  );
}
