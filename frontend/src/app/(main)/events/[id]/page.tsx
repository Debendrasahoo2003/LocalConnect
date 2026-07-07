"use client";

import { useState } from "react";
import Image from "next/image";
import { useParams, useRouter } from "next/navigation";
import {
  Calendar,
  MapPin,
  Clock,
  Users,
  Share2,
  ChevronLeft,
  MessageCircle,
} from "lucide-react";
import { cn, formatDate, formatNumber } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { PageLoader } from "@/components/shared/loading-spinner";
import { ErrorState } from "@/components/shared/error-state";
import { EmptyState } from "@/components/shared/empty-state";
import { UserAvatar } from "@/components/shared/user-avatar";
import { EventCard } from "@/components/events/event-card";
import { useQuery } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import { useQueryClient } from "@tanstack/react-query";
import { getInitials } from "@/lib/utils";
import type { LocalEvent, Comment } from "@/types";

type RSVPStatus = "going" | "interested" | "not_going" | null;

export default function EventDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [rsvpStatus, setRsvpStatus] = useState<RSVPStatus>(null);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["event", id],
    queryFn: () => apiGet<{ event: LocalEvent }>(`/events/${id}`),
    enabled: !!id,
  });

  const { data: similarData } = useQuery({
    queryKey: ["events-similar", id],
    queryFn: () => apiGet<{ data: LocalEvent[] }>(`/events?category=${data?.event.event_type}&per_page=3`),
    enabled: !!data?.event.event_type,
  });

  const event = data?.event;
  const similar = similarData?.data ?? [];

  const handleRSVP = async (status: RSVPStatus) => {
    try {
      if (status === "going" || status === "interested") {
        await apiPost(`/events/${id}/attend`, { status });
      } else {
        await apiPost(`/events/${id}/unattend`);
      }
      setRsvpStatus(status);
      queryClient.invalidateQueries({ queryKey: ["event", id] });
    } catch {}
  };

  const handleShare = async () => {
    if (navigator.share) {
      try { await navigator.share({ title: event?.title, url: window.location.href }); } catch {}
    } else {
      await navigator.clipboard.writeText(window.location.href);
    }
  };

  const rsvpButtons: { status: RSVPStatus; label: string }[] = [
    { status: "going", label: "Going" },
    { status: "interested", label: "Interested" },
    { status: "not_going", label: "Not Going" },
  ];

  if (isLoading) return <PageLoader />;
  if (isError || !event) return <ErrorState onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <Button variant="ghost" size="sm" onClick={() => router.back()} className="gap-2">
        <ChevronLeft className="h-4 w-4" />
        Back
      </Button>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <div className="relative h-48 sm:h-64 overflow-hidden rounded-xl bg-muted">
            {event.cover_image ? (
              <Image src={event.cover_image} alt={event.title} fill className="object-cover" />
            ) : (
              <div className="flex h-full items-center justify-center bg-gradient-to-br from-primary/30 to-primary/5">
                <Calendar className="h-16 w-16 text-primary/30" />
              </div>
            )}
            <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
            <div className="absolute bottom-4 left-4">
              <h1 className="text-2xl font-bold text-white">{event.title}</h1>
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            {rsvpButtons.map(({ status, label }) => (
              <Button
                key={status}
                variant={rsvpStatus === status ? "default" : "outline"}
                size="sm"
                onClick={() => handleRSVP(rsvpStatus === status ? null : status)}
              >
                {label}
              </Button>
            ))}
            <div className="flex-1" />
            <Button variant="outline" size="icon" onClick={handleShare}>
              <Share2 className="h-4 w-4" />
            </Button>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <div className="flex items-start gap-3 rounded-lg border p-3">
              <Calendar className="h-5 w-5 text-muted-foreground mt-0.5" />
              <div>
                <p className="text-sm font-medium">{formatDate(event.start_date, "EEEE, MMMM d, yyyy")}</p>
                <p className="text-xs text-muted-foreground">
                  {formatDate(event.start_date, "h:mm a")} - {formatDate(event.end_date, "h:mm a")}
                </p>
              </div>
            </div>
            <div className="flex items-start gap-3 rounded-lg border p-3">
              <MapPin className="h-5 w-5 text-muted-foreground mt-0.5" />
              <div>
                <p className="text-sm font-medium">{event.location.name || "Location"}</p>
                <p className="text-xs text-muted-foreground">{event.location.address}</p>
              </div>
            </div>
          </div>

          <Separator />

          <div>
            <h2 className="font-semibold mb-2">About this event</h2>
            <p className="text-sm text-muted-foreground whitespace-pre-line">{event.description}</p>
          </div>

          {event.tags.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {event.tags.map((tag) => (
                <Badge key={tag} variant="secondary" size="sm">#{tag}</Badge>
              ))}
            </div>
          )}

          {similar.length > 0 && (
            <div>
              <h2 className="font-semibold mb-3">Similar Events</h2>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {similar.map((e) => (
                  <EventCard key={e.id} event={e} variant="compact" />
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="space-y-4">
          <Card>
            <CardContent className="p-4">
              <div className="flex items-center gap-3">
                <UserAvatar
                  userId={event.organizer.id}
                  avatarUrl={event.organizer.avatar_url}
                  fullName={event.organizer.full_name}
                  size="lg"
                />
                <div>
                  <p className="text-sm font-medium">Organized by</p>
                  <p className="text-sm text-muted-foreground">{event.organizer.full_name}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-4">
              <div className="flex items-center justify-between mb-3">
                <p className="text-sm font-medium">
                  {formatNumber(event.attendee_count)} attending
                </p>
                {event.max_attendees && (
                  <p className="text-xs text-muted-foreground">
                    {event.max_attendees - event.attendee_count} spots left
                  </p>
                )}
              </div>
              <div className="flex -space-x-2">
                {Array.from({ length: Math.min(event.attendee_count, 8) }).map((_, i) => (
                  <Avatar key={i} className="h-8 w-8 border-2 border-background">
                    <AvatarFallback className="text-xs">{getInitials(`User ${i}`)}</AvatarFallback>
                  </Avatar>
                ))}
              </div>
            </CardContent>
          </Card>

          {!event.is_free && event.ticket_price && (
            <Card>
              <CardContent className="p-4">
                <p className="text-sm font-medium">Ticket Price</p>
                <p className="text-lg font-bold">${event.ticket_price.toFixed(2)}</p>
              </CardContent>
            </Card>
          )}

          <div className="flex flex-col gap-2">
            <Button variant="outline" className="w-full gap-2">
              <Users className="h-4 w-4" />
              Invite Friends
            </Button>
            <Button variant="outline" className="w-full gap-2">
              <MessageCircle className="h-4 w-4" />
              Event Chat
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
