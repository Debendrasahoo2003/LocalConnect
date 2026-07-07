"use client";

import { useRef, useEffect, useCallback } from "react";
import { LoadingSpinner } from "./loading-spinner";

interface InfiniteScrollProps {
  loadMore: () => void;
  hasMore: boolean;
  isLoading: boolean;
  loader?: React.ReactNode;
  children: React.ReactNode;
  threshold?: number;
  rootMargin?: string;
}

export function InfiniteScroll({
  loadMore,
  hasMore,
  isLoading,
  loader,
  children,
  threshold = 0.1,
  rootMargin = "100px",
}: InfiniteScrollProps) {
  const observerRef = useRef<IntersectionObserver | null>(null);
  const sentinelRef = useRef<HTMLDivElement>(null);

  const handleIntersection = useCallback(
    (entries: IntersectionObserverEntry[]) => {
      const [entry] = entries;
      if (entry?.isIntersecting && hasMore && !isLoading) {
        loadMore();
      }
    },
    [loadMore, hasMore, isLoading]
  );

  useEffect(() => {
    const sentinel = sentinelRef.current;
    if (!sentinel) return;

    observerRef.current = new IntersectionObserver(handleIntersection, {
      threshold,
      rootMargin,
    });

    observerRef.current.observe(sentinel);

    return () => {
      observerRef.current?.disconnect();
    };
  }, [handleIntersection, threshold, rootMargin]);

  return (
    <>
      {children}
      <div ref={sentinelRef} className="py-4">
        {isLoading && (loader || <LoadingSpinner size="md" />)}
        {!hasMore && (
          <p className="text-center text-sm text-muted-foreground">
            No more results
          </p>
        )}
      </div>
    </>
  );
}
