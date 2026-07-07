"use client";

import { useState, useEffect } from "react";

const breakpoints = {
  sm: 640,
  md: 768,
  lg: 1024,
  xl: 1280,
  "2xl": 1536,
} as const;

type Breakpoint = keyof typeof breakpoints;

function getQuery(breakpoint: Breakpoint, type: "up" | "down"): string {
  if (type === "up") {
    return `(min-width: ${breakpoints[breakpoint]}px)`;
  }
  return `(max-width: ${breakpoints[breakpoint] - 1}px)`;
}

export function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(false);

  useEffect(() => {
    const mediaQuery = window.matchMedia(query);
    setMatches(mediaQuery.matches);

    const handler = (event: MediaQueryListEvent) => {
      setMatches(event.matches);
    };

    mediaQuery.addEventListener("change", handler);
    return () => mediaQuery.removeEventListener("change", handler);
  }, [query]);

  return matches;
}

export function useBreakpoint(breakpoint: Breakpoint, type: "up" | "down" = "down") {
  const query = getQuery(breakpoint, type);
  return useMediaQuery(query);
}

export function useIsMobile() {
  return useBreakpoint("md", "down");
}

export function useIsTablet() {
  return useMediaQuery(
    "(min-width: 768px) and (max-width: 1023px)"
  );
}

export function useIsDesktop() {
  return useBreakpoint("lg", "up");
}

export function useIsTouchDevice() {
  return useMediaQuery("(hover: none) and (pointer: coarse)");
}

export function useReducedMotion() {
  return useMediaQuery("(prefers-reduced-motion: reduce)");
}
