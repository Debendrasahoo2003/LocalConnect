"use client";

import { useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { formatNumber } from "@/lib/utils";
import { useToggleReaction } from "@/hooks/use-posts";
import { Button } from "@/components/ui/button";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@radix-ui/react-popover";
import type { ReactionCount } from "@/types";
import {
  Heart,
  MessageCircle,
  Share2,
  Bookmark,
  Sparkles,
  Laugh,
  Frown,
  Angry,
  ThumbsUp,
} from "lucide-react";

interface PostActionsProps {
  postId: string;
  reactionCounts: ReactionCount;
  userReaction: string | null;
  commentCount: number;
  shareCount: number;
  onLikeAnimation?: () => void;
  onCommentClick?: () => void;
  onShareClick?: () => void;
  onBookmarkClick?: () => void;
}

const reactionEmojis = [
  { type: "like", icon: ThumbsUp, label: "Like", color: "text-primary" },
  { type: "love", icon: Heart, label: "Love", color: "text-red-500" },
  { type: "laugh", icon: Laugh, label: "Laugh", color: "text-amber-500" },
  { type: "surprised", icon: Sparkles, label: "Surprised", color: "text-yellow-500" },
  { type: "sad", icon: Frown, label: "Sad", color: "text-blue-500" },
  { type: "angry", icon: Angry, label: "Angry", color: "text-orange-600" },
];

export function PostActions({
  postId,
  reactionCounts,
  userReaction,
  commentCount,
  shareCount,
  onLikeAnimation,
  onCommentClick,
  onShareClick,
  onBookmarkClick,
}: PostActionsProps) {
  const [isBookmarked, setIsBookmarked] = useState(false);
  const [showReactions, setShowReactions] = useState(false);
  const [localReaction, setLocalReaction] = useState<string | null>(
    userReaction
  );
  const [localCounts, setLocalCounts] = useState<ReactionCount>(reactionCounts);
  const toggleReaction = useToggleReaction();

  const totalReactions = Object.values(localCounts).reduce(
    (sum, count) => sum + count,
    0
  );

  const handleReaction = useCallback(
    async (reactionType: string) => {
      setShowReactions(false);

      if (localReaction === reactionType) {
        setLocalReaction(null);
        setLocalCounts((prev) => ({
          ...prev,
          [reactionType]: Math.max(0, (prev[reactionType] || 0) - 1),
        }));
      } else {
        const newCounts = { ...localCounts };
        if (localReaction) {
          newCounts[localReaction] = Math.max(
            0,
            (newCounts[localReaction] || 0) - 1
          );
        }
        newCounts[reactionType] = (newCounts[reactionType] || 0) + 1;
        setLocalReaction(reactionType);
        setLocalCounts(newCounts);

        if (reactionType === "like" && !localReaction) {
          onLikeAnimation?.();
        }
      }

      try {
        await toggleReaction.mutateAsync({
          targetId: postId,
          targetType: "post",
          reactionType:
            localReaction === reactionType ? "none" : reactionType,
        });
      } catch {}
    },
    [postId, localReaction, localCounts, toggleReaction, onLikeAnimation]
  );

  const handleLikeClick = useCallback(() => {
    handleReaction("like");
  }, [handleReaction]);

  const handleBookmark = useCallback(() => {
    setIsBookmarked(!isBookmarked);
    onBookmarkClick?.();
  }, [isBookmarked, onBookmarkClick]);

  return (
    <div className="flex items-center justify-between w-full">
      <div className="flex items-center gap-1">
        <Popover open={showReactions} onOpenChange={setShowReactions}>
          <PopoverTrigger asChild>
            <Button
              variant="ghost"
              size="sm"
              className={cn(
                "gap-1.5 text-muted-foreground hover:text-primary relative group",
                localReaction === "like" && "text-primary"
              )}
              onClick={handleLikeClick}
              onMouseEnter={() => setShowReactions(true)}
              onMouseLeave={() => setShowReactions(false)}
            >
              <motion.div
                key={localReaction}
                animate={
                  localReaction === "like"
                    ? { scale: [1, 1.3, 1] }
                    : { scale: 1 }
                }
                transition={{ duration: 0.3 }}
              >
                <Heart
                  className={cn(
                    "h-4 w-4 transition-all",
                    localReaction === "like" && "fill-current text-red-500"
                  )}
                />
              </motion.div>
              <span className="text-xs tabular-nums">
                {formatNumber(totalReactions)}
              </span>
            </Button>
          </PopoverTrigger>
          <PopoverContent
            align="start"
            side="top"
            className="mb-2"
            onMouseEnter={() => setShowReactions(true)}
            onMouseLeave={() => setShowReactions(false)}
          >
            <div className="flex items-center gap-1 rounded-full border bg-background px-2 py-1.5 shadow-lg">
              {reactionEmojis.map((reaction) => {
                const Icon = reaction.icon;
                const isActive = localReaction === reaction.type;
                return (
                  <Tooltip key={reaction.type}>
                    <TooltipTrigger asChild>
                      <button
                        onClick={() => handleReaction(reaction.type)}
                        className={cn(
                          "flex items-center justify-center rounded-full p-1.5 transition-all hover:scale-125",
                          isActive && "bg-muted scale-110",
                          reaction.color
                        )}
                      >
                        <Icon className="h-5 w-5" />
                      </button>
                    </TooltipTrigger>
                    <TooltipContent side="top">
                      <p>{reaction.label}</p>
                    </TooltipContent>
                  </Tooltip>
                );
              })}
            </div>
          </PopoverContent>
        </Popover>

        <Button
          variant="ghost"
          size="sm"
          className="gap-1.5 text-muted-foreground hover:text-primary"
          onClick={onCommentClick}
        >
          <MessageCircle className="h-4 w-4" />
          <span className="text-xs tabular-nums">
            {formatNumber(commentCount)}
          </span>
        </Button>

        <Button
          variant="ghost"
          size="sm"
          className="gap-1.5 text-muted-foreground hover:text-primary"
          onClick={onShareClick}
        >
          <Share2 className="h-4 w-4" />
          <span className="text-xs tabular-nums">
            {formatNumber(shareCount)}
          </span>
        </Button>
      </div>

      <div>
        <Button
          variant="ghost"
          size="sm"
          className={cn(
            "gap-1.5 text-muted-foreground hover:text-primary",
            isBookmarked && "text-primary"
          )}
          onClick={handleBookmark}
        >
          <Bookmark
            className={cn(
              "h-4 w-4 transition-all",
              isBookmarked && "fill-current"
            )}
          />
        </Button>
      </div>
    </div>
  );
}
