"use client";

import { useRef, useCallback, type ClipboardEvent, type KeyboardEvent } from "react";
import { cn } from "@/lib/utils";

interface OTPInputProps {
  length?: number;
  value: string[];
  onChange: (value: string[]) => void;
  error?: string;
  disabled?: boolean;
  loading?: boolean;
}

export function OTPInput({
  length = 6,
  value,
  onChange,
  error,
  disabled,
  loading,
}: OTPInputProps) {
  const inputRefs = useRef<(HTMLInputElement | null)[]>([]);

  const focusInput = useCallback((index: number) => {
    const input = inputRefs.current[index];
    if (input) {
      input.focus();
      input.select();
    }
  }, []);

  const handleChange = useCallback(
    (index: number, char: string) => {
      if (char.length > 1) return;
      if (!/^\d*$/.test(char)) return;

      const newValue = [...value];
      newValue[index] = char;
      onChange(newValue);

      if (char && index < length - 1) {
        focusInput(index + 1);
      }
    },
    [value, onChange, length, focusInput]
  );

  const handleKeyDown = useCallback(
    (index: number, e: KeyboardEvent<HTMLInputElement>) => {
      if (e.key === "Backspace" && !value[index] && index > 0) {
        const newValue = [...value];
        newValue[index - 1] = "";
        onChange(newValue);
        focusInput(index - 1);
      }
      if (e.key === "ArrowLeft" && index > 0) {
        focusInput(index - 1);
      }
      if (e.key === "ArrowRight" && index < length - 1) {
        focusInput(index + 1);
      }
    },
    [value, onChange, length, focusInput]
  );

  const handlePaste = useCallback(
    (e: ClipboardEvent<HTMLInputElement>) => {
      e.preventDefault();
      const pastedData = e.clipboardData
        .getData("text/plain")
        .replace(/\D/g, "")
        .slice(0, length);

      const newValue = [...value];
      for (let i = 0; i < pastedData.length; i++) {
        newValue[i] = pastedData[i]!;
      }
      onChange(newValue);

      const nextIndex = Math.min(pastedData.length, length - 1);
      focusInput(nextIndex);
    },
    [value, onChange, length, focusInput]
  );

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-2 justify-center">
        {Array.from({ length }, (_, i) => (
          <input
            key={i}
            ref={(el) => {
              inputRefs.current[i] = el;
            }}
            type="text"
            inputMode="numeric"
            maxLength={1}
            value={value[i] || ""}
            onChange={(e) => handleChange(i, e.target.value)}
            onKeyDown={(e) => handleKeyDown(i, e)}
            onPaste={handlePaste}
            onFocus={(e) => e.target.select()}
            disabled={disabled || loading}
            autoComplete="one-time-code"
            aria-label={`Digit ${i + 1}`}
            className={cn(
              "flex h-12 w-10 sm:h-14 sm:w-12 items-center justify-center rounded-md border border-input bg-background text-center text-lg font-semibold shadow-sm transition-all",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:border-ring",
              "disabled:cursor-not-allowed disabled:opacity-50",
              error && "border-destructive focus-visible:ring-destructive",
              value[i] && "border-primary bg-primary/5",
              loading && "animate-pulse"
            )}
          />
        ))}
      </div>
      {error && (
        <p className="text-sm text-destructive text-center" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}
