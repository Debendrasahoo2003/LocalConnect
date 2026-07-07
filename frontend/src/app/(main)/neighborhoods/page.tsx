"use client";

import { useState, useCallback } from "react";
import { Search, Plus, SlidersHorizontal } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { InfiniteScroll } from "@/components/shared/infinite-scroll";
import {
  NeighborhoodCard,
  NeighborhoodCardSkeleton,
} from "@/components/neighborhoods/neighborhood-card";
import { useInfiniteScroll } from "@/hooks/use-query";
import { useAuth } from "@/providers/auth-provider";
import { apiPost } from "@/lib/api-client";
import { useQueryClient } from "@tanstack/react-query";
import type { Neighborhood } from "@/types";
import type { Role } from "@/types";
import { useRouter } from "next/navigation";
import { useDebounce } from "@/hooks/use-debounce";

const FILTERS = [
  { value: "nearby", label: "Nearby" },
  { value: "popular", label: "Popular" },
  { value: "yours", label: "Your Neighborhoods" },
] as const;

type FilterValue = (typeof FILTERS)[number]["value"];

export default function NeighborhoodsPage() {
  const router = useRouter();
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [searchQuery, setSearchQuery] = useState("");
  const [activeFilter, setActiveFilter] = useState<FilterValue>("nearby");
  const debouncedSearch = useDebounce(searchQuery, 300);

  const params: Record<string, unknown> = {};
  if (debouncedSearch) params.search = debouncedSearch;
  if (activeFilter === "yours" && user?.id) params.user_id = user.id;

  const {
    data,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    isLoading,
    isError,
    refetch,
  } = useInfiniteScroll<Neighborhood>(
    ["neighborhoods", activeFilter],
    "/neighborhoods",
    params
  );

  const neighborhoods = data?.pages.flatMap((page) => page.data ?? page) ?? [];

  const handleJoin = useCallback(
    async (id: string) => {
      try {
        await apiPost(`/neighborhoods/${id}/join`);
        queryClient.invalidateQueries({ queryKey: ["neighborhoods"] });
      } catch {
        // handle error
      }
    },
    [queryClient]
  );

  const handleLeave = useCallback(
    async (id: string) => {
      try {
        await apiPost(`/neighborhoods/${id}/leave`);
        queryClient.invalidateQueries({ queryKey: ["neighborhoods"] });
      } catch {
        // handle error
      }
    },
    [queryClient]
  );

  const isAdmin = user?.role === ("admin" as Role);

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold">Neighborhoods</h1>
          <p className="text-sm text-muted-foreground">
            Find and join neighborhoods in your area
          </p>
        </div>
        {isAdmin && (
          <Button onClick={() => router.push("/neighborhoods/create")}>
            <Plus className="h-4 w-4" />
            Create Neighborhood
          </Button>
        )}
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search neighborhoods..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="pl-10"
        />
      </div>

      <Tabs
        value={activeFilter}
        onValueChange={(v) => setActiveFilter(v as FilterValue)}
      >
        <div className="flex items-center justify-between overflow-x-auto">
          <TabsList>
            {FILTERS.map((f) => (
              <TabsTrigger key={f.value} value={f.value}>
                {f.label}
              </TabsTrigger>
            ))}
          </TabsList>
          <Button variant="outline" size="sm" className="shrink-0 gap-2">
            <SlidersHorizontal className="h-4 w-4" />
            Filters
          </Button>
        </div>

        {FILTERS.map((f) => (
          <TabsContent key={f.value} value={f.value} className="mt-4">
            {isLoading ? (
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {Array.from({ length: 6 }).map((_, i) => (
                  <NeighborhoodCardSkeleton key={i} />
                ))}
              </div>
            ) : isError ? (
              <ErrorState onRetry={() => refetch()} />
            ) : neighborhoods.length === 0 ? (
              <EmptyState
                icon={Search}
                title="No neighborhoods found"
                description={
                  debouncedSearch
                    ? `No results for "${debouncedSearch}"`
                    : "No neighborhoods available in this area"
                }
                actionLabel={isAdmin ? "Create Neighborhood" : undefined}
                onAction={
                  isAdmin
                    ? () => router.push("/neighborhoods/create")
                    : undefined
                }
              />
            ) : (
              <InfiniteScroll
                loadMore={() => fetchNextPage()}
                hasMore={!!hasNextPage}
                isLoading={isFetchingNextPage}
              >
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {neighborhoods.map((n) => (
                    <NeighborhoodCard
                      key={n.id}
                      neighborhood={n as Neighborhood}
                      onJoin={handleJoin}
                      onLeave={handleLeave}
                    />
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
