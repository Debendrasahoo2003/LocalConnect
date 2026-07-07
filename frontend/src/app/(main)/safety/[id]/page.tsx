"use client";

import { useParams, useRouter } from "next/navigation";
import {
  ShieldAlert,
  MapPin,
  Clock,
  ChevronLeft,
  Flag,
  AlertTriangle,
  Flame,
  Zap,
  CheckCircle,
  User,
  Share2,
} from "lucide-react";
import { cn, formatDate, formatRelativeDate } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { PageLoader } from "@/components/shared/loading-spinner";
import { ErrorState } from "@/components/shared/error-state";
import { SafetyAlertCard } from "@/components/safety/safety-alert-card";
import { useQuery } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import type { SafetyAlert } from "@/types";

interface SeverityStyle {
  color: string;
  label: string;
  icon: typeof AlertTriangle;
}
const severityConfig: Record<string, SeverityStyle> = {
  low: { color: "green", label: "Low", icon: ShieldAlert },
  medium: { color: "yellow", label: "Medium", icon: AlertTriangle },
  high: { color: "orange", label: "High", icon: Flame },
  critical: { color: "red", label: "Critical", icon: Zap },
} as Record<string, SeverityStyle>;

interface StatusStyle {
  variant: "warning" | "info" | "success" | "default";
  label: string;
}
const statusConfig: Record<string, StatusStyle> = {
  reported: { variant: "warning", label: "Reported" },
  verified: { variant: "info", label: "Verified" },
  resolved: { variant: "success", label: "Resolved" },
} as Record<string, StatusStyle>;

export default function SafetyAlertDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;
  const { user } = useAuth();

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["safety-alert", id],
    queryFn: () => apiGet<{ alert: SafetyAlert }>(`/safety-alerts/${id}`),
    enabled: !!id,
  });

  const { data: nearbyData } = useQuery({
    queryKey: ["safety-alerts-nearby", id],
    queryFn: () =>
      apiGet<{ data: SafetyAlert[] }>("/safety-alerts", {
        per_page: 3,
        exclude_id: id,
      }),
    enabled: !!id,
  });

  const alert = data?.alert;
  const nearby = nearbyData?.data ?? [];

  const sv = severityConfig[alert?.severity ?? "medium"]!;
  const SeverityIcon = sv.icon;
  const status = (alert ? statusConfig[alert.status] ?? statusConfig.reported : statusConfig.reported)!;

  const handleShare = async () => {
    if (navigator.share) {
      try { await navigator.share({ title: alert?.title, url: window.location.href }); } catch {}
    } else {
      await navigator.clipboard.writeText(window.location.href);
    }
  };

  const handleConfirm = async () => {
    if (!alert) return;
    try {
      await apiPost(`/safety-alerts/${alert.id}/confirm`);
      refetch();
    } catch {}
  };

  if (isLoading) return <PageLoader />;
  if (isError || !alert) return <ErrorState onRetry={() => refetch()} />;

  return (
    <div className="space-y-6 max-w-3xl mx-auto">
      <div className="flex items-center justify-between">
        <Button variant="ghost" size="sm" onClick={() => router.back()} className="gap-2">
          <ChevronLeft className="h-4 w-4" />
          Back
        </Button>
        <div className="flex gap-1">
          <Button variant="outline" size="icon" onClick={handleShare}>
            <Share2 className="h-4 w-4" />
          </Button>
          <Button variant="outline" size="sm" className="gap-2 text-destructive">
            <Flag className="h-4 w-4" />
            Report
          </Button>
        </div>
      </div>

      <Card>
        <CardContent className="p-6">
          <div className="flex items-start gap-4">
            <div
              className={cn(
                "flex h-14 w-14 shrink-0 items-center justify-center rounded-full",
                `bg-${sv.color}-500/15`
              )}
            >
              <SeverityIcon className={cn("h-7 w-7", `text-${sv.color}-500`)} />
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-start justify-between gap-3">
                <h1 className="text-xl font-bold">{alert.title}</h1>
                <Badge variant={status.variant} size="lg" className="shrink-0">
                  {status.label}
                </Badge>
              </div>
              <div className="mt-2 flex flex-wrap items-center gap-3">
                <Badge
                  variant="outline"
                  className={cn(
                    `text-${sv.color}-600 border-${sv.color}-300 dark:border-${sv.color}-700`
                  )}
                >
                  <SeverityIcon className="h-3 w-3 mr-1" />
                  {sv.label} Severity
                </Badge>
                <span className="flex items-center gap-1 text-sm text-muted-foreground">
                  <Clock className="h-4 w-4" />
                  {formatDate(alert.created_at, "MMM d, yyyy h:mm a")}
                </span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-6">
          <h2 className="font-semibold mb-3">Description</h2>
          <p className="text-sm text-muted-foreground whitespace-pre-line">{alert.description}</p>
        </CardContent>
      </Card>

      <div className="rounded-lg border p-4">
        <div className="flex items-start gap-3">
          <MapPin className="h-5 w-5 text-muted-foreground mt-0.5" />
          <div>
            <p className="text-sm font-medium">Location</p>
            <p className="text-sm text-muted-foreground">{alert.location.address}</p>
          </div>
        </div>
        <div className="mt-3 flex items-center justify-center rounded-lg bg-muted h-48">
          <div className="text-center">
            <MapPin className="h-8 w-8 text-muted-foreground mx-auto mb-1" />
            <p className="text-xs text-muted-foreground">Map view</p>
          </div>
        </div>
      </div>

      <div className="flex items-center justify-between rounded-lg border p-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-muted">
            <User className="h-5 w-5 text-muted-foreground" />
          </div>
          <div>
            <p className="text-sm font-medium">
              Reported by {alert.alert_type === "lost_found" ? "a neighbor" : alert.author.full_name}
            </p>
            <p className="text-xs text-muted-foreground">
              {formatRelativeDate(alert.created_at)}
            </p>
          </div>
        </div>
        <Button variant="outline" size="sm" onClick={handleConfirm}>
          <CheckCircle className="h-4 w-4 mr-1" />
          Confirm ({alert.confirmed_count})
        </Button>
      </div>

      {alert.status === "resolved" && (
        <Card className="border-success/50 bg-success/5">
          <CardContent className="p-4 flex items-start gap-3">
            <CheckCircle className="h-5 w-5 text-success mt-0.5" />
            <div>
              <p className="text-sm font-semibold text-success">Resolved</p>
              <p className="text-sm text-muted-foreground">This alert has been marked as resolved.</p>
            </div>
          </CardContent>
        </Card>
      )}

      {nearby.length > 0 && (
        <>
          <Separator />
          <div>
            <h2 className="font-semibold mb-3">Recent Alerts Nearby</h2>
            <div className="space-y-3">
              {nearby.map((a) => (
                <SafetyAlertCard key={a.id} alert={a} />
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
