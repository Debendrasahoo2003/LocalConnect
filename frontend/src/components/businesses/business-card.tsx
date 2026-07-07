"use client";

import Image from "next/image";
import Link from "next/link";
import { MapPin, Star, Clock, ShieldCheck } from "lucide-react";
import { cn, formatNumber } from "@/lib/utils";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import type { Business } from "@/types";

interface BusinessCardProps {
  business: Business;
  className?: string;
}

export function BusinessCard({ business, className }: BusinessCardProps) {
  return (
    <Card className={cn("overflow-hidden transition-all hover:shadow-md", className)}>
      <Link href={`/businesses/${business.id}`}>
        <div className="relative h-36 bg-muted">
          {business.images[0] ? (
            <Image
              src={business.images[0]}
              alt={business.name}
              fill
              className="object-cover"
            />
          ) : (
            <div className="flex h-full items-center justify-center bg-gradient-to-br from-primary/20 to-primary/5">
              <ShieldCheck className="h-10 w-10 text-primary/30" />
            </div>
          )}
          {business.is_verified && (
            <Badge variant="success" className="absolute left-2 top-2">
              Verified
            </Badge>
          )}
          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/60 to-transparent p-3">
            <div className="flex items-center gap-1 text-white">
              <Star className="h-3.5 w-3.5 fill-yellow-400 text-yellow-400" />
              <span className="text-sm font-medium">{business.rating.toFixed(1)}</span>
              <span className="text-xs text-white/70">({business.review_count})</span>
            </div>
          </div>
        </div>
        <CardContent className="p-3">
          <h3 className="font-semibold text-sm line-clamp-1">{business.name}</h3>
          <Badge variant="secondary" size="sm" className="mt-1">
            {business.category}
          </Badge>
          <div className="mt-2 flex items-center gap-1 text-xs text-muted-foreground">
            <MapPin className="h-3 w-3 shrink-0" />
            <span className="truncate">{business.address}</span>
          </div>
          <div className="mt-1 flex items-center gap-1 text-xs">
            <Clock className="h-3 w-3 shrink-0" />
            {business.is_open ? (
              <span className="text-success">Open now</span>
            ) : (
              <span className="text-muted-foreground">Closed</span>
            )}
          </div>
        </CardContent>
      </Link>
    </Card>
  );
}

export function BusinessCardSkeleton() {
  return (
    <Card className="overflow-hidden">
      <Skeleton className="h-36 rounded-none" />
      <CardContent className="p-3 space-y-2">
        <Skeleton className="h-4 w-3/4" />
        <Skeleton className="h-4 w-1/3" />
        <Skeleton className="h-3 w-full" />
        <Skeleton className="h-3 w-1/2" />
      </CardContent>
    </Card>
  );
}
