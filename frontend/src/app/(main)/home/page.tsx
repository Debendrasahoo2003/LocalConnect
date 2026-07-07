"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useInView } from "framer-motion";
import { useFeed } from "@/hooks/use-posts";
import { useAuth } from "@/providers/auth-provider";
import { useIsMobile } from "@/hooks/use-media-query";
import { PostComposer } from "@/components/forms/post-composer";
import { PostCard } from "@/components/posts/post-card";
import { MainContent } from "@/components/layout/main-content";
import { RightSidebar } from "@/components/layout/right-sidebar";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { LoadingSpinner } from "@/components/shared/loading-spinner";
import {
  Flame,
  Hash,
  MapPin,
  RefreshCw,
  Newspaper,
  Users,
} from "lucide-react";

type FeedTab = "for-you" | "following" | "nearby" | "trending";

const tabs: { value: FeedTab; label: string; icon: typeof Newspaper }[] = [
  { value: "for-you", label: "For You", icon: Newspaper },
  { value: "following", label: "Following", icon: Users },
  { value: "nearby", label: "Nearby", icon: MapPin },
  { value: "trending", label: "Trending", icon: Flame },
];

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<FeedTab>("for-you");
  const { user } = useAuth();
  const isMobile = useIsMobile();
  const [refreshing, setRefreshing] = useState(false);
  const feed = useFeed();
  const sentinelRef = useRef<HTMLDivElement>(null);
  const isSentinelInView = useInView(sentinelRef, { margin: "200px" });

  const allPosts = feed.data?.pages.flatMap((page) => page.posts) ?? [];
  const hasMore = feed.hasNextPage ?? false;
  const isLoadingInitial = feed.isLoading;
  const isLoadingMore = feed.isFetchingNextPage;
  const isError = feed.isError;

  useEffect(() => {
    if (isSentinelInView && hasMore && !isLoadingMore) {
      feed.fetchNextPage();
    }
  }, [isSentinelInView, hasMore, isLoadingMore, feed.fetchNextPage]);

  const handleRefresh = useCallback(async () => {
    setRefreshing(true);
    await feed.refetch();
    setRefreshing(false);
  }, [feed]);

  const handleTabChange = useCallback(
    (value: string) => {
      setActiveTab(value as FeedTab);
    },
    []
  );

  const handleRetry = useCallback(() => {
    feed.refetch();
  }, [feed]);

  const PostSkeleton = () => (
    <div className="rounded-xl border bg-card p-4 space-y-4">
      <div className="flex items-center gap-3">
        <Skeleton className="h-10 w-10 rounded-full" />
        <div className="space-y-2 flex-1">
          <Skeleton className="h-4 w-32" />
          <Skeleton className="h-3 w-20" />
        </div>
      </div>
      <div className="space-y-2">
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-3/4" />
        <Skeleton className="h-4 w-1/2" />
      </div>
      <Skeleton className="h-48 w-full rounded-lg" />
      <div className="flex gap-4">
        <Skeleton className="h-8 w-16 rounded-md" />
        <Skeleton className="h-8 w-16 rounded-md" />
        <Skeleton className="h-8 w-16 rounded-md" />
      </div>
    </div>
  );

  if (isError) {
    return (
      <MainContent>
        <div className="space-y-4">
          <ErrorState
            title="Failed to load feed"
            message="Unable to load your feed. Please check your connection."
            onRetry={handleRetry}
          />
        </div>
      </MainContent>
    );
  }

  return (
    <MainContent>
      <div className="space-y-4">
        {isMobile && refreshing && (
          <div className="flex items-center justify-center py-2">
            <RefreshCw className="h-5 w-5 animate-spin text-primary" />
          </div>
        )}

        <Tabs
          defaultValue="for-you"
          value={activeTab}
          onValueChange={handleTabChange}
          className="w-full"
        >
          <div className="sticky top-16 z-20 -mx-4 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 px-4 pb-0 border-b">
            <TabsList className="w-full justify-start gap-0 h-12 bg-transparent p-0">
              {tabs.map((tab) => (
                <TabsTrigger
                  key={tab.value}
                  value={tab.value}
                  className="flex items-center gap-2 rounded-none border-b-2 border-transparent px-4 py-3 text-sm font-medium text-muted-foreground data-[state=active]:border-primary data-[state=active]:text-foreground data-[state=active]:bg-transparent data-[state=active]:shadow-none"
                >
                  <tab.icon className="h-4 w-4" />
                  <span className="hidden sm:inline">{tab.label}</span>
                </TabsTrigger>
              ))}
            </TabsList>
          </div>

          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 4 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -4 }}
              transition={{ duration: 0.15 }}
            >
              <TabsContent value={activeTab} className="mt-0 pt-4 space-y-4">
                <PostComposer
                  user={user}
                  onPostCreated={handleRefresh}
                />

                {isLoadingInitial ? (
                  <div className="space-y-4">
                    {Array.from({ length: 3 }).map((_, i) => (
                      <PostSkeleton key={i} />
                    ))}
                  </div>
                ) : allPosts.length === 0 ? (
                  <EmptyState
                    icon={Newspaper}
                    title={
                      activeTab === "for-you"
                        ? "No posts in your feed"
                        : activeTab === "following"
                          ? "No posts from people you follow"
                          : activeTab === "nearby"
                            ? "No nearby posts"
                            : "No trending posts"
                    }
                    description={
                      activeTab === "for-you"
                        ? "Follow some neighbors or join a neighborhood to see posts here."
                        : activeTab === "nearby"
                          ? "Enable location to see posts from your area."
                          : "Posts will appear here when there's activity."
                    }
                    actionLabel={
                      activeTab === "for-you" ? "Explore Neighborhoods" : undefined
                    }
                    onAction={
                      activeTab === "for-you"
                        ? () => window.location.href = "/neighborhoods"
                        : undefined
                    }
                  />
                ) : (
                  <div className="space-y-4">
                    {allPosts.map((post) => (
                      <PostCard key={post.id} post={post} />
                    ))}

                    <div ref={sentinelRef} className="py-4">
                      {isLoadingMore && (
                        <div className="flex justify-center">
                          <LoadingSpinner size="md" />
                        </div>
                      )}
                      {!hasMore && allPosts.length > 0 && (
                        <p className="text-center text-sm text-muted-foreground">
                          You&apos;ve caught up! Check back later for new posts.
                        </p>
                      )}
                    </div>
                  </div>
                )}
              </TabsContent>
            </motion.div>
          </AnimatePresence>
        </Tabs>
      </div>
    </MainContent>
  );
}
