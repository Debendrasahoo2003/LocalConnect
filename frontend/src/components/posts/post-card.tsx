"use client";

import React, { useState, useCallback } from "react";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { formatRelativeDate, getInitials, formatNumber } from "@/lib/utils";
import { useAuth } from "@/providers/auth-provider";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { PostActions } from "./post-actions";
import { PostImages } from "./post-images";
import { PostPoll } from "./post-poll";
import { CommentSection } from "./comment-section";
import { ShareModal } from "./share-modal";
import { routes } from "@/config";
import type { Post, PostType } from "@/types";
import {
  Pin,
  Flag,
  Bookmark,
  Copy,
  Share2,
  Trash2,
  MoreHorizontal,
  AlertTriangle,
  Star,
  Megaphone,
  Calendar,
  Tag,
} from "lucide-react";

interface PostCardProps {
  post: Post;
  showComments?: boolean;
  className?: string;
}

const typeIcons: Record<
  PostType,
  { icon: React.ComponentType<{ className?: string }>; label: string; variant: string }
> = {
  general: { icon: Tag, label: "", variant: "" },
  question: { icon: Tag, label: "Question", variant: "info" },
  poll: { icon: BarChart, label: "Poll", variant: "info" },
  event: { icon: Calendar, label: "Event", variant: "success" },
  offer: { icon: Megaphone, label: "Offer", variant: "warning" },
  lost_found: { icon: AlertTriangle, label: "Lost & Found", variant: "destructive" },
};

function BarChart({ className }: { className?: string }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
    >
      <line x1="12" y1="20" x2="12" y2="10" />
      <line x1="18" y1="20" x2="18" y2="4" />
      <line x1="6" y1="20" x2="6" y2="16" />
    </svg>
  );
}

export function PostCard({ post, showComments = false, className }: PostCardProps) {
  const { user } = useAuth();
  const [isCommentSectionOpen, setIsCommentSectionOpen] = useState(showComments);
  const [isShareModalOpen, setIsShareModalOpen] = useState(false);
  const [isBookmarked, setIsBookmarked] = useState(false);
  const [isLikedAnimating, setIsLikedAnimating] = useState(false);
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const isOwnPost = user?.id === post.author.id;
  const typeConfig = typeIcons[post.type] || typeIcons.general;

  const handleLikeAnimation = useCallback(() => {
    setIsLikedAnimating(true);
    setTimeout(() => setIsLikedAnimating(false), 600);
  }, []);

  const handleCopyLink = useCallback(() => {
    navigator.clipboard.writeText(
      `${window.location.origin}/posts/${post.id}`
    );
    setIsMenuOpen(false);
  }, [post.id]);

  const handleReport = useCallback(() => {
    setIsMenuOpen(false);
  }, []);

  const handleDelete = useCallback(() => {
    setIsMenuOpen(false);
  }, [post.id]);

  const renderContent = () => {
    const parts = post.content.split(/(#\w+|@\w+)/g);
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
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className={cn(
        "rounded-xl border bg-card shadow-sm transition-shadow hover:shadow-md",
        className
      )}
    >
      <div className="p-4 sm:p-5">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-start gap-3 flex-1 min-w-0">
            <Link href={routes.profile(post.author.id)} className="shrink-0">
              <Avatar className="h-10 w-10">
                <AvatarImage src={post.author.avatar_url || undefined} />
                <AvatarFallback className="text-xs">
                  {getInitials(post.author.full_name)}
                </AvatarFallback>
              </Avatar>
            </Link>
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 flex-wrap">
                <Link
                  href={routes.profile(post.author.id)}
                  className="text-sm font-semibold hover:underline truncate"
                >
                  {post.author.full_name}
                </Link>
                {post.author.is_verified && (
                  <Badge variant="info" size="sm" className="h-4 px-1">
                    <Star className="h-2.5 w-2.5 fill-current" />
                  </Badge>
                )}
                {post.is_pinned && (
                  <Badge variant="ghost" size="sm" className="h-4 gap-0.5 px-1.5">
                    <Pin className="h-2.5 w-2.5" />
                    Pinned
                  </Badge>
                )}
                {post.type === "event" && (
                  <Badge variant="success" size="sm" className="h-4 gap-0.5">
                    <Calendar className="h-2.5 w-2.5" />
                    Event
                  </Badge>
                )}
                {post.type === "offer" && (
                  <Badge variant="warning" size="sm" className="h-4">
                    Offer
                  </Badge>
                )}
                {post.type === "lost_found" && (
                  <Badge variant="destructive" size="sm" className="h-4">
                    Lost & Found
                  </Badge>
                )}
              </div>
              <div className="flex items-center gap-2 text-xs text-muted-foreground mt-0.5">
                <span>@{post.author.first_name.toLowerCase()}{post.author.last_name.toLowerCase()}</span>
                <span>·</span>
                <Tooltip>
                  <TooltipTrigger>
                    <span>{formatRelativeDate(post.created_at)}</span>
                  </TooltipTrigger>
                  <TooltipContent>
                    <p>{new Date(post.created_at).toLocaleString()}</p>
                  </TooltipContent>
                </Tooltip>
                {post.is_edited && (
                  <>
                    <span>·</span>
                    <span className="italic">edited</span>
                  </>
                )}
              </div>
            </div>
          </div>

          <DropdownMenu open={isMenuOpen} onOpenChange={setIsMenuOpen}>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="icon-sm" className="-mr-1 -mt-1">
                <MoreHorizontal className="h-4 w-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-48">
              {isOwnPost && (
                <>
                  <DropdownMenuItem onClick={handleDelete} className="text-destructive">
                    <Trash2 className="mr-2 h-4 w-4" />
                    Delete
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                </>
              )}
              <DropdownMenuItem onClick={handleCopyLink}>
                <Copy className="mr-2 h-4 w-4" />
                Copy link
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => setIsShareModalOpen(true)}>
                <Share2 className="mr-2 h-4 w-4" />
                Share
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => setIsBookmarked(!isBookmarked)}>
                <Bookmark
                  className={cn("mr-2 h-4 w-4", isBookmarked && "fill-current")}
                />
                {isBookmarked ? "Remove bookmark" : "Bookmark"}
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={handleReport}>
                <Flag className="mr-2 h-4 w-4" />
                Report
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>

        <div className="mt-3 space-y-3">
          <div className="text-sm leading-relaxed whitespace-pre-wrap break-words">
            {renderContent()}
          </div>

          {post.images && post.images.length > 0 && (
            <PostImages images={post.images} />
          )}

          {post.poll && <PostPoll poll={post.poll} postId={post.id} />}

          {post.tags && post.tags.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {post.tags.map((tag) => (
                <Link
                  key={tag}
                  href={`/search?q=${encodeURIComponent(tag)}`}
                  className="inline-flex items-center rounded-md bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary hover:bg-primary/20 transition-colors"
                >
                  #{tag}
                </Link>
              ))}
            </div>
          )}
        </div>

        <div className="mt-3 flex items-center gap-4 border-t pt-3">
          <PostActions
            postId={post.id}
            reactionCounts={post.reaction_counts}
            userReaction={post.user_reaction}
            commentCount={post.comment_count}
            shareCount={post.share_count}
            onLikeAnimation={handleLikeAnimation}
            onCommentClick={() => setIsCommentSectionOpen(!isCommentSectionOpen)}
            onShareClick={() => setIsShareModalOpen(true)}
          />
        </div>
      </div>

      <AnimatePresence>
        {isCommentSectionOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden border-t"
          >
            <CommentSection postId={post.id} />
          </motion.div>
        )}
      </AnimatePresence>

      {isShareModalOpen && (
        <ShareModal
          postId={post.id}
          isOpen={isShareModalOpen}
          onClose={() => setIsShareModalOpen(false)}
        />
      )}
    </motion.div>
  );
}
