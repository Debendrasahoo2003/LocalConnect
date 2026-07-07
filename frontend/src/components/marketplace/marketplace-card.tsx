"use client";

import Image from "next/image";
import Link from "next/link";
import { MapPin, Clock, Heart, ShieldCheck } from "lucide-react";
import { cn, formatNumber, formatRelativeDate } from "@/lib/utils";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import type { MarketplaceListing } from "@/types";

interface MarketplaceCardProps {
  listing: MarketplaceListing;
  isWishlisted?: boolean;
  onWishlistToggle?: (id: string) => void;
  className?: string;
  variant?: "grid" | "list";
}

export function MarketplaceCard({
  listing,
  isWishlisted = false,
  onWishlistToggle,
  className,
  variant = "grid",
}: MarketplaceCardProps) {
  if (variant === "list") {
    return (
      <Card className={cn("overflow-hidden transition-all hover:shadow-md", className)}>
        <Link href={`/marketplace/${listing.id}`} className="flex">
          <div className="relative h-32 w-32 shrink-0 bg-muted sm:h-40 sm:w-40">
            {listing.images[0] ? (
              <Image
                src={listing.images[0]}
                alt={listing.title}
                fill
                className="object-cover"
              />
            ) : (
              <div className="flex h-full items-center justify-center bg-muted">
                <ShieldCheck className="h-8 w-8 text-muted-foreground/40" />
              </div>
            )}
            {listing.is_sold && (
              <div className="absolute inset-0 flex items-center justify-center bg-black/50">
                <Badge variant="destructive" size="lg">Sold</Badge>
              </div>
            )}
          </div>
          <CardContent className="flex flex-1 flex-col justify-between p-4">
            <div>
              <div className="flex items-start justify-between gap-2">
                <h3 className="font-semibold line-clamp-1">{listing.title}</h3>
                {onWishlistToggle && (
                  <Button
                    variant="ghost"
                    size="icon-sm"
                    onClick={(e) => {
                      e.preventDefault();
                      onWishlistToggle(listing.id);
                    }}
                    className="shrink-0"
                  >
                    <Heart
                      className={cn(
                        "h-4 w-4",
                        isWishlisted && "fill-red-500 text-red-500"
                      )}
                    />
                  </Button>
                )}
              </div>
              <p className="mt-1 text-lg font-bold">
                {listing.currency === "USD" ? "$" : listing.currency}{listing.price.toFixed(2)}
                {listing.is_free && <Badge variant="success" size="sm" className="ml-2">Free</Badge>}
              </p>
              <div className="mt-1 flex items-center gap-3 text-xs text-muted-foreground">
                <Badge variant="secondary" size="sm">{listing.condition.replace("_", " ")}</Badge>
                <span className="flex items-center gap-1">
                  <MapPin className="h-3 w-3" />
                  Nearby
                </span>
                <span className="flex items-center gap-1">
                  <Clock className="h-3 w-3" />
                  {formatRelativeDate(listing.created_at)}
                </span>
              </div>
            </div>
          </CardContent>
        </Link>
      </Card>
    );
  }

  return (
    <Card className={cn("overflow-hidden transition-all hover:shadow-md", className)}>
      <Link href={`/marketplace/${listing.id}`}>
        <div className="relative aspect-square bg-muted">
          {listing.images[0] ? (
            <Image
              src={listing.images[0]}
              alt={listing.title}
              fill
              className="object-cover"
            />
          ) : (
            <div className="flex h-full items-center justify-center bg-muted">
              <ShieldCheck className="h-12 w-12 text-muted-foreground/30" />
            </div>
          )}
          {listing.is_sold && (
            <div className="absolute inset-0 flex items-center justify-center bg-black/50">
              <Badge variant="destructive" size="lg">Sold</Badge>
            </div>
          )}
          {listing.is_free && (
            <Badge variant="success" className="absolute left-2 top-2">Free</Badge>
          )}
          {onWishlistToggle && (
            <Button
              variant="ghost"
              size="icon"
              className="absolute right-2 top-2 bg-background/80 hover:bg-background"
              onClick={(e) => {
                e.preventDefault();
                onWishlistToggle(listing.id);
              }}
            >
              <Heart
                className={cn(
                  "h-4 w-4",
                  isWishlisted && "fill-red-500 text-red-500"
                )}
              />
            </Button>
          )}
        </div>
        <CardContent className="p-3">
          <h3 className="text-sm font-semibold line-clamp-1">{listing.title}</h3>
          <p className="mt-1 text-base font-bold">
            {listing.currency === "USD" ? "$" : listing.currency}{listing.price.toFixed(2)}
          </p>
          <div className="mt-1 flex items-center gap-2 text-xs text-muted-foreground">
            <Badge variant="secondary" size="sm">{listing.condition.replace("_", " ")}</Badge>
            <span className="flex items-center gap-1">
              <Clock className="h-3 w-3" />
              {formatRelativeDate(listing.created_at)}
            </span>
          </div>
        </CardContent>
      </Link>
    </Card>
  );
}

export function MarketplaceCardSkeleton({ variant = "grid" }: { variant?: "grid" | "list" }) {
  if (variant === "list") {
    return (
      <Card className="overflow-hidden">
        <div className="flex">
          <Skeleton className="h-32 w-32 shrink-0 sm:h-40 sm:w-40 rounded-none" />
          <CardContent className="flex-1 p-4 space-y-2">
            <Skeleton className="h-5 w-3/4" />
            <Skeleton className="h-6 w-1/3" />
            <div className="flex gap-2">
              <Skeleton className="h-4 w-16" />
              <Skeleton className="h-4 w-16" />
              <Skeleton className="h-4 w-20" />
            </div>
          </CardContent>
        </div>
      </Card>
    );
  }

  return (
    <Card className="overflow-hidden">
      <Skeleton className="aspect-square rounded-none" />
      <CardContent className="p-3 space-y-2">
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-5 w-1/2" />
        <div className="flex gap-2">
          <Skeleton className="h-3 w-14" />
          <Skeleton className="h-3 w-20" />
        </div>
      </CardContent>
    </Card>
  );
}
