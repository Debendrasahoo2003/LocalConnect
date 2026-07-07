"use client";

import { useState, useCallback } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import {
  formatRelativeDate,
  getInitials,
  formatNumber,
} from "@/lib/utils";
import { useAuth } from "@/providers/auth-provider";
import { useToggleReaction, useCreateComment } from "@/hooks/use-posts";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

import { routes } from "@/config";
import { toast } from "sonner";
import type { Comment } from "@/types";
import {
  Heart,
  MoreHorizontal,
  Trash2,
  Flag,
  Edit3,
  ChevronDown,
  ChevronUp,
  Star,
  Reply,
} from "lucide-react";

interface CommentItemProps {
  comment: Comment;
  postId: string;
  isNew?: boolean;
  depth?: number;
  className?: string;
}

export function CommentItem({
  comment,
  postId,
  isNew = false,
  depth = 0,
  className,
}: CommentItemProps) {
  const { user } = useAuth();
  const [showReplies, setShowReplies] = useState(false);
  const [isReplying, setIsReplying] = useState(false);
  const [replyContent, setReplyContent] = useState("");
  const [isSubmittingReply, setIsSubmittingReply] = useState(false);
  const toggleReaction = useToggleReaction();
  const createComment = useCreateComment();

  const isOwnComment = user?.id === comment.author.id;
  const hasReplies =
    comment.replies && comment.replies.length > 0;
  const displayedReplies = showReplies
    ? comment.replies
    : comment.replies?.slice(0, 2);
  const hiddenRepliesCount = hasReplies
    ? (comment.replies?.length ?? 0) - (displayedReplies?.length ?? 0)
    : 0;

  const handleLike = useCallback(async () => {
    try {
      await toggleReaction.mutateAsync({
        targetId: comment.id,
        targetType: "comment",
        reactionType: comment.user_reaction === "like" ? "none" : "like",
      });
    } catch {}
  }, [comment.id, comment.user_reaction, toggleReaction]);

  const handleReply = useCallback(() => {
    setIsReplying(!isReplying);
    setReplyContent("");
  }, [isReplying]);

  const handleSubmitReply = useCallback(
    async (e: React.FormEvent) => {
      e.preventDefault();
      if (!replyContent.trim() || isSubmittingReply) return;

      setIsSubmittingReply(true);
      try {
        const formData = new FormData();
        formData.append("content", replyContent.trim());
        formData.append("parent_id", comment.id);
        await createComment.mutateAsync({ postId, data: formData });
        setReplyContent("");
        setIsReplying(false);
        setShowReplies(true);
        toast.success("Reply added");
      } catch {
        toast.error("Failed to add reply");
      } finally {
        setIsSubmittingReply(false);
      }
    },
    [replyContent, isSubmittingReply, comment.id, postId, createComment]
  );

  const renderContent = (content: string) => {
    const parts = content.split(/(#\w+|@\w+)/g);
    return parts.map((part, i) => {
      if (part.startsWith("#")) {
        return (
          <Link
            key={i}
            href={`/search?q=${encodeURIComponent(part)}`}
            className="text-primary hover:underline font-medium"
          >
            {part}
          </Link>
        );
      }
      if (part.startsWith("@")) {
        return (
          <Link
            key={i}
            href={`/profile/${part.slice(1)}`}
            className="text-primary hover:underline font-medium"
          >
            {part}
          </Link>
        );
      }
      return <span key={i}>{part}</span>;
    });
  };

  return (
    <div className={cn("space-y-3", depth > 0 && "ml-10", className)}>
      <motion.div
        initial={isNew ? { opacity: 0, x: -10 } : { opacity: 1 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.2 }}
        className="flex items-start gap-3 group"
      >
        <Link href={routes.profile(comment.author.id)} className="shrink-0">
          <Avatar className="h-8 w-8">
            <AvatarImage src={comment.author.avatar_url || undefined} />
            <AvatarFallback className="text-xs">
              {getInitials(comment.author.full_name)}
            </AvatarFallback>
          </Avatar>
        </Link>

        <div className="flex-1 min-w-0">
          <div className="rounded-xl bg-muted/50 px-3 py-2.5">
            <div className="flex items-center gap-2 mb-1">
              <Link
                href={routes.profile(comment.author.id)}
                className="text-xs font-semibold hover:underline"
              >
                {comment.author.full_name}
              </Link>
              {comment.author.is_verified && (
                <Star className="h-3 w-3 fill-primary text-primary" />
              )}
              <span className="text-[10px] text-muted-foreground">
                {formatRelativeDate(comment.created_at)}
              </span>
              {comment.is_edited && (
                <span className="text-[10px] text-muted-foreground italic">
                  · edited
                </span>
              )}
            </div>
            <div className="text-sm leading-relaxed whitespace-pre-wrap break-words">
              {renderContent(comment.content)}
            </div>
          </div>

          <div className="flex items-center gap-3 mt-1 px-1">
            <button
              onClick={handleLike}
              className={cn(
                "flex items-center gap-1 text-xs text-muted-foreground hover:text-red-500 transition-colors",
                comment.user_reaction === "like" && "text-red-500"
              )}
            >
              <Heart
                className={cn(
                  "h-3.5 w-3.5",
                  comment.user_reaction === "like" && "fill-current"
                )}
              />
              {(comment.reaction_counts?.like ?? 0) > 0 && (
                <span className="tabular-nums">
                  {formatNumber(comment.reaction_counts.like)}
                </span>
              )}
            </button>

            <button
              onClick={handleReply}
              className="flex items-center gap-1 text-xs text-muted-foreground hover:text-primary transition-colors"
            >
              <Reply className="h-3.5 w-3.5" />
              <span>Reply</span>
            </button>

            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <button className="ml-auto opacity-0 group-hover:opacity-100 transition-opacity text-muted-foreground hover:text-foreground">
                  <MoreHorizontal className="h-3.5 w-3.5" />
                </button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-40">
                {isOwnComment && (
                  <>
                    <DropdownMenuItem className="text-xs">
                      <Edit3 className="mr-2 h-3.5 w-3.5" />
                      Edit
                    </DropdownMenuItem>
                    <DropdownMenuItem className="text-xs text-destructive">
                      <Trash2 className="mr-2 h-3.5 w-3.5" />
                      Delete
                    </DropdownMenuItem>
                    <DropdownMenuSeparator />
                  </>
                )}
                <DropdownMenuItem className="text-xs">
                  <Flag className="mr-2 h-3.5 w-3.5" />
                  Report
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </motion.div>

      {isReplying && (
        <motion.form
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: "auto" }}
          exit={{ opacity: 0, height: 0 }}
          onSubmit={handleSubmitReply}
          className="ml-10 flex items-start gap-2"
        >
          <Avatar className="h-7 w-7 shrink-0 mt-1">
            <AvatarImage src={user?.avatar_url || undefined} />
            <AvatarFallback className="text-[10px]">
              {user ? getInitials(user.full_name) : "?"}
            </AvatarFallback>
          </Avatar>
          <div className="flex-1 flex gap-2">
            <input
              value={replyContent}
              onChange={(e) => setReplyContent(e.target.value)}
              placeholder="Write a reply..."
              className="flex-1 rounded-lg border bg-muted/50 px-3 py-1.5 text-sm outline-none focus:border-primary focus:bg-background transition-colors"
              autoFocus
            />
            <Button
              type="submit"
              size="sm"
              disabled={!replyContent.trim() || isSubmittingReply}
              loading={isSubmittingReply}
            >
              Reply
            </Button>
          </div>
        </motion.form>
      )}

      {hasReplies && (
        <div className="space-y-3">
          {displayedReplies?.map((reply: Comment) => (
            <CommentItem
              key={reply.id}
              comment={reply}
              postId={postId}
              depth={1}
            />
          ))}

          {hiddenRepliesCount > 0 && (
            <button
              onClick={() => setShowReplies(!showReplies)}
              className="ml-10 flex items-center gap-1 text-xs text-primary hover:underline"
            >
              {showReplies ? (
                <>
                  <ChevronUp className="h-3 w-3" />
                  Hide replies
                </>
              ) : (
                <>
                  <ChevronDown className="h-3 w-3" />
                  View {hiddenRepliesCount} more{" "}
                  {hiddenRepliesCount === 1 ? "reply" : "replies"}
                </>
              )}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
