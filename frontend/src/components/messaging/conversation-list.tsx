"use client";

import { Search } from "lucide-react";
import { cn, formatRelativeDate } from "@/lib/utils";
import { Input } from "@/components/ui/input";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { useDebounce } from "@/hooks/use-debounce";
import { getInitials } from "@/lib/utils";
import type { ChatGroup } from "@/types";

interface ConversationListProps {
  conversations: ChatGroup[];
  activeId?: string;
  onSelect: (id: string) => void;
  onSearchChange?: (query: string) => void;
  isLoading?: boolean;
  className?: string;
}

export function ConversationList({
  conversations,
  activeId,
  onSelect,
  onSearchChange,
  isLoading,
  className,
}: ConversationListProps) {
  return (
    <div className={cn("flex flex-col h-full", className)}>
      <div className="p-3 border-b">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search conversations..."
            className="pl-10"
            onChange={(e) => onSearchChange?.(e.target.value)}
          />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto">
        {isLoading ? (
          <div className="space-y-1 p-2">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="flex items-center gap-3 p-3">
                <Skeleton className="h-10 w-10 rounded-full shrink-0" />
                <div className="flex-1 space-y-2">
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-3 w-full" />
                </div>
              </div>
            ))}
          </div>
        ) : conversations.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full p-4 text-center">
            <p className="text-sm text-muted-foreground">No conversations yet</p>
          </div>
        ) : (
          <div className="space-y-0.5 p-2">
            {conversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => onSelect(conv.id)}
                className={cn(
                  "flex items-center gap-3 w-full rounded-lg p-3 text-left transition-colors hover:bg-accent",
                  activeId === conv.id && "bg-accent"
                )}
              >
                <div className="relative shrink-0">
                  <Avatar className="h-10 w-10">
                    <AvatarImage src={conv.avatar_url || undefined} />
                    <AvatarFallback>{getInitials(conv.name)}</AvatarFallback>
                  </Avatar>
                  <span
                    className={cn(
                      "absolute -bottom-0.5 -right-0.5 h-3 w-3 rounded-full border-2 border-background",
                      Math.random() > 0.5 ? "bg-success" : "bg-muted-foreground"
                    )}
                  />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-medium truncate">{conv.name}</span>
                    {conv.last_message && (
                      <span className="text-xs text-muted-foreground shrink-0">
                        {formatRelativeDate(conv.last_message.created_at)}
                      </span>
                    )}
                  </div>
                  {conv.last_message ? (
                    <p className="text-xs text-muted-foreground truncate mt-0.5">
                      {conv.last_message.sender.full_name}: {conv.last_message.content}
                    </p>
                  ) : (
                    <p className="text-xs text-muted-foreground mt-0.5">No messages yet</p>
                  )}
                </div>
                {conv.unread_count > 0 && (
                  <Badge variant="default" className="h-5 min-w-5 rounded-full p-0 flex items-center justify-center text-[10px]">
                    {conv.unread_count > 99 ? "99+" : conv.unread_count}
                  </Badge>
                )}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export function ConversationListSkeleton() {
  return (
    <div className="space-y-1 p-2">
      {Array.from({ length: 5 }).map((_, i) => (
        <div key={i} className="flex items-center gap-3 p-3">
          <Skeleton className="h-10 w-10 rounded-full shrink-0" />
          <div className="flex-1 space-y-2">
            <Skeleton className="h-4 w-3/4" />
            <Skeleton className="h-3 w-full" />
          </div>
        </div>
      ))}
    </div>
  );
}
