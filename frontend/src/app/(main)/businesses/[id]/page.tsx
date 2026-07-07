"use client";

import { useState } from "react";
import Image from "next/image";
import { useParams, useRouter } from "next/navigation";
import {
  Star,
  MapPin,
  Phone,
  Globe,
  Mail,
  Clock,
  Share2,
  Heart,
  Flag,
  ChevronLeft,
  ShieldCheck,
  MessageCircle,
  ThumbsUp,
} from "lucide-react";
import { cn, formatDate, formatNumber } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { PageLoader } from "@/components/shared/loading-spinner";
import { ErrorState } from "@/components/shared/error-state";
import { EmptyState } from "@/components/shared/empty-state";
import { BusinessCard } from "@/components/businesses/business-card";
import { UserAvatar } from "@/components/shared/user-avatar";
import { useQuery } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import type { Business, Review } from "@/types";

export default function BusinessDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;
  const { user } = useAuth();
  const [isFollowing, setIsFollowing] = useState(false);
  const [selectedImage, setSelectedImage] = useState<number | null>(null);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["business", id],
    queryFn: () => apiGet<{ business: Business }>(`/businesses/${id}`),
    enabled: !!id,
  });

  const { data: reviewsData } = useQuery({
    queryKey: ["business-reviews", id],
    queryFn: () => apiGet<{ data: Review[] }>(`/businesses/${id}/reviews`),
    enabled: !!id,
  });

  const { data: similarData } = useQuery({
    queryKey: ["businesses-similar", id],
    queryFn: () => apiGet<{ data: Business[] }>(`/businesses?category=${data?.business.category}&per_page=3`),
    enabled: !!data?.business.category,
  });

  const business = data?.business;
  const reviews = reviewsData?.data ?? [];
  const similar = similarData?.data ?? [];
  const images = business?.images ?? [];

  const handleShare = async () => {
    if (navigator.share) {
      try { await navigator.share({ title: business?.name, url: window.location.href }); } catch {}
    } else {
      await navigator.clipboard.writeText(window.location.href);
    }
  };

  const ratingBreakdown = [5, 4, 3, 2, 1].map((star) => {
    const count = reviews.filter((r) => Math.round(r.rating) === star).length;
    return { star, count, percentage: reviews.length ? (count / reviews.length) * 100 : 0 };
  });

  if (isLoading) return <PageLoader />;
  if (isError || !business) return <ErrorState onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <Button variant="ghost" size="sm" onClick={() => router.back()} className="gap-2">
        <ChevronLeft className="h-4 w-4" />
        Back
      </Button>

      <div className="relative h-48 sm:h-64 overflow-hidden rounded-xl bg-muted">
        {images[0] ? (
          <Image src={images[0]} alt={business.name} fill className="object-cover" />
        ) : (
          <div className="flex h-full items-center justify-center bg-gradient-to-br from-primary/30 to-primary/5">
            <ShieldCheck className="h-16 w-16 text-primary/30" />
          </div>
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
      </div>

      <div className="flex items-start justify-between gap-4 -mt-12 relative z-10">
        <div className="flex items-end gap-4">
          <div className="relative h-20 w-20 overflow-hidden rounded-xl border-4 border-background bg-background shadow">
            {images[0] ? (
              <Image src={images[0]} alt={business.name} fill className="object-cover" />
            ) : (
              <div className="flex h-full items-center justify-center bg-muted">
                <ShieldCheck className="h-8 w-8 text-muted-foreground/40" />
              </div>
            )}
          </div>
          <div className="pb-1">
            <div className="flex items-center gap-2">
              <h1 className="text-xl sm:text-2xl font-bold">{business.name}</h1>
              {business.is_verified && (
                <Badge variant="success">
                  <ShieldCheck className="h-3 w-3 mr-1" />
                  Verified
                </Badge>
              )}
            </div>
            <div className="flex items-center gap-2 mt-1">
              <div className="flex items-center gap-1">
                <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                <span className="font-semibold">{business.rating.toFixed(1)}</span>
              </div>
              <span className="text-sm text-muted-foreground">({business.review_count} reviews)</span>
              <Badge variant="secondary" size="sm">{business.category}</Badge>
            </div>
          </div>
        </div>
        <div className="flex gap-1 shrink-0 mt-14">
          {!user?.id && (
            <Button variant={isFollowing ? "secondary" : "default"} size="sm" onClick={() => setIsFollowing(!isFollowing)}>
              <Heart className={cn("h-4 w-4 mr-1", isFollowing && "fill-current")} />
              {isFollowing ? "Following" : "Follow"}
            </Button>
          )}
          <Button variant="outline" size="icon" onClick={handleShare}>
            <Share2 className="h-4 w-4" />
          </Button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <div>
            <h2 className="font-semibold mb-2">About</h2>
            <p className="text-sm text-muted-foreground whitespace-pre-line">{business.description}</p>
          </div>

          {images.length > 1 && (
            <div>
              <h2 className="font-semibold mb-3">Photos</h2>
              <div className="grid grid-cols-3 gap-2">
                {images.slice(0, 6).map((img, i) => (
                  <button
                    key={i}
                    className="relative aspect-square overflow-hidden rounded-lg"
                    onClick={() => setSelectedImage(i)}
                  >
                    <Image src={img} alt="" fill className="object-cover hover:scale-105 transition-transform" />
                  </button>
                ))}
              </div>
            </div>
          )}

          <Separator />

          <div>
            <h2 className="font-semibold mb-3">Reviews & Ratings</h2>
            <div className="flex gap-6">
              <div className="text-center">
                <p className="text-4xl font-bold">{business.rating.toFixed(1)}</p>
                <div className="flex items-center justify-center gap-0.5 mt-1">
                  {Array.from({ length: 5 }).map((_, i) => (
                    <Star
                      key={i}
                      className={cn(
                        "h-4 w-4",
                        i < Math.round(business.rating) ? "fill-yellow-400 text-yellow-400" : "text-muted-foreground"
                      )}
                    />
                  ))}
                </div>
                <p className="text-xs text-muted-foreground mt-1">{business.review_count} reviews</p>
              </div>
              <div className="flex-1 space-y-1.5">
                {ratingBreakdown.map((r) => (
                  <div key={r.star} className="flex items-center gap-2 text-sm">
                    <span className="w-8 text-right text-muted-foreground">{r.star}</span>
                    <div className="flex-1 h-2 rounded-full bg-muted overflow-hidden">
                      <div className="h-full rounded-full bg-yellow-400" style={{ width: `${r.percentage}%` }} />
                    </div>
                    <span className="w-8 text-xs text-muted-foreground">{r.count}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {reviews.length > 0 && (
            <div className="space-y-4">
              {reviews.map((review) => (
                <Card key={review.id}>
                  <CardContent className="p-4">
                    <div className="flex items-start justify-between">
                      <div className="flex items-center gap-3">
                        <UserAvatar
                          userId={review.author.id}
                          avatarUrl={review.author.avatar_url}
                          fullName={review.author.full_name}
                          size="sm"
                        />
                        <div>
                          <p className="text-sm font-medium">{review.author.full_name}</p>
                          <div className="flex items-center gap-1">
                            {Array.from({ length: 5 }).map((_, i) => (
                              <Star
                                key={i}
                                className={cn("h-3 w-3", i < review.rating ? "fill-yellow-400 text-yellow-400" : "text-muted-foreground")}
                              />
                            ))}
                            <span className="text-xs text-muted-foreground ml-1">{formatDate(review.created_at)}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                    {review.title && <p className="mt-2 text-sm font-medium">{review.title}</p>}
                    <p className="mt-1 text-sm text-muted-foreground">{review.content}</p>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}

          {similar.length > 0 && (
            <div>
              <h2 className="font-semibold mb-3">Related Businesses</h2>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {similar.map((b) => (
                  <BusinessCard key={b.id} business={b} />
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="space-y-4">
          <Card>
            <CardContent className="p-4 space-y-4">
              <div className="flex items-start gap-2">
                <MapPin className="h-4 w-4 mt-0.5 text-muted-foreground shrink-0" />
                <div className="text-sm">
                  <p>{business.address}</p>
                </div>
              </div>
              {business.phone && (
                <a href={`tel:${business.phone}`} className="flex items-center gap-2 text-sm hover:text-primary">
                  <Phone className="h-4 w-4 text-muted-foreground" />
                  {business.phone}
                </a>
              )}
              {business.website && (
                <a
                  href={business.website}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-sm hover:text-primary"
                >
                  <Globe className="h-4 w-4 text-muted-foreground" />
                  {new URL(business.website).hostname}
                </a>
              )}
              {business.email && (
                <a href={`mailto:${business.email}`} className="flex items-center gap-2 text-sm hover:text-primary">
                  <Mail className="h-4 w-4 text-muted-foreground" />
                  {business.email}
                </a>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Business Hours</CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              {business.hours_of_operation ? (
                <div className="space-y-1.5">
                  {Object.entries(business.hours_of_operation).map(([day, hours]) => (
                    <div key={day} className="flex justify-between text-sm">
                      <span className="capitalize text-muted-foreground">{day}</span>
                      <span>{hours}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">Hours not specified</p>
              )}
            </CardContent>
          </Card>

          <div className="flex flex-col gap-2">
            <Button className="w-full gap-2">
              <MessageCircle className="h-4 w-4" />
              Message Business
            </Button>
            <Button variant="outline" size="sm" className="w-full gap-2 text-destructive">
              <Flag className="h-4 w-4" />
              Report
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
