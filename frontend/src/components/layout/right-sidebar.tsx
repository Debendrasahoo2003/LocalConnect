"use client";

import { useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import { cn } from "@/lib/utils";
import { useTrendingPosts } from "@/hooks/use-posts";
import { useAuth } from "@/providers/auth-provider";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { routes } from "@/config";
import { getInitials, formatNumber } from "@/lib/utils";
import {
  Hash,
  TrendingUp,
  Users,
  MapPin,
  Plus,
  Star,
  ChevronRight,
  ExternalLink,
  UserPlus,
} from "lucide-react";

const trendingTopics = [
  { tag: "SummerBlockParty", postCount: 342 },
  { tag: "LostPetAlert", postCount: 156 },
  { tag: "FarmersMarket", postCount: 89 },
  { tag: "NeighborhoodWatch", postCount: 67 },
  { tag: "GarageSale", postCount: 54 },
  { tag: "CommunityCleanup", postCount: 42 },
];

const suggestedNeighborhoods = [
  {
    id: "1",
    name: "Downtown Heights",
    memberCount: 1240,
    image: null,
    isJoinable: true,
  },
  {
    id: "2",
    name: "Riverside Park",
    memberCount: 892,
    image: null,
    isJoinable: true,
  },
  {
    id: "3",
    name: "Oakwood Estates",
    memberCount: 567,
    image: null,
    isJoinable: true,
  },
];

const suggestedUsers = [
  {
    id: "1",
    full_name: "Sarah Johnson",
    avatar_url: null,
    bio: "Community organizer",
  },
  {
    id: "2",
    full_name: "Mike Chen",
    avatar_url: null,
    bio: "Local artist & photographer",
  },
  {
    id: "3",
    full_name: "Emily Rodriguez",
    avatar_url: null,
    bio: "Neighborhood watch coordinator",
  },
];

const footerLinks = [
  { label: "About", href: "/about" },
  { label: "Privacy", href: "/privacy" },
  { label: "Terms", href: "/terms" },
  { label: "Help", href: "/help" },
  { label: "Contact", href: "/contact" },
  { label: "Safety", href: "/safety" },
  { label: "Accessibility", href: "/accessibility" },
];

export function RightSidebar({ className }: { className?: string }) {
  const { user } = useAuth();
  const { data: trendingPosts, isLoading: trendingLoading } =
    useTrendingPosts(5);
  const [joinedNeighborhoods, setJoinedNeighborhoods] = useState<Set<string>>(
    new Set()
  );
  const [followedUsers, setFollowedUsers] = useState<Set<string>>(new Set());

  const handleJoinNeighborhood = (id: string) => {
    setJoinedNeighborhoods((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const handleFollowUser = (id: string) => {
    setFollowedUsers((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  return (
    <aside
      className={cn(
        "sticky top-20 max-h-[calc(100vh-5rem)] overflow-y-auto scrollbar-hide space-y-4",
        className
      )}
    >
      <TrendingTopicsSection
        topics={trendingTopics}
        trendingPosts={trendingPosts ?? []}
        isLoading={trendingLoading}
      />

      <Separator />

      <SuggestedNeighborhoodsSection
        neighborhoods={suggestedNeighborhoods}
        joinedNeighborhoods={joinedNeighborhoods}
        onJoin={handleJoinNeighborhood}
      />

      <Separator />

      <SuggestedUsersSection
        users={suggestedUsers}
        followedUsers={followedUsers}
        onFollow={handleFollowUser}
      />

      <Separator />

      <SponsoredContent />

      <Separator />

      <FooterLinks links={footerLinks} />
    </aside>
  );
}

function TrendingTopicsSection({
  topics,
  trendingPosts,
  isLoading,
}: {
  topics: typeof trendingTopics;
  trendingPosts: unknown[];
  isLoading: boolean;
}) {
  return (
    <div className="rounded-xl border bg-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <TrendingUp className="h-4 w-4 text-primary" />
        <h3 className="text-sm font-semibold">Trending Near You</h3>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="flex items-center gap-2">
              <Skeleton className="h-4 w-4 rounded" />
              <div className="space-y-1 flex-1">
                <Skeleton className="h-3 w-24" />
                <Skeleton className="h-2 w-16" />
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="space-y-2">
          {topics.slice(0, 5).map((topic) => (
            <Link
              key={topic.tag}
              href={`/search?q=${topic.tag}`}
              className="flex items-center gap-2 rounded-lg p-2 transition-colors hover:bg-accent group"
            >
              <Hash className="h-4 w-4 shrink-0 text-muted-foreground group-hover:text-primary" />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">
                  #{topic.tag}
                </p>
                <p className="text-xs text-muted-foreground">
                  {formatNumber(topic.postCount)} posts
                </p>
              </div>
            </Link>
          ))}
          <Link
            href="/explore"
            className="flex items-center gap-1 text-xs text-primary hover:underline pt-1"
          >
            Show more <ChevronRight className="h-3 w-3" />
          </Link>
        </div>
      )}
    </div>
  );
}

function SuggestedNeighborhoodsSection({
  neighborhoods,
  joinedNeighborhoods,
  onJoin,
}: {
  neighborhoods: typeof suggestedNeighborhoods;
  joinedNeighborhoods: Set<string>;
  onJoin: (id: string) => void;
}) {
  return (
    <div className="rounded-xl border bg-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <MapPin className="h-4 w-4 text-primary" />
        <h3 className="text-sm font-semibold">Suggested Neighborhoods</h3>
      </div>
      <div className="space-y-2">
        {neighborhoods.map((neighborhood) => (
          <div
            key={neighborhood.id}
            className="flex items-center gap-3 rounded-lg p-2 transition-colors hover:bg-accent"
          >
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary">
              <MapPin className="h-5 w-5" />
            </div>
            <div className="flex-1 min-w-0">
              <Link
                href={routes.neighborhood(neighborhood.id)}
                className="text-sm font-medium hover:underline truncate block"
              >
                {neighborhood.name}
              </Link>
              <p className="text-xs text-muted-foreground">
                {formatNumber(neighborhood.memberCount)} members
              </p>
            </div>
            <Button
              variant={
                joinedNeighborhoods.has(neighborhood.id)
                  ? "default"
                  : "outline"
              }
              size="sm"
              className={cn(
                "shrink-0 h-8 px-3",
                joinedNeighborhoods.has(neighborhood.id) &&
                  "bg-primary text-primary-foreground"
              )}
              onClick={() => onJoin(neighborhood.id)}
            >
              {joinedNeighborhoods.has(neighborhood.id) ? (
                "Joined"
              ) : (
                <>
                  <Plus className="h-3 w-3 mr-1" />
                  Join
                </>
              )}
            </Button>
          </div>
        ))}
      </div>
    </div>
  );
}

function SuggestedUsersSection({
  users,
  followedUsers,
  onFollow,
}: {
  users: typeof suggestedUsers;
  followedUsers: Set<string>;
  onFollow: (id: string) => void;
}) {
  return (
    <div className="rounded-xl border bg-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <Users className="h-4 w-4 text-primary" />
        <h3 className="text-sm font-semibold">People to Follow</h3>
      </div>
      <div className="space-y-2">
        {users.map((suggestedUser) => (
          <div
            key={suggestedUser.id}
            className="flex items-center gap-3 rounded-lg p-2 transition-colors hover:bg-accent"
          >
            <Link href={routes.profile(suggestedUser.id)}>
              <Avatar className="h-9 w-9">
                <AvatarImage src={suggestedUser.avatar_url || undefined} />
                <AvatarFallback className="text-xs">
                  {getInitials(suggestedUser.full_name)}
                </AvatarFallback>
              </Avatar>
            </Link>
            <div className="flex-1 min-w-0">
              <Link
                href={routes.profile(suggestedUser.id)}
                className="text-sm font-medium hover:underline truncate block"
              >
                {suggestedUser.full_name}
              </Link>
              {suggestedUser.bio && (
                <p className="text-xs text-muted-foreground truncate">
                  {suggestedUser.bio}
                </p>
              )}
            </div>
            <Button
              variant={followedUsers.has(suggestedUser.id) ? "default" : "outline"}
              size="sm"
              className={cn(
                "shrink-0 h-8 px-3",
                followedUsers.has(suggestedUser.id) &&
                  "bg-primary text-primary-foreground"
              )}
              onClick={() => onFollow(suggestedUser.id)}
            >
              {followedUsers.has(suggestedUser.id) ? (
                "Following"
              ) : (
                <>
                  <UserPlus className="h-3 w-3 mr-1" />
                  Follow
                </>
              )}
            </Button>
          </div>
        ))}
      </div>
    </div>
  );
}

function SponsoredContent() {
  return (
    <div className="rounded-xl border bg-card p-4">
      <div className="flex items-center gap-2 mb-3">
        <Star className="h-4 w-4 text-amber-500" />
        <h3 className="text-sm font-semibold">Sponsored</h3>
      </div>
      <div className="rounded-lg bg-muted/50 p-3 space-y-2">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
            <Building2Icon className="h-5 w-5 text-primary" />
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium truncate">
              Downtown Cafe & Bakery
            </p>
            <p className="text-xs text-muted-foreground">
              Sponsored · Local Business
            </p>
          </div>
        </div>
        <p className="text-xs text-muted-foreground">
          New summer menu available! Visit us for fresh pastries and specialty
          coffee. Mention LocalConnect for 10% off.
        </p>
        <Button variant="outline" size="sm" className="w-full gap-1 text-xs">
          <ExternalLink className="h-3 w-3" />
          Learn More
        </Button>
      </div>
      <div className="mt-2 rounded-lg bg-muted/50 p-3 space-y-2">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-success/10">
            <ShieldIcon className="h-5 w-5 text-success" />
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium truncate">
              SecureHome Alarm Systems
            </p>
            <p className="text-xs text-muted-foreground">
              Sponsored · Service
            </p>
          </div>
        </div>
        <p className="text-xs text-muted-foreground">
          Protect your home with 24/7 monitoring. Neighbors get a special
          discount. Free installation this month.
        </p>
        <Button variant="outline" size="sm" className="w-full gap-1 text-xs">
          <ExternalLink className="h-3 w-3" />
          Get Offer
        </Button>
      </div>
    </div>
  );
}

function FooterLinks({ links }: { links: typeof footerLinks }) {
  return (
    <div className="flex flex-wrap gap-x-3 gap-y-1 px-1">
      {links.map((link) => (
        <Link
          key={link.href}
          href={link.href}
          className="text-xs text-muted-foreground hover:text-foreground hover:underline"
        >
          {link.label}
        </Link>
      ))}
      <p className="w-full text-xs text-muted-foreground mt-2">
        &copy; {new Date().getFullYear()} LocalConnect, Inc.
      </p>
    </div>
  );
}

function Building2Icon({ className }: { className?: string }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
    >
      <path d="M3 21h18" />
      <path d="M6 21V3h12v18" />
      <path d="M10 7h4" />
      <path d="M10 11h4" />
      <path d="M10 15h4" />
    </svg>
  );
}

function ShieldIcon({ className }: { className?: string }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
    >
      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10" />
    </svg>
  );
}
