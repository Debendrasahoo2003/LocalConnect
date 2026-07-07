"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import {
  Search,
  Plus,
  LayoutGrid,
  List,
  SlidersHorizontal,
  X,
} from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Select,
  SelectTrigger,
  SelectValue,
  SelectContent,
  SelectItem,
} from "@/components/ui/select";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { InfiniteScroll } from "@/components/shared/infinite-scroll";
import {
  MarketplaceCard,
  MarketplaceCardSkeleton,
} from "@/components/marketplace/marketplace-card";
import { useInfiniteScroll } from "@/hooks/use-query";
import { useDebounce } from "@/hooks/use-debounce";
import { useIsMobile } from "@/hooks/use-media-query";
import type { MarketplaceListing } from "@/types";

const CATEGORIES = [
  "All",
  "Furniture",
  "Electronics",
  "Clothing",
  "Books",
  "Toys",
  "Sports",
  "Tools",
  "Garden",
  "Automotive",
  "Free",
] as const;

const CONDITIONS = [
  { value: "", label: "Any Condition" },
  { value: "new", label: "New" },
  { value: "like_new", label: "Like New" },
  { value: "good", label: "Good" },
  { value: "fair", label: "Fair" },
  { value: "poor", label: "Poor" },
] as const;

const SORT_OPTIONS = [
  { value: "newest", label: "Newest" },
  { value: "price_asc", label: "Price: Low to High" },
  { value: "price_desc", label: "Price: High to Low" },
  { value: "nearest", label: "Nearest" },
] as const;

export default function MarketplacePage() {
  const router = useRouter();
  const isMobile = useIsMobile();
  const [searchQuery, setSearchQuery] = useState("");
  const [category, setCategory] = useState("All");
  const [condition, setCondition] = useState("");
  const [sortBy, setSortBy] = useState("newest");
  const [priceMin, setPriceMin] = useState("");
  const [priceMax, setPriceMax] = useState("");
  const [viewMode, setViewMode] = useState<"grid" | "list">("grid");
  const [filterOpen, setFilterOpen] = useState(false);
  const debouncedSearch = useDebounce(searchQuery, 300);

  const params: Record<string, unknown> = { sort_by: sortBy };
  if (debouncedSearch) params.search = debouncedSearch;
  if (category !== "All") params.category = category;
  if (condition) params.condition = condition;
  if (priceMin) params.price_min = Number(priceMin);
  if (priceMax) params.price_max = Number(priceMax);

  const {
    data,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    isLoading,
    isError,
    refetch,
  } = useInfiniteScroll<MarketplaceListing>(["marketplace", sortBy], "/marketplace", params);

  const listings = data?.pages.flatMap((page) => page.data ?? page) ?? [];
  const hasActiveFilters = category !== "All" || condition !== "" || priceMin !== "" || priceMax !== "";

  const clearFilters = () => {
    setCategory("All");
    setCondition("");
    setPriceMin("");
    setPriceMax("");
  };

  const FilterContent = () => (
    <div className="space-y-6">
      <div>
        <label className="text-sm font-medium">Condition</label>
        <Select value={condition} onValueChange={setCondition}>
          <SelectTrigger className="mt-1">
            <SelectValue placeholder="Any Condition" />
          </SelectTrigger>
          <SelectContent>
            {CONDITIONS.map((c) => (
              <SelectItem key={c.value} value={c.value}>{c.label}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
      <div>
        <label className="text-sm font-medium">Price Range</label>
        <div className="mt-1 flex items-center gap-2">
          <Input
            type="number"
            placeholder="Min"
            value={priceMin}
            onChange={(e) => setPriceMin(e.target.value)}
          />
          <span className="text-muted-foreground">-</span>
          <Input
            type="number"
            placeholder="Max"
            value={priceMax}
            onChange={(e) => setPriceMax(e.target.value)}
          />
        </div>
      </div>
      <div>
        <label className="text-sm font-medium">Sort By</label>
        <Select value={sortBy} onValueChange={setSortBy}>
          <SelectTrigger className="mt-1">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {SORT_OPTIONS.map((s) => (
              <SelectItem key={s.value} value={s.value}>{s.label}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
      {hasActiveFilters && (
        <Button variant="ghost" size="sm" className="w-full gap-2" onClick={clearFilters}>
          <X className="h-4 w-4" />
          Clear all filters
        </Button>
      )}
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold">Marketplace</h1>
          <p className="text-sm text-muted-foreground">Buy, sell, and trade with your neighbors</p>
        </div>
        <Button onClick={() => router.push("/marketplace/create")}>
          <Plus className="h-4 w-4" />
          Create Listing
        </Button>
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search listings..."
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

      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="text-sm text-muted-foreground">
            {listings.length} listings
          </span>
          {hasActiveFilters && (
            <Badge variant="outline" className="cursor-pointer" onClick={clearFilters}>
              <X className="h-3 w-3 mr-1" />
              Clear
            </Badge>
          )}
        </div>
        <div className="flex items-center gap-2">
          {isMobile ? (
            <Sheet open={filterOpen} onOpenChange={setFilterOpen}>
              <SheetTrigger asChild>
                <Button variant="outline" size="sm" className="gap-2">
                  <SlidersHorizontal className="h-4 w-4" />
                  Filters
                </Button>
              </SheetTrigger>
              <SheetContent side="bottom" className="rounded-t-xl">
                <SheetHeader>
                  <SheetTitle>Filters</SheetTitle>
                </SheetHeader>
                <div className="mt-4">
                  <FilterContent />
                </div>
              </SheetContent>
            </Sheet>
          ) : (
            <div className="hidden md:flex items-center gap-2">
              <Select value={condition} onValueChange={setCondition}>
                <SelectTrigger className="w-[130px]">
                  <SelectValue placeholder="Condition" />
                </SelectTrigger>
                <SelectContent>
                  {CONDITIONS.map((c) => (
                    <SelectItem key={c.value} value={c.value}>{c.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Input
                type="number"
                placeholder="Min $"
                value={priceMin}
                onChange={(e) => setPriceMin(e.target.value)}
                className="w-20"
              />
              <Input
                type="number"
                placeholder="Max $"
                value={priceMax}
                onChange={(e) => setPriceMax(e.target.value)}
                className="w-20"
              />
              <Select value={sortBy} onValueChange={setSortBy}>
                <SelectTrigger className="w-[140px]">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {SORT_OPTIONS.map((s) => (
                    <SelectItem key={s.value} value={s.value}>{s.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          )}
          <div className="flex items-center rounded-lg border">
            <Button
              variant={viewMode === "grid" ? "secondary" : "ghost"}
              size="icon-sm"
              onClick={() => setViewMode("grid")}
            >
              <LayoutGrid className="h-4 w-4" />
            </Button>
            <Button
              variant={viewMode === "list" ? "secondary" : "ghost"}
              size="icon-sm"
              onClick={() => setViewMode("list")}
            >
              <List className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>

      {isLoading ? (
        viewMode === "grid" ? (
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <MarketplaceCardSkeleton key={i} />
            ))}
          </div>
        ) : (
          <div className="space-y-3">
            {Array.from({ length: 5 }).map((_, i) => (
              <MarketplaceCardSkeleton key={i} variant="list" />
            ))}
          </div>
        )
      ) : isError ? (
        <ErrorState onRetry={() => refetch()} />
      ) : listings.length === 0 ? (
        <EmptyState
          icon={Search}
          title="No listings found"
          description={
            debouncedSearch ? `No results for "${debouncedSearch}"` : "No listings available yet"
          }
          actionLabel="Create Listing"
          onAction={() => router.push("/marketplace/create")}
        />
      ) : (
        <InfiniteScroll
          loadMore={() => fetchNextPage()}
          hasMore={!!hasNextPage}
          isLoading={isFetchingNextPage}
        >
          {viewMode === "grid" ? (
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
              {listings.map((l) => (
                <MarketplaceCard key={l.id} listing={l as MarketplaceListing} variant="grid" />
              ))}
            </div>
          ) : (
            <div className="space-y-3">
              {listings.map((l) => (
                <MarketplaceCard key={l.id} listing={l as MarketplaceListing} variant="list" />
              ))}
            </div>
          )}
        </InfiniteScroll>
      )}
    </div>
  );
}
