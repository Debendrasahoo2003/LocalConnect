"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import {
  ShieldAlert,
  Plus,
  Map,
  List,
  AlertTriangle,
  Flame,
} from "lucide-react";
import { cn, formatNumber } from "@/lib/utils";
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
import { SafetyAlertCard, SafetyAlertCardSkeleton } from "@/components/safety/safety-alert-card";
import { useInfiniteScroll } from "@/hooks/use-query";
import type { SafetyAlert } from "@/types";

const ALERT_TYPES = [
  { value: "", label: "All Types" },
  { value: "crime", label: "Crime" },
  { value: "road", label: "Road" },
  { value: "power", label: "Power" },
  { value: "weather", label: "Weather" },
  { value: "lost_found", label: "Lost/Found" },
  { value: "other", label: "Other" },
] as const;

const SEVERITY_ORDER = ["critical", "high", "medium", "low"];

export default function SafetyPage() {
  const router = useRouter();
  const [alertType, setAlertType] = useState("");
  const [viewMode, setViewMode] = useState<"list" | "map">("list");

  const params: Record<string, unknown> = {};
  if (alertType) params.alert_type = alertType;

  const {
    data,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    isLoading,
    isError,
    refetch,
  } = useInfiniteScroll<SafetyAlert>(["safety-alerts"], "/safety-alerts", params);

  const allAlerts = data?.pages.flatMap((page) => page.data ?? page) ?? [];
  const sortedAlerts = [...allAlerts].sort(
    (a, b) => SEVERITY_ORDER.indexOf(a.severity) - SEVERITY_ORDER.indexOf(b.severity)
  );
  const activeCount = allAlerts.filter((a) => a.status !== "resolved").length;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold">Safety Alerts</h1>
          <p className="text-sm text-muted-foreground">Stay informed about what&apos;s happening in your area</p>
        </div>
        <Button onClick={() => router.push("/safety/create")}>
          <Plus className="h-4 w-4" />
          Report Alert
        </Button>
      </div>

      {activeCount > 0 && (
        <div
          className={cn(
            "rounded-lg border p-4 flex items-center gap-3",
            "bg-destructive/5 border-destructive/20"
          )}
        >
          <Flame className="h-5 w-5 text-destructive" />
          <div>
            <p className="text-sm font-semibold">{activeCount} Active Alerts</p>
            <p className="text-xs text-muted-foreground">In your area and nearby neighborhoods</p>
          </div>
        </div>
      )}

      <div className="flex items-center justify-between gap-2">
        <div className="overflow-x-auto -mx-4 px-4 flex-1">
          <div className="flex items-center gap-2">
            {ALERT_TYPES.map((type) => (
              <Badge
                key={type.value}
                variant={alertType === type.value ? "default" : "secondary"}
                className="cursor-pointer whitespace-nowrap shrink-0"
                onClick={() => setAlertType(type.value)}
              >
                {type.label}
              </Badge>
            ))}
          </div>
        </div>
        <div className="flex items-center rounded-lg border shrink-0">
          <Button
            variant={viewMode === "list" ? "secondary" : "ghost"}
            size="icon-sm"
            onClick={() => setViewMode("list")}
          >
            <List className="h-4 w-4" />
          </Button>
          <Button
            variant={viewMode === "map" ? "secondary" : "ghost"}
            size="icon-sm"
            onClick={() => setViewMode("map")}
          >
            <Map className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {viewMode === "map" ? (
        <div className="flex items-center justify-center rounded-lg border bg-muted h-[400px]">
          <div className="text-center">
            <Map className="h-10 w-10 text-muted-foreground mx-auto mb-2" />
            <p className="text-sm text-muted-foreground">Map view coming soon</p>
          </div>
        </div>
      ) : isLoading ? (
        <div className="space-y-3">
          {Array.from({ length: 5 }).map((_, i) => (
            <SafetyAlertCardSkeleton key={i} />
          ))}
        </div>
      ) : isError ? (
        <ErrorState onRetry={() => refetch()} />
      ) : sortedAlerts.length === 0 ? (
        <EmptyState
          icon={ShieldAlert}
          title="No alerts"
          description="No safety alerts in your area right now"
          actionLabel="Report Alert"
          onAction={() => router.push("/safety/create")}
        />
      ) : (
        <InfiniteScroll
          loadMore={() => fetchNextPage()}
          hasMore={!!hasNextPage}
          isLoading={isFetchingNextPage}
        >
          <div className="space-y-3">
            {sortedAlerts.map((alert) => (
              <SafetyAlertCard key={alert.id} alert={alert as SafetyAlert} />
            ))}
          </div>
        </InfiniteScroll>
      )}
    </div>
  );
}
