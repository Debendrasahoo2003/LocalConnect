"use client";

import { useEffect, type ReactNode } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/providers/auth-provider";
import { useSocket } from "@/providers/socket-provider";
import { useAppStore } from "@/stores/app-store";
import { MainLayout } from "@/components/layout/main-layout";
import { LoadingSpinner } from "@/components/shared/loading-spinner";
import { routes } from "@/config";

export function MainLayoutWrapper({ children }: { children: ReactNode }) {
  const router = useRouter();
  const { user, isAuthenticated, isLoading } = useAuth();
  const { joinNeighborhood } = useSocket();
  const currentNeighborhood = useAppStore((state) => state.currentNeighborhood);

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push(routes.login);
    }
  }, [isLoading, isAuthenticated, router]);

  useEffect(() => {
    if (currentNeighborhood && isAuthenticated) {
      joinNeighborhood(currentNeighborhood);
    }
  }, [currentNeighborhood, isAuthenticated, joinNeighborhood]);

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  return <MainLayout>{children}</MainLayout>;
}
