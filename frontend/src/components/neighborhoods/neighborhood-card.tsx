"use client";

import Image from "next/image";
import Link from "next/link";
import { Users, MapPin, FileText } from "lucide-react";
import { cn, formatNumber } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardFooter } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import type { Neighborhood } from "@/types";

interface NeighborhoodCardProps {
  neighborhood: Neighborhood;
  isMember?: boolean;
  isPending?: boolean;
  onJoin?: (id: string) => void;
  onLeave?: (id: string) => void;
  className?: string;
}

export function NeighborhoodCard({
  neighborhood,
  isMember = false,
  isPending = false,
  onJoin,
  onLeave,
  className,
}: NeighborhoodCardProps) {
  return (
    <Card className={cn("overflow-hidden transition-all hover:shadow-md", className)}>
      <Link href={`/neighborhoods/${neighborhood.id}`} className="block">
        <div className="relative aspect-[3/1] bg-muted">
          {neighborhood.cover_image ? (
            <Image
              src={neighborhood.cover_image}
              alt={neighborhood.name}
              fill
              className="object-cover"
            />
          ) : (
            <div className="flex h-full items-center justify-center bg-gradient-to-br from-primary/20 to-primary/5">
              <Users className="h-10 w-10 text-primary/40" />
            </div>
          )}
          {neighborhood.is_verified && (
            <Badge variant="success" className="absolute left-2 top-2">
              Verified
            </Badge>
          )}
        </div>
        <CardContent className="p-4">
          <h3 className="font-semibold text-lg truncate">{neighborhood.name}</h3>
          <div className="mt-1 flex items-center gap-1 text-sm text-muted-foreground">
            <MapPin className="h-3.5 w-3.5 shrink-0" />
            <span className="truncate">
              {neighborhood.location.city}, {neighborhood.location.state}
            </span>
          </div>
          <p className="mt-2 text-sm text-muted-foreground line-clamp-2">
            {neighborhood.description}
          </p>
          <div className="mt-3 flex items-center gap-4 text-sm text-muted-foreground">
            <span className="flex items-center gap-1">
              <Users className="h-3.5 w-3.5" />
              {formatNumber(neighborhood.member_count)}
            </span>
            <span className="flex items-center gap-1">
              <FileText className="h-3.5 w-3.5" />
              {formatNumber(neighborhood.post_count)}
            </span>
          </div>
        </CardContent>
      </Link>
      <CardFooter className="p-4 pt-0">
        {isMember ? (
          <Button
            variant="outline"
            size="sm"
            className="w-full"
            onClick={(e) => {
              e.preventDefault();
              onLeave?.(neighborhood.id);
            }}
          >
            Leave
          </Button>
        ) : isPending ? (
          <Button variant="secondary" size="sm" className="w-full" disabled>
            Pending
          </Button>
        ) : (
          <Button
            variant="default"
            size="sm"
            className="w-full"
            onClick={(e) => {
              e.preventDefault();
              onJoin?.(neighborhood.id);
            }}
          >
            Join
          </Button>
        )}
      </CardFooter>
    </Card>
  );
}

export function NeighborhoodCardSkeleton() {
  return (
    <Card className="overflow-hidden">
      <Skeleton className="aspect-[3/1] rounded-none" />
      <CardContent className="p-4 space-y-3">
        <Skeleton className="h-5 w-3/4" />
        <Skeleton className="h-4 w-1/2" />
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-full" />
        <div className="flex gap-4">
          <Skeleton className="h-4 w-16" />
          <Skeleton className="h-4 w-16" />
        </div>
      </CardContent>
      <CardFooter className="p-4 pt-0">
        <Skeleton className="h-9 w-full" />
      </CardFooter>
    </Card>
  );
}
