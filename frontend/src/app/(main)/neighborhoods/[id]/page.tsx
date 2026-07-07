"use client";

import { useState } from "react";
import Image from "next/image";
import { useParams } from "next/navigation";
import {
  Users,
  MapPin,
  FileText,
  Calendar,
  Shield,
  Globe,
  ChevronLeft,
  ExternalLink,
} from "lucide-react";
import { cn, formatNumber, formatDate } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Skeleton } from "@/components/ui/skeleton";
import { PageLoader } from "@/components/shared/loading-spinner";
import { ErrorState } from "@/components/shared/error-state";
import { EmptyState } from "@/components/shared/empty-state";
import { UserAvatar } from "@/components/shared/user-avatar";
import { useQuery } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api-client";
import { useAuth } from "@/providers/auth-provider";
import { useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import type { Neighborhood, Post, UserPublic } from "@/types";
import { getInitials } from "@/lib/utils";

const TABS = ["Feed", "Members", "About", "Events", "Announcements", "Polls"] as const;

export default function NeighborhoodDetailPage() {
  const params = useParams();
  const id = params.id as string;
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState("Feed");

  const { data: neighborhoodData, isLoading, isError, refetch } = useQuery({
    queryKey: ["neighborhood", id],
    queryFn: () => apiGet<{ neighborhood: Neighborhood; is_member: boolean; member_count: number }>(`/neighborhoods/${id}`),
    enabled: !!id,
  });

  const { data: membersData } = useQuery({
    queryKey: ["neighborhood-members", id],
    queryFn: () => apiGet<{ data: (UserPublic & { role: string })[] }>(`/neighborhoods/${id}/members`),
    enabled: !!id,
  });

  const { data: postsData } = useQuery({
    queryKey: ["neighborhood-posts", id],
    queryFn: () => apiGet<{ data: Post[] }>(`/neighborhoods/${id}/posts`),
    enabled: !!id,
  });

  const neighborhood = neighborhoodData?.neighborhood;
  const isMember = neighborhoodData?.is_member ?? false;
  const members = membersData?.data ?? [];
  const posts = postsData?.data ?? [];

  const handleJoin = async () => {
    try {
      await apiPost(`/neighborhoods/${id}/join`);
      queryClient.invalidateQueries({ queryKey: ["neighborhood", id] });
    } catch {}
  };

  const handleLeave = async () => {
    try {
      await apiPost(`/neighborhoods/${id}/leave`);
      queryClient.invalidateQueries({ queryKey: ["neighborhood", id] });
    } catch {}
  };

  if (isLoading) return <PageLoader />;
  if (isError || !neighborhood) return <ErrorState onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <div className="relative h-48 sm:h-64 overflow-hidden rounded-xl bg-muted">
        {neighborhood.cover_image ? (
          <Image
            src={neighborhood.cover_image}
            alt={neighborhood.name}
            fill
            className="object-cover"
          />
        ) : (
          <div className="flex h-full items-center justify-center bg-gradient-to-br from-primary/30 to-primary/5">
            <Users className="h-16 w-16 text-primary/30" />
          </div>
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
        <div className="absolute bottom-4 left-4 right-4">
          <div className="flex items-start justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-2xl font-bold text-white">{neighborhood.name}</h1>
                {neighborhood.is_verified && (
                  <Badge variant="success">Verified</Badge>
                )}
              </div>
              <div className="mt-1 flex items-center gap-2 text-sm text-white/80">
                <MapPin className="h-3.5 w-3.5" />
                <span>
                  {neighborhood.location.city}, {neighborhood.location.state} {neighborhood.location.zip_code}
                </span>
              </div>
            </div>
            <div className="flex gap-2 shrink-0">
              {isMember ? (
                <Button variant="secondary" size="sm" onClick={handleLeave}>
                  Leave
                </Button>
              ) : (
                <Button variant="secondary" size="sm" onClick={handleJoin}>
                  Join
                </Button>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-6 text-sm">
        <div className="flex items-center gap-2">
          <Users className="h-4 w-4 text-muted-foreground" />
          <span className="font-medium">{formatNumber(neighborhood.member_count)}</span>
          <span className="text-muted-foreground">members</span>
        </div>
        <div className="flex items-center gap-2">
          <FileText className="h-4 w-4 text-muted-foreground" />
          <span className="font-medium">{formatNumber(neighborhood.post_count)}</span>
          <span className="text-muted-foreground">posts</span>
        </div>
      </div>

      {members.length > 0 && (
        <div className="flex items-center gap-1">
          <div className="flex -space-x-2">
            {members.slice(0, 5).map((m) => (
              <Avatar key={m.id} className="h-8 w-8 border-2 border-background">
                <AvatarImage src={m.avatar_url || undefined} />
                <AvatarFallback className="text-xs">{getInitials(m.full_name)}</AvatarFallback>
              </Avatar>
            ))}
          </div>
          <span className="ml-2 text-sm text-muted-foreground">
            {neighborhood.member_count} members
          </span>
        </div>
      )}

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <div className="overflow-x-auto -mx-4 px-4">
          <TabsList className="w-full sm:w-auto">
            {TABS.map((tab) => (
              <TabsTrigger key={tab} value={tab} className="text-xs sm:text-sm">
                {tab}
              </TabsTrigger>
            ))}
          </TabsList>
        </div>

        <TabsContent value="Feed" className="mt-6 space-y-4">
          {posts.length === 0 ? (
            <EmptyState icon={FileText} title="No posts yet" description="Be the first to post in this neighborhood" />
          ) : (
            posts.map((post) => (
              <div key={post.id} className="rounded-lg border p-4">
                <div className="flex items-center gap-3 mb-3">
                  <UserAvatar userId={post.author.id} avatarUrl={post.author.avatar_url} fullName={post.author.full_name} size="sm" />
                  <div>
                    <p className="text-sm font-medium">{post.author.full_name}</p>
                    <p className="text-xs text-muted-foreground">{formatDate(post.created_at)}</p>
                  </div>
                </div>
                <p className="text-sm">{post.content}</p>
              </div>
            ))
          )}
        </TabsContent>

        <TabsContent value="Members" className="mt-6 space-y-3">
          {members.map((m) => (
            <div key={m.id} className="flex items-center justify-between rounded-lg border p-3">
              <div className="flex items-center gap-3">
                <UserAvatar userId={m.id} avatarUrl={m.avatar_url} fullName={m.full_name} size="md" />
                <div>
                  <p className="text-sm font-medium">{m.full_name}</p>
                  <p className="text-xs text-muted-foreground capitalize">{(m as unknown as { role: string }).role}</p>
                </div>
              </div>
            </div>
          ))}
        </TabsContent>

        <TabsContent value="About" className="mt-6 space-y-6">
          <div>
            <h3 className="font-semibold mb-2">Description</h3>
            <p className="text-sm text-muted-foreground">{neighborhood.description}</p>
          </div>
          {neighborhood.rules.length > 0 && (
            <div>
              <h3 className="font-semibold mb-2">Rules</h3>
              <ul className="space-y-2">
                {neighborhood.rules.map((rule, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-muted-foreground">
                    <Shield className="h-4 w-4 mt-0.5 shrink-0" />
                    {rule}
                  </li>
                ))}
              </ul>
            </div>
          )}
          <div>
            <h3 className="font-semibold mb-2">Stats</h3>
            <div className="grid grid-cols-3 gap-4">
              <div className="rounded-lg border p-3 text-center">
                <p className="text-2xl font-bold">{formatNumber(neighborhood.member_count)}</p>
                <p className="text-xs text-muted-foreground">Members</p>
              </div>
              <div className="rounded-lg border p-3 text-center">
                <p className="text-2xl font-bold">{formatNumber(neighborhood.post_count)}</p>
                <p className="text-xs text-muted-foreground">Posts</p>
              </div>
              <div className="rounded-lg border p-3 text-center">
                <p className="text-2xl font-bold">{neighborhood.categories.length}</p>
                <p className="text-xs text-muted-foreground">Categories</p>
              </div>
            </div>
          </div>
          <div>
            <h3 className="font-semibold mb-2">Location</h3>
            <div className="rounded-lg border p-3">
              <div className="flex items-start gap-2">
                <MapPin className="h-4 w-4 mt-0.5 text-muted-foreground" />
                <div className="text-sm">
                  <p>{neighborhood.location.address}</p>
                  <p className="text-muted-foreground">
                    {neighborhood.location.city}, {neighborhood.location.state} {neighborhood.location.zip_code}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </TabsContent>

        <TabsContent value="Events" className="mt-6">
          <EmptyState icon={Calendar} title="No upcoming events" description="Events in this neighborhood will appear here" />
        </TabsContent>

        <TabsContent value="Announcements" className="mt-6">
          <EmptyState icon={Globe} title="No announcements" description="Pinned announcements will appear here" />
        </TabsContent>

        <TabsContent value="Polls" className="mt-6">
          <EmptyState icon={FileText} title="No polls" description="Polls created in this neighborhood will appear here" />
        </TabsContent>
      </Tabs>
    </div>
  );
}
