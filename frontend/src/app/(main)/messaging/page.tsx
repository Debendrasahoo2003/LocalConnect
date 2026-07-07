"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { Plus, MessageSquare, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import { EmptyState } from "@/components/shared/empty-state";
import { ConversationList } from "@/components/messaging/conversation-list";
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api-client";
import { useIsMobile } from "@/hooks/use-media-query";
import type { ChatGroup } from "@/types";

export default function MessagingPage() {
  const router = useRouter();
  const isMobile = useIsMobile();
  const [searchQuery, setSearchQuery] = useState("");

  const params: Record<string, unknown> = {};
  if (searchQuery) params.search = searchQuery;

  const { data, isLoading } = useQuery({
    queryKey: ["conversations", params],
    queryFn: () => apiGet<{ data: ChatGroup[] }>("/messages/groups", params),
  });

  const conversations = data?.data ?? [];

  const handleSelectConversation = useCallback(
    (id: string) => {
      router.push(`/messages/${id}`);
    },
    [router]
  );

  return (
    <div className="flex h-[calc(100vh-8rem)] -mx-4 -mt-6">
      <div className="w-full lg:w-80 border-r bg-background flex flex-col">
        <div className="flex items-center justify-between p-4 border-b">
          <h1 className="text-lg font-bold">Messages</h1>
          <Button variant="ghost" size="icon">
            <Plus className="h-5 w-5" />
          </Button>
        </div>

        <ConversationList
          conversations={conversations}
          onSelect={handleSelectConversation}
          onSearchChange={setSearchQuery}
          isLoading={isLoading}
        />
      </div>

      <div className="hidden lg:flex flex-1 items-center justify-center bg-muted/30">
        <div className="text-center max-w-sm">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-muted mx-auto mb-4">
            <MessageSquare className="h-8 w-8 text-muted-foreground" />
          </div>
          <h2 className="text-lg font-semibold">Your Messages</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Select a conversation or start a new one
          </p>
          <Button className="mt-4 gap-2">
            <Plus className="h-4 w-4" />
            New Message
          </Button>
        </div>
      </div>
    </div>
  );
}
