"use client";

import { type ReactNode } from "react";
import { cn } from "@/lib/utils";
import { useIsDesktop, useIsMobile } from "@/hooks/use-media-query";
import { RightSidebar } from "./right-sidebar";

interface MainContentProps {
  children: ReactNode;
  showSidebar?: boolean;
  className?: string;
}

export function MainContent({
  children,
  showSidebar = true,
  className,
}: MainContentProps) {
  const isDesktop = useIsDesktop();
  const isMobile = useIsMobile();

  return (
    <div
      className={cn(
        "mx-auto w-full max-w-content px-4 py-6 sm:px-6 lg:px-8",
        className
      )}
    >
      <div className="flex gap-8">
        <div
          className={cn(
            "flex-1 min-w-0",
            showSidebar && isDesktop && "max-w-feed"
          )}
        >
          {children}
        </div>

        {showSidebar && isDesktop && (
          <div className="hidden lg:block w-[360px] shrink-0">
            <RightSidebar />
          </div>
        )}
      </div>
    </div>
  );
}
