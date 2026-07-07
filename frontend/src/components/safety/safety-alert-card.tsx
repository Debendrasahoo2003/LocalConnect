"use client";

import Image from "next/image";
import Link from "next/link";
import {
  AlertTriangle,
  Flame,
  Zap,
  CloudRain,
  PawPrint,
  MapPin,
  Clock,
  Shield,
  CheckCircle,
  Search,
} from "lucide-react";
import { cn, formatRelativeDate } from "@/lib/utils";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import type { SafetyAlert } from "@/types";

const severityConfig = {
  low: { color: "bg-green-500", label: "Low", icon: Shield },
  medium: { color: "bg-yellow-500", label: "Medium", icon: AlertTriangle },
  high: { color: "bg-orange-500", label: "High", icon: Flame },
  critical: { color: "bg-red-500", label: "Critical", icon: Zap },
} as const;

const alertTypeIcons: Record<string, React.ReactNode> = {
  crime: <Shield className="h-4 w-4" />,
  road: <AlertTriangle className="h-4 w-4" />,
  power: <Zap className="h-4 w-4" />,
  weather: <CloudRain className="h-4 w-4" />,
  lost_found: <Search className="h-4 w-4" />,
  other: <AlertTriangle className="h-4 w-4" />,
};

const statusConfig = {
  reported: { variant: "warning" as const, label: "Reported" },
  verified: { variant: "info" as const, label: "Verified" },
  resolved: { variant: "success" as const, label: "Resolved" },
} as const;

interface SafetyAlertCardProps {
  alert: SafetyAlert;
  className?: string;
}

export function SafetyAlertCard({ alert, className }: SafetyAlertCardProps) {
  const severity = severityConfig[alert.severity as keyof typeof severityConfig] || severityConfig.medium;
  const SeverityIcon = severity.icon;
  const status = statusConfig[alert.status as keyof typeof statusConfig] || statusConfig.reported;

  return (
    <Link href={`/safety/${alert.id}`}>
      <Card
        className={cn(
          "overflow-hidden transition-all hover:shadow-md border-l-4",
          alert.severity === "critical" && "border-l-red-500",
          alert.severity === "high" && "border-l-orange-500",
          alert.severity === "medium" && "border-l-yellow-500",
          alert.severity === "low" && "border-l-green-500",
          className
        )}
      >
        <CardContent className="p-4">
          <div className="flex items-start gap-3">
            <div
              className={cn(
                "flex h-10 w-10 shrink-0 items-center justify-center rounded-full",
                severity.color + "/15"
              )}
            >
              <SeverityIcon className={cn("h-5 w-5", severity.color.replace("bg-", "text-"))} />
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2 min-w-0">
                  <h3 className="font-semibold text-sm truncate">{alert.title}</h3>
                  <Badge variant={status.variant} size="sm" className="shrink-0">
                    {status.label}
                  </Badge>
                </div>
                <Badge
                  variant="outline"
                  size="sm"
                  className={cn(
                    "shrink-0",
                    severity.color.replace("bg-", "text-") + " border-" + severity.color.replace("bg-", "")
                  )}
                >
                  <SeverityIcon className="h-3 w-3 mr-1" />
                  {severity.label}
                </Badge>
              </div>
              <p className="mt-1 text-sm text-muted-foreground line-clamp-2">{alert.description}</p>
              <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
                <span className="flex items-center gap-1">
                  <MapPin className="h-3 w-3" />
                  {alert.location.address}
                </span>
                <span className="flex items-center gap-1">
                  <Clock className="h-3 w-3" />
                  {formatRelativeDate(alert.created_at)}
                </span>
                {alert.confirmed_count > 0 && (
                  <span className="flex items-center gap-1">
                    <CheckCircle className="h-3 w-3" />
                    {alert.confirmed_count} confirmed
                  </span>
                )}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}

export function SafetyAlertCardSkeleton() {
  return (
    <Card className="overflow-hidden border-l-4 border-l-muted">
      <CardContent className="p-4">
        <div className="flex items-start gap-3">
          <Skeleton className="h-10 w-10 rounded-full shrink-0" />
          <div className="flex-1 space-y-2">
            <div className="flex gap-2">
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-4 w-16 shrink-0" />
            </div>
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-3/4" />
            <div className="flex gap-3">
              <Skeleton className="h-3 w-24" />
              <Skeleton className="h-3 w-20" />
              <Skeleton className="h-3 w-16" />
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
