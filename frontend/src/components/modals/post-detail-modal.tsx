"use client";

import { useEffect, useCallback } from "react";
import { cn } from "@/lib/utils";
import { usePost } from "@/hooks/use-posts";
import { PostCard } from "@/components/posts/post-card";
import {
  Dialog,
  DialogContent,
} from "@/components/ui/dialog";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorState } from "@/components/shared/error-state";
import { ArrowLeft } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useIsMobile } from "@/hooks/use-media-query";

interface PostDetailModalProps {
  postId: string;
  isOpen: boolean;
  onClose: () => void;
}

export function PostDetailModal({
  postId,
  isOpen,
  onClose,
}: PostDetailModalProps) {
  const { data, isLoading, isError, refetch } = usePost(postId);
  const isMobile = useIsMobile();

  const handleKeyDown = useCallback(
    (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        onClose();
      }
    },
    [onClose]
  );

  useEffect(() => {
    if (isOpen) {
      document.addEventListener("keydown", handleKeyDown);
      return () => document.removeEventListener("keydown", handleKeyDown);
    }
  }, [isOpen, handleKeyDown]);

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent
        className={cn(
          "p-0 gap-0 overflow-hidden",
          isMobile
            ? "inset-0 w-full h-full max-w-full rounded-none border-0 translate-x-0 translate-y-0 top-0 left-0 data-[state=open]:slide-in-from-left-1/2 data-[state=open]:slide-in-from-top-0"
            : "sm:max-w-[600px] max-h-[90vh]"
        )}
      >
        {isMobile && (
          <div className="sticky top-0 z-10 flex items-center gap-2 border-b bg-background px-4 py-3">
            <Button variant="ghost" size="icon" onClick={onClose}>
              <ArrowLeft className="h-5 w-5" />
            </Button>
            <span className="text-sm font-semibold">Post</span>
          </div>
        )}

        <div className="overflow-y-auto max-h-[calc(100vh-4rem)] scrollbar-default">
          {isLoading ? (
            <div className="p-5 space-y-4">
              <div className="flex items-center gap-3">
                <Skeleton className="h-10 w-10 rounded-full" />
                <div className="space-y-2">
                  <Skeleton className="h-4 w-32" />
                  <Skeleton className="h-3 w-20" />
                </div>
              </div>
              <div className="space-y-2">
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-4 w-1/2" />
              </div>
              <Skeleton className="h-48 w-full rounded-lg" />
            </div>
          ) : isError ? (
            <div className="p-5">
              <ErrorState
                title="Failed to load post"
                message="Unable to load this post. It may have been removed or you may not have permission to view it."
                onRetry={() => refetch()}
              />
            </div>
          ) : data?.post ? (
            <PostCard post={data.post} showComments />
          ) : null}
        </div>
      </DialogContent>
    </Dialog>
  );
}
