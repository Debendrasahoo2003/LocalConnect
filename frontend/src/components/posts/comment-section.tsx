"use client";

import { useState, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { useComments, useCreateComment } from "@/hooks/use-posts";
import { useAuth } from "@/providers/auth-provider";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { CommentItem } from "./comment-item";
import { getInitials, getErrorMessage } from "@/lib/utils";
import { Send, MessageCircle, Loader2 } from "lucide-react";
import { toast } from "sonner";
import type { Comment } from "@/types";

interface CommentSectionProps {
  postId: string;
  className?: string;
}

export function CommentSection({ postId, className }: CommentSectionProps) {
  const { user } = useAuth();
  const [newComment, setNewComment] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const createComment = useCreateComment();

  const {
    data: commentsData,
    isLoading,
    isError,
    refetch,
  } = useComments(postId);

  const handleSubmit = useCallback(
    async (e: React.FormEvent) => {
      e.preventDefault();
      if (!newComment.trim() || isSubmitting) return;

      setIsSubmitting(true);
      try {
        const formData = new FormData();
        formData.append("content", newComment.trim());
        await createComment.mutateAsync({ postId, data: formData });
        setNewComment("");
        toast.success("Comment added");
      } catch (error) {
        toast.error(getErrorMessage(error));
      } finally {
        setIsSubmitting(false);
      }
    },
    [newComment, isSubmitting, postId, createComment]
  );

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
        e.preventDefault();
        handleSubmit(e as unknown as React.FormEvent);
      }
    },
    [handleSubmit]
  );

  const autoResize = useCallback(() => {
    const textarea = inputRef.current;
    if (textarea) {
      textarea.style.height = "auto";
      textarea.style.height = `${Math.min(textarea.scrollHeight, 120)}px`;
    }
  }, []);

  const topLevelComments = commentsData?.data?.filter(
    (c: Comment) => !c.parent_id
  );

  return (
    <div className={cn("p-4 sm:p-5 space-y-4", className)}>
      <div className="flex items-center gap-2">
        <MessageCircle className="h-4 w-4" />
        <h4 className="text-sm font-semibold">
          Comments
          {commentsData?.total ? ` (${commentsData.total})` : ""}
        </h4>
      </div>

      {user && (
        <form onSubmit={handleSubmit} className="flex items-start gap-3">
          <Avatar className="h-8 w-8 shrink-0 mt-0.5">
            <AvatarImage src={user.avatar_url || undefined} />
            <AvatarFallback className="text-xs">
              {getInitials(user.full_name)}
            </AvatarFallback>
          </Avatar>
          <div className="flex-1 flex items-end gap-2">
            <textarea
              ref={inputRef}
              value={newComment}
              onChange={(e) => {
                setNewComment(e.target.value);
                autoResize();
              }}
              onKeyDown={handleKeyDown}
              placeholder="Write a comment..."
              rows={1}
              className="flex-1 resize-none rounded-xl border bg-muted/50 px-3 py-2 text-sm outline-none focus:border-primary focus:bg-background transition-colors placeholder:text-muted-foreground min-h-[36px]"
            />
            <Button
              type="submit"
              size="icon"
              disabled={!newComment.trim() || isSubmitting}
              className="shrink-0 h-9 w-9"
            >
              {isSubmitting ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
            </Button>
          </div>
        </form>
      )}

      {isLoading ? (
        <div className="space-y-4 pt-2">
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="flex items-start gap-3">
              <Skeleton className="h-8 w-8 rounded-full shrink-0" />
              <div className="flex-1 space-y-2">
                <Skeleton className="h-3 w-24" />
                <Skeleton className="h-3 w-full" />
                <Skeleton className="h-3 w-3/4" />
              </div>
            </div>
          ))}
        </div>
      ) : isError ? (
        <ErrorState
          title="Failed to load comments"
          message="Unable to load comments. Please try again."
          onRetry={() => refetch()}
        />
      ) : !topLevelComments || topLevelComments.length === 0 ? (
        <EmptyState
          icon={MessageCircle}
          title="No comments yet"
          description="Be the first to share your thoughts on this post."
          className="border-0 p-4"
        />
      ) : (
        <div className="space-y-4 pt-2">
          <AnimatePresence>
            {topLevelComments.map((comment: Comment) => (
              <motion.div
                key={comment.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.2 }}
              >
                <CommentItem
                  comment={comment}
                  postId={postId}
                  isNew={false}
                />
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      )}
    </div>
  );
}
