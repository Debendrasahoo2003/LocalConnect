"use client";

import type { ReactNode } from "react";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { SocialButton } from "@/components/forms/social-button";
import { AlertCircle, Loader2 } from "lucide-react";

interface AuthFormWrapperProps {
  title: string;
  subtitle?: string;
  children: ReactNode;
  error?: string | null;
  onClearError?: () => void;
  isLoading?: boolean;
  showSocial?: boolean;
  onGoogleClick?: () => void;
  isGoogleLoading?: boolean;
  footer?: ReactNode;
  className?: string;
}

export function AuthFormWrapper({
  title,
  subtitle,
  children,
  error,
  onClearError,
  isLoading,
  showSocial = false,
  onGoogleClick,
  isGoogleLoading,
  footer,
  className,
}: AuthFormWrapperProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3 }}
      className={cn("w-full max-w-md", className)}
    >
      <Card className="border-border/50 shadow-lg">
        <CardContent className="p-6 sm:p-8">
          <div className="mb-8 text-center">
            <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-primary/10">
              <div className="h-6 w-6 rounded-full bg-primary" />
            </div>
            <h1 className="text-2xl font-bold tracking-tight">{title}</h1>
            {subtitle && (
              <p className="mt-2 text-sm text-muted-foreground">{subtitle}</p>
            )}
          </div>

          {error && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              className="mb-6"
            >
              <div
                className="flex items-start gap-3 rounded-lg border border-destructive/20 bg-destructive/10 p-3 text-sm"
                role="alert"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-destructive" />
                <div className="flex-1">
                  <p className="font-medium text-destructive">{error}</p>
                </div>
                {onClearError && (
                  <button
                    type="button"
                    onClick={onClearError}
                    className="shrink-0 text-destructive/70 hover:text-destructive"
                    aria-label="Dismiss error"
                  >
                    <span aria-hidden="true">&times;</span>
                  </button>
                )}
              </div>
            </motion.div>
          )}

          {showSocial && (
            <>
              <div className="space-y-3">
                <SocialButton
                  provider="google"
                  onClick={onGoogleClick}
                  isLoading={isGoogleLoading}
                />
              </div>

              <div className="my-6 flex items-center gap-3">
                <Separator className="flex-1" />
                <span className="text-xs text-muted-foreground">or</span>
                <Separator className="flex-1" />
              </div>
            </>
          )}

          <div className={cn(isLoading && "opacity-60 pointer-events-none relative")}>
            {isLoading && (
              <div className="absolute inset-0 z-10 flex items-center justify-center">
                <Loader2 className="h-6 w-6 animate-spin text-primary" />
              </div>
            )}
            {children}
          </div>
        </CardContent>
      </Card>

      {footer && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="mt-6 text-center text-sm text-muted-foreground"
        >
          {footer}
        </motion.div>
      )}
    </motion.div>
  );
}
