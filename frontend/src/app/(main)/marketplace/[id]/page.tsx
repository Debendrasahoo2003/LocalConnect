"use client";

import { useState } from "react";
import Image from "next/image";
import { useParams, useRouter } from "next/navigation";
import {
  Heart,
  Share2,
  Flag,
  MapPin,
  Clock,
  ChevronLeft,
  ChevronRight,
  MessageCircle,
  ShieldCheck,
  User,
} from "lucide-react";
import { cn, formatDate, formatRelativeDate, formatNumber } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { PageLoader } from "@/components/shared/loading-spinner";
import { ErrorState } from "@/components/shared/error-state";
import { EmptyState } from "@/components/shared/empty-state";
import { UserAvatar } from "@/components/shared/user-avatar";
import { MarketplaceCard } from "@/components/marketplace/marketplace-card";
import { useQuery } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import { useQueryClient } from "@tanstack/react-query";
import { routes } from "@/config";
import type { MarketplaceListing } from "@/types";

export default function MarketplaceDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  const [isWishlisted, setIsWishlisted] = useState(false);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["marketplace-listing", id],
    queryFn: () => apiGet<{ listing: MarketplaceListing }>(`/marketplace/${id}`),
    enabled: !!id,
  });

  const { data: similarData } = useQuery({
    queryKey: ["marketplace-similar", id],
    queryFn: () => apiGet<{ data: MarketplaceListing[] }>(`/marketplace?category=${data?.listing.category}&per_page=4`),
    enabled: !!data?.listing.category,
  });

  const listing = data?.listing;
  const similar = similarData?.data ?? [];
  const images = listing?.images ?? [];
  const isOwner = user?.id === listing?.seller.id;

  const toggleWishlist = async () => {
    if (!listing) return;
    try {
      await apiPost(`/marketplace/${listing.id}/bookmark`);
      setIsWishlisted(!isWishlisted);
    } catch {}
  };

  const handleShare = async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: listing?.title,
          url: window.location.href,
        });
      } catch {}
    } else {
      await navigator.clipboard.writeText(window.location.href);
    }
  };

  if (isLoading) return <PageLoader />;
  if (isError || !listing) return <ErrorState onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <Button variant="ghost" size="sm" onClick={() => router.back()} className="gap-2">
        <ChevronLeft className="h-4 w-4" />
        Back
      </Button>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <div className="relative aspect-square overflow-hidden rounded-xl bg-muted">
            {images.length > 0 ? (
              <>
                <Image
                  src={images[currentImageIndex] || "/placeholder.svg"}
                  alt={listing.title}
                  fill
                  className="object-cover"
                />
                {images.length > 1 && (
                  <>
                    <button
                      className="absolute left-2 top-1/2 -translate-y-1/2 flex h-8 w-8 items-center justify-center rounded-full bg-background/80 shadow"
                      onClick={() => setCurrentImageIndex((i) => (i === 0 ? images.length - 1 : i - 1))}
                    >
                      <ChevronLeft className="h-4 w-4" />
                    </button>
                    <button
                      className="absolute right-2 top-1/2 -translate-y-1/2 flex h-8 w-8 items-center justify-center rounded-full bg-background/80 shadow"
                      onClick={() => setCurrentImageIndex((i) => (i === images.length - 1 ? 0 : i + 1))}
                    >
                      <ChevronRight className="h-4 w-4" />
                    </button>
                    <div className="absolute bottom-3 left-1/2 -translate-x-1/2 flex gap-1.5">
                      {images.map((_, i) => (
                        <button
                          key={i}
                          className={cn(
                            "h-2 w-2 rounded-full transition-colors",
                            i === currentImageIndex ? "bg-white" : "bg-white/50"
                          )}
                          onClick={() => setCurrentImageIndex(i)}
                        />
                      ))}
                    </div>
                  </>
                )}
              </>
            ) : (
              <div className="flex h-full items-center justify-center bg-muted">
                <ShieldCheck className="h-16 w-16 text-muted-foreground/30" />
              </div>
            )}
          </div>

          {images.length > 1 && (
            <div className="flex gap-2 overflow-x-auto">
              {images.map((img, i) => (
                <button
                  key={i}
                  className={cn(
                    "relative h-16 w-16 shrink-0 overflow-hidden rounded-lg border-2 transition-colors",
                    i === currentImageIndex ? "border-primary" : "border-transparent"
                  )}
                  onClick={() => setCurrentImageIndex(i)}
                >
                  <Image src={img} alt="" fill className="object-cover" />
                </button>
              ))}
            </div>
          )}

          <div>
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <h1 className="text-2xl font-bold">{listing.title}</h1>
                  {listing.is_sold && <Badge variant="destructive">Sold</Badge>}
                </div>
                <p className="mt-1 text-3xl font-bold">
                  {listing.currency === "USD" ? "$" : listing.currency}{listing.price.toFixed(2)}
                  {listing.is_free && <Badge variant="success" className="ml-2">Free</Badge>}
                  {listing.is_negotiable && <Badge variant="warning" className="ml-2">Negotiable</Badge>}
                </p>
              </div>
              <div className="flex gap-1">
                <Button variant="outline" size="icon" onClick={toggleWishlist}>
                  <Heart className={cn("h-4 w-4", isWishlisted && "fill-red-500 text-red-500")} />
                </Button>
                <Button variant="outline" size="icon" onClick={handleShare}>
                  <Share2 className="h-4 w-4" />
                </Button>
              </div>
            </div>

            <div className="mt-3 flex flex-wrap gap-2">
              <Badge variant="secondary">{listing.category}</Badge>
              <Badge variant="outline">{listing.condition.replace("_", " ")}</Badge>
              <span className="flex items-center gap-1 text-sm text-muted-foreground">
                <Clock className="h-3.5 w-3.5" />
                {formatRelativeDate(listing.created_at)}
              </span>
              <span className="text-sm text-muted-foreground">
                {listing.view_count} views
              </span>
            </div>
          </div>

          <Separator />

          <div>
            <h2 className="font-semibold mb-2">Description</h2>
            <p className="text-sm text-muted-foreground whitespace-pre-line">{listing.description}</p>
          </div>

          {listing.tags.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {listing.tags.map((tag) => (
                <Badge key={tag} variant="secondary" size="sm">#{tag}</Badge>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-4">
          <Card>
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <UserAvatar
                  userId={listing.seller.id}
                  avatarUrl={listing.seller.avatar_url}
                  fullName={listing.seller.full_name}
                  size="lg"
                />
                <div className="flex-1">
                  <p className="font-semibold">{listing.seller.full_name}</p>
                  <p className="text-xs text-muted-foreground">
                    Member since {formatDate(listing.seller.created_at, "MMM yyyy")}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          <div className="flex flex-col gap-2">
            {!isOwner && !listing.is_sold && (
              <>
                <Button className="w-full gap-2">
                  <MessageCircle className="h-4 w-4" />
                  Message Seller
                </Button>
                <Button variant="outline" className="w-full">
                  Make Offer
                </Button>
              </>
            )}
            <Button variant="ghost" size="sm" className="w-full gap-2 text-destructive">
              <Flag className="h-4 w-4" />
              Report Listing
            </Button>
          </div>

          <div className="rounded-lg border p-3">
            <div className="flex items-start gap-2">
              <MapPin className="h-4 w-4 mt-0.5 text-muted-foreground" />
              <div>
                <p className="text-sm font-medium">Location</p>
                <p className="text-xs text-muted-foreground">Nearby neighborhood</p>
              </div>
            </div>
          </div>

          {similar.length > 0 && (
            <div className="space-y-3">
              <h3 className="font-semibold">Similar Listings</h3>
              <div className="grid grid-cols-2 gap-3">
                {similar.slice(0, 2).map((s) => (
                  <MarketplaceCard key={s.id} listing={s} variant="grid" />
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
