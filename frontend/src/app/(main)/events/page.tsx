"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Calendar, Plus, LayoutGrid } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import {
  Select,
  SelectTrigger,
  SelectValue,
  SelectContent,
  SelectItem,
} from "@/components/ui/select";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { InfiniteScroll } from "@/components/shared/infinite-scroll";
import { EventCard, EventCardSkeleton } from "@/components/events/event-card";
import { useInfiniteScroll } from "@/hooks/use-query";
import type { LocalEvent } from "@/types";

const EVENT_TABS = [
  { value: "upcoming", label: "Upcoming" },
  { value: "this_week", label: "This Week" },
  { value: "this_month", label: "This Month" },
  { value: "past", label: "Past" },
] as const;

const CATEGORIES = [
  { value: "", label: "All Categories" },
  { value: "community", label: "Community" },
  { value: "social", label: "Social" },
  { value: "educational", label: "Educational" },
  { value: "sports", label: "Sports" },
  { value: "food", label: "Food" },
  { value: "charity", label: "Charity" },
  { value: "other", label: "Other" },
] as const;

export default function EventsPage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState("upcoming");
  const [category, setCategory] = useState("");
  const [viewMode, setViewMode] = useState<"grid" | "calendar">("grid");

  const params: Record<string, unknown> = { time_filter: activeTab };
  if (category) params.category = category;

  const {
    data,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    isLoading,
    isError,
    refetch,
  } = useInfiniteScroll<LocalEvent>(["events", activeTab], "/events", params);

  const events = data?.pages.flatMap((page) => page.data ?? page) ?? [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold">Events</h1>
          <p className="text-sm text-muted-foreground">Discover events happening in your community</p>
        </div>
        <Button onClick={() => router.push("/events/create")}>
          <Plus className="h-4 w-4" />
          Create Event
        </Button>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <div className="flex items-center justify-between overflow-x-auto">
          <TabsList>
            {EVENT_TABS.map((tab) => (
              <TabsTrigger key={tab.value} value={tab.value}>
                {tab.label}
              </TabsTrigger>
            ))}
          </TabsList>
          <div className="flex items-center gap-2 shrink-0">
            <Select value={category} onValueChange={setCategory}>
              <SelectTrigger className="w-[140px]">
                <SelectValue placeholder="Category" />
              </SelectTrigger>
              <SelectContent>
                {CATEGORIES.map((c) => (
                  <SelectItem key={c.value} value={c.value}>{c.label}</SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Button
              variant="outline"
              size="icon"
              onClick={() => setViewMode(viewMode === "grid" ? "calendar" : "grid")}
            >
              <LayoutGrid className="h-4 w-4" />
            </Button>
          </div>
        </div>

        {EVENT_TABS.map((tab) => (
          <TabsContent key={tab.value} value={tab.value} className="mt-6">
            {viewMode === "calendar" ? (
              <div className="rounded-lg border p-4 text-center text-sm text-muted-foreground">
                <Calendar className="h-8 w-8 mx-auto mb-2" />
                Calendar view coming soon
              </div>
            ) : isLoading ? (
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {Array.from({ length: 6 }).map((_, i) => (
                  <EventCardSkeleton key={i} />
                ))}
              </div>
            ) : isError ? (
              <ErrorState onRetry={() => refetch()} />
            ) : events.length === 0 ? (
              <EmptyState
                icon={Calendar}
                title="No events found"
                description={`No ${tab.label.toLowerCase()} events available`}
                actionLabel="Create Event"
                onAction={() => router.push("/events/create")}
              />
            ) : (
              <InfiniteScroll
                loadMore={() => fetchNextPage()}
                hasMore={!!hasNextPage}
                isLoading={isFetchingNextPage}
              >
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {events.map((e) => (
                    <EventCard key={e.id} event={e as LocalEvent} />
                  ))}
                </div>
              </InfiniteScroll>
            )}
          </TabsContent>
        ))}
      </Tabs>
    </div>
  );
}
