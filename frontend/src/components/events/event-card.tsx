"use client";

import Image from "next/image";
import Link from "next/link";
import { Calendar, MapPin, Users, Clock } from "lucide-react";
import { cn, formatDate, formatNumber } from "@/lib/utils";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import type { LocalEvent } from "@/types";
import { EventType } from "@/types";

interface EventCardProps {
  event: LocalEvent;
  className?: string;
  variant?: "default" | "compact";
}

const eventTypeColors: Record<string, string> = {
  [EventType.COMMUNITY]: "bg-blue-500/10 text-blue-600 dark:text-blue-400",
  [EventType.SOCIAL]: "bg-purple-500/10 text-purple-600 dark:text-purple-400",
  [EventType.EDUCATIONAL]: "bg-green-500/10 text-green-600 dark:text-green-400",
  [EventType.SPORTS]: "bg-orange-500/10 text-orange-600 dark:text-orange-400",
  [EventType.FOOD]: "bg-red-500/10 text-red-600 dark:text-red-400",
  [EventType.CHARITY]: "bg-pink-500/10 text-pink-600 dark:text-pink-400",
  [EventType.OTHER]: "bg-gray-500/10 text-gray-600 dark:text-gray-400",
};

export function EventCard({ event, className, variant = "default" }: EventCardProps) {
  const startDate = new Date(event.start_date);
  const endDate = new Date(event.end_date);

  return (
    <Card className={cn("overflow-hidden transition-all hover:shadow-md", className)}>
      <Link href={`/events/${event.id}`}>
        <div className={cn("relative bg-muted", variant === "compact" ? "h-24" : "h-40")}>
          {event.cover_image ? (
            <Image src={event.cover_image} alt={event.title} fill className="object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center bg-gradient-to-br from-primary/20 to-primary/5">
              <Calendar className={cn("text-primary/30", variant === "compact" ? "h-8 w-8" : "h-12 w-12")} />
            </div>
          )}
          <div className="absolute left-2 top-2 flex flex-col items-center rounded-lg bg-background/90 px-2.5 py-1.5 text-center shadow">
            <span className="text-xs font-bold uppercase text-muted-foreground">
              {startDate.toLocaleDateString("en-US", { month: "short" })}
            </span>
            <span className="text-lg font-bold leading-tight">
              {startDate.getDate()}
            </span>
          </div>
        </div>
        <CardContent className={cn(variant === "compact" ? "p-3" : "p-4")}>
          <div className="flex items-center gap-2">
            <Badge
              variant="outline"
              className={cn("text-[10px] px-1.5 py-0", eventTypeColors[event.event_type])}
            >
              {event.event_type}
            </Badge>
          </div>
          <h3 className={cn("font-semibold line-clamp-1 mt-1", variant === "compact" ? "text-sm" : "text-base")}>
            {event.title}
          </h3>
          <div className="mt-2 space-y-1 text-xs text-muted-foreground">
            <p className="flex items-center gap-1">
              <Clock className="h-3 w-3 shrink-0" />
              {formatDate(event.start_date, "h:mm a")} - {formatDate(event.end_date, "h:mm a")}
            </p>
            <p className="flex items-center gap-1">
              <MapPin className="h-3 w-3 shrink-0" />
              <span className="truncate">{event.location.name || event.location.address}</span>
            </p>
            <p className="flex items-center gap-1">
              <Users className="h-3 w-3 shrink-0" />
              {formatNumber(event.attendee_count)} attending
            </p>
          </div>
        </CardContent>
      </Link>
    </Card>
  );
}

export function EventCardSkeleton({ variant = "default" }: { variant?: "default" | "compact" }) {
  return (
    <Card className="overflow-hidden">
      <Skeleton className={cn("rounded-none", variant === "compact" ? "h-24" : "h-40")} />
      <CardContent className={cn(variant === "compact" ? "p-3" : "p-4", "space-y-2")}>
        <Skeleton className="h-3 w-16" />
        <Skeleton className="h-5 w-3/4" />
        <Skeleton className="h-3 w-1/2" />
        <Skeleton className="h-3 w-2/3" />
      </CardContent>
    </Card>
  );
}
