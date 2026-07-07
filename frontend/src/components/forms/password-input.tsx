"use client";

import { useState, useCallback, type ChangeEvent, type FocusEvent, type Ref } from "react";
import { Eye, EyeOff, Check, X } from "lucide-react";
import { cn } from "@/lib/utils";

interface PasswordInputProps {
  label?: string;
  error?: string;
  placeholder?: string;
  disabled?: boolean;
  showStrength?: boolean;
  value?: string;
  onChange?: (e: ChangeEvent<HTMLInputElement>) => void;
  onBlur?: (e: FocusEvent<HTMLInputElement>) => void;
  name?: string;
  inputRef?: Ref<HTMLInputElement>;
  id?: string;
}

const criteria = [
  { label: "8+ characters", test: (v: string) => v.length >= 8 },
  { label: "Uppercase letter", test: (v: string) => /[A-Z]/.test(v) },
  { label: "Lowercase letter", test: (v: string) => /[a-z]/.test(v) },
  { label: "Number", test: (v: string) => /[0-9]/.test(v) },
  { label: "Special character", test: (v: string) => /[^A-Za-z0-9]/.test(v) },
];

function getStrength(value: string): { score: number; label: string; color: string } {
  if (!value) return { score: 0, label: "", color: "" };
  const passed = criteria.filter((c) => c.test(value)).length;
  if (passed <= 2) return { score: 25, label: "Weak", color: "bg-destructive" };
  if (passed === 3) return { score: 50, label: "Fair", color: "bg-warning" };
  if (passed === 4) return { score: 75, label: "Good", color: "bg-success" };
  return { score: 100, label: "Strong", color: "bg-success" };
}

export function PasswordInput({
  label = "Password",
  error,
  placeholder = "Enter your password",
  disabled,
  showStrength = false,
  value = "",
  onChange,
  onBlur,
  name,
  inputRef,
  id,
}: PasswordInputProps) {
  const [showPassword, setShowPassword] = useState(false);
  const [localValue, setLocalValue] = useState("");
  const inputId = id || "password";

  const isControlled = value !== undefined && onChange !== undefined;
  const displayValue = isControlled ? value : localValue;

  const handleChange = useCallback(
    (e: ChangeEvent<HTMLInputElement>) => {
      if (!isControlled) setLocalValue(e.target.value);
      onChange?.(e);
    },
    [isControlled, onChange]
  );

  return (
    <div className="space-y-2">
      {label && (
        <label
          htmlFor={inputId}
          className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
        >
          {label}
        </label>
      )}
      <div className="relative">
        <input
          ref={inputRef}
          id={inputId}
          type={showPassword ? "text" : "password"}
          placeholder={placeholder}
          disabled={disabled}
          value={displayValue}
          onChange={handleChange}
          onBlur={onBlur}
          name={name}
          aria-invalid={!!error}
          aria-describedby={error ? `${inputId}-error` : undefined}
          className={cn(
            "flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-sm transition-colors file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50",
            "pr-10",
            error && "border-destructive focus-visible:ring-destructive"
          )}
        />
        <button
          type="button"
          onClick={() => setShowPassword(!showPassword)}
          className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
          aria-label={showPassword ? "Hide password" : "Show password"}
          tabIndex={-1}
        >
          {showPassword ? (
            <EyeOff className="h-4 w-4" />
          ) : (
            <Eye className="h-4 w-4" />
          )}
        </button>
      </div>
      {error && (
        <p id={`${inputId}-error`} className="text-sm text-destructive" role="alert">
          {error}
        </p>
      )}

      {showStrength && displayValue && (
        <div className="space-y-2">
          <div className="flex gap-1">
            {[1, 2, 3, 4].map((level) => {
              const { score, color } = getStrength(displayValue);
              return (
                <div
                  key={level}
                  className={cn(
                    "h-1.5 flex-1 rounded-full transition-colors",
                    score >= level * 25 ? color : "bg-muted"
                  )}
                />
              );
            })}
          </div>
          <div className="flex items-center justify-between">
            <span
              className={cn(
                "text-xs font-medium",
                (() => {
                  const { score } = getStrength(displayValue);
                  if (score <= 25) return "text-destructive";
                  if (score === 50) return "text-warning";
                  return "text-success";
                })()
              )}
            >
              {getStrength(displayValue).label}
            </span>
            <ul className="hidden sm:block space-y-0.5">
              {criteria.map((criterion) => {
                const passed = criterion.test(displayValue);
                return (
                  <li
                    key={criterion.label}
                    className={cn(
                      "flex items-center gap-1.5 text-xs transition-colors",
                      passed ? "text-success" : "text-muted-foreground"
                    )}
                  >
                    {passed ? (
                      <Check className="h-3 w-3" />
                    ) : (
                      <X className="h-3 w-3" />
                    )}
                    {criterion.label}
                  </li>
                );
              })}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
