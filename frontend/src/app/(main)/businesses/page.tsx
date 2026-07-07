"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Search, Star, TrendingUp, MapPin, Plus } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { ErrorState } from "@/components/shared/error-state";
import { EmptyState } from "@/components/shared/empty-state";
import { BusinessCard, BusinessCardSkeleton } from "@/components/businesses/business-card";
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api-client";
import { useDebounce } from "@/hooks/use-debounce";
import { useAuth } from "@/providers/auth-provider";
import type { Business } from "@/types";

const CATEGORIES = [
  "All",
  "Restaurants",
  "Retail",
  "Services",
  "Health",
  "Education",
  "Entertainment",
  "Real Estate",
  "Automotive",
  "Professional",
  "Other",
] as const;

export default function BusinessesPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [searchQuery, setSearchQuery] = useState("");
  const [category, setCategory] = useState("All");
  const debouncedSearch = useDebounce(searchQuery, 300);

  const params: Record<string, unknown> = {};
  if (debouncedSearch) params.search = debouncedSearch;
  if (category !== "All") params.category = category;

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["businesses", params],
    queryFn: () => apiGet<{ data: Business[] }>("/businesses", params),
  });

  const { data: featuredData } = useQuery({
    queryKey: ["businesses", "featured"],
    queryFn: () => apiGet<{ data: Business[] }>("/businesses", { featured: true, per_page: 5 }),
  });

  const { data: topRatedData } = useQuery({
    queryKey: ["businesses", "top-rated"],
    queryFn: () => apiGet<{ data: Business[] }>("/businesses", { sort_by: "rating", per_page: 6 }),
  });

  const businesses = data?.data ?? [];
  const featured = featuredData?.data ?? [];
  const topRated = topRatedData?.data ?? [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold">Local Businesses</h1>
          <p className="text-sm text-muted-foreground">Discover and support local businesses in your community</p>
        </div>
        <Button onClick={() => router.push("/businesses/create")}>
          <Plus className="h-4 w-4" />
          Add Business
        </Button>
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search businesses..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="pl-10"
        />
      </div>

      <div className="flex items-center gap-2 overflow-x-auto pb-2 -mx-4 px-4">
        {CATEGORIES.map((cat) => (
          <Badge
            key={cat}
            variant={category === cat ? "default" : "secondary"}
            className="cursor-pointer whitespace-nowrap shrink-0"
            onClick={() => setCategory(cat)}
          >
            {cat}
          </Badge>
        ))}
      </div>

      {featured.length > 0 && (
        <section>
          <h2 className="text-lg font-semibold mb-3 flex items-center gap-2">
            <Star className="h-5 w-5 text-yellow-500" />
            Featured Businesses
          </h2>
          <div className="flex gap-4 overflow-x-auto pb-2 -mx-4 px-4 snap-x">
            {featured.map((b) => (
              <div key={b.id} className="min-w-[280px] snap-start">
                <BusinessCard business={b} />
              </div>
            ))}
          </div>
        </section>
      )}

      {topRated.length > 0 && (
        <section>
          <h2 className="text-lg font-semibold mb-3 flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-primary" />
            Top Rated
          </h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {topRated.map((b) => (
              <BusinessCard key={b.id} business={b} />
            ))}
          </div>
        </section>
      )}

      <section>
        <h2 className="text-lg font-semibold mb-3">
          {debouncedSearch ? `Results for "${debouncedSearch}"` : "Nearby Businesses"}
        </h2>
        {isLoading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <BusinessCardSkeleton key={i} />
            ))}
          </div>
        ) : isError ? (
          <ErrorState onRetry={() => refetch()} />
        ) : businesses.length === 0 ? (
          <EmptyState
            icon={Search}
            title="No businesses found"
            description={
              debouncedSearch ? `No results for "${debouncedSearch}"` : "No businesses in your area yet"
            }
            actionLabel="Add Business"
            onAction={() => router.push("/businesses/create")}
          />
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {businesses.map((b) => (
              <BusinessCard key={b.id} business={b} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
