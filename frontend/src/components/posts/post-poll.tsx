"use client";

import { useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { formatNumber } from "@/lib/utils";
import { useToggleReaction } from "@/hooks/use-posts";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { Check, Clock, BarChart3 } from "lucide-react";
import type { Poll } from "@/types";

interface PostPollProps {
  poll: Poll;
  postId: string;
  className?: string;
}

export function PostPoll({ poll, postId, className }: PostPollProps) {
  const [selectedOptions, setSelectedOptions] = useState<Set<string>>(
    new Set(poll.user_votes || [])
  );
  const [hasVoted, setHasVoted] = useState(
    (poll.user_votes?.length ?? 0) > 0
  );
  const [localPoll, setLocalPoll] = useState(poll);
  const [animatingOption, setAnimatingOption] = useState<string | null>(null);

  const handleVote = useCallback(
    async (optionId: string) => {
      if (hasVoted) return;

      setAnimatingOption(optionId);

      if (localPoll.is_multiple_choice) {
        const newSelected = new Set(selectedOptions);
        if (newSelected.has(optionId)) {
          newSelected.delete(optionId);
        } else {
          newSelected.add(optionId);
        }
        setSelectedOptions(newSelected);
      } else {
        setSelectedOptions(new Set([optionId]));
      }

      setTimeout(() => {
        setAnimatingOption(null);
        setHasVoted(true);

        setLocalPoll((prev) => {
          const newOptions = prev.options.map((opt) => {
            if (opt.id === optionId) {
              return { ...opt, vote_count: opt.vote_count + 1 };
            }
            return opt;
          });
          const newTotal = newOptions.reduce(
            (sum, opt) => sum + opt.vote_count,
            0
          );
          return {
            ...prev,
            total_votes: newTotal,
            options: newOptions.map((opt) => ({
              ...opt,
              percentage: newTotal > 0 ? (opt.vote_count / newTotal) * 100 : 0,
            })),
          };
        });
      }, 300);
    },
    [hasVoted, localPoll.is_multiple_choice, selectedOptions]
  );

  const isExpired = localPoll.expires_at
    ? new Date(localPoll.expires_at) < new Date()
    : false;

  const showResults = hasVoted || isExpired;

  const timeRemaining = localPoll.expires_at
    ? Math.max(
        0,
        Math.floor(
          (new Date(localPoll.expires_at).getTime() - Date.now()) / 3600000
        )
      )
    : null;

  const getHighestVotedOption = () => {
    if (!showResults) return null;
    return localPoll.options.reduce(
      (max, opt) => (opt.vote_count > (max?.vote_count ?? 0) ? opt : max),
      localPoll.options[0]
    );
  };

  const highestVoted = getHighestVotedOption();

  if (!localPoll.options || localPoll.options.length === 0) return null;

  return (
    <div
      className={cn(
        "rounded-xl border bg-muted/30 p-4 space-y-3",
        className
      )}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <BarChart3 className="h-4 w-4 text-primary" />
          <span className="text-sm font-medium">{localPoll.question}</span>
        </div>
        {isExpired && (
          <Badge variant="ghost" size="sm" className="text-xs">
            Closed
          </Badge>
        )}
      </div>

      <div className="space-y-2">
        {localPoll.options.map((option) => {
          const isSelected = selectedOptions.has(option.id);
          const isHighest =
            showResults && highestVoted?.id === option.id;
          const isAnimating = animatingOption === option.id;

          return (
            <motion.button
              key={option.id}
              onClick={() => handleVote(option.id)}
              disabled={hasVoted || isExpired}
              animate={
                isAnimating ? { scale: [1, 1.02, 1] } : { scale: 1 }
              }
              transition={{ duration: 0.3 }}
              className={cn(
                "relative w-full rounded-lg border p-3 text-left transition-all group",
                showResults && isSelected && "border-primary",
                showResults && isHighest && "border-success",
                !showResults && "hover:border-primary hover:bg-accent",
                (hasVoted || isExpired) && "cursor-default"
              )}
            >
              <div className="relative z-10 flex items-center justify-between">
                <div className="flex items-center gap-2 min-w-0">
                  {localPoll.is_multiple_choice && !showResults && (
                    <div
                      className={cn(
                        "flex h-4 w-4 shrink-0 items-center justify-center rounded border transition-colors",
                        isSelected
                          ? "border-primary bg-primary text-primary-foreground"
                          : "border-muted-foreground"
                      )}
                    >
                      {isSelected && <Check className="h-3 w-3" />}
                    </div>
                  )}
                  {!localPoll.is_multiple_choice && !showResults && (
                    <div
                      className={cn(
                        "flex h-4 w-4 shrink-0 items-center justify-center rounded-full border transition-colors",
                        isSelected
                          ? "border-primary"
                          : "border-muted-foreground"
                      )}
                    >
                      {isSelected && (
                        <div className="h-2.5 w-2.5 rounded-full bg-primary" />
                      )}
                    </div>
                  )}
                  <span className="text-sm truncate">{option.text}</span>
                </div>
                {showResults && (
                  <span className="text-sm font-medium tabular-nums">
                    {Math.round(option.percentage)}%
                  </span>
                )}
              </div>

              {showResults && (
                <motion.div
                  initial={{ width: 0 }}
                  animate={{
                    width: `${Math.max(option.percentage, 2)}%`,
                  }}
                  transition={{ duration: 0.5, ease: "easeOut" }}
                  className={cn(
                    "absolute inset-0 rounded-lg",
                    isHighest
                      ? "bg-success/10 dark:bg-success/20"
                      : isSelected
                        ? "bg-primary/10 dark:bg-primary/20"
                        : "bg-muted"
                  )}
                />
              )}
            </motion.button>
          );
        })}
      </div>

      <div className="flex items-center justify-between text-xs text-muted-foreground">
        <span>
          {formatNumber(localPoll.total_votes)}{" "}
          {localPoll.total_votes === 1 ? "vote" : "votes"}
          {localPoll.is_multiple_choice && " · Multiple choice"}
        </span>
        {timeRemaining !== null && !isExpired && (
          <span className="flex items-center gap-1">
            <Clock className="h-3 w-3" />
            {timeRemaining > 24
              ? `${Math.floor(timeRemaining / 24)}d remaining`
              : `${timeRemaining}h remaining`}
          </span>
        )}
        {localPoll.is_multiple_choice && !showResults && (
          <span className="text-xs text-muted-foreground">
            {selectedOptions.size > 0
              ? `${selectedOptions.size} selected`
              : "Select options"}
          </span>
        )}
      </div>
    </div>
  );
}
