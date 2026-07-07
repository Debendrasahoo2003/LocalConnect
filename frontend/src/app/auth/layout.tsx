import type { ReactNode } from "react";

export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="relative flex min-h-screen flex-col items-center justify-center px-4 py-12 sm:px-6 lg:px-8">
      <div className="absolute inset-0 -z-10 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-primary/20 via-background to-background" />
      <div className="absolute inset-0 -z-10 bg-[linear-gradient(to_right,_var(--tw-gradient-stops))] from-transparent via-primary/[0.03] to-transparent" />
      <div className="w-full max-w-md">{children}</div>
    </div>
  );
}
