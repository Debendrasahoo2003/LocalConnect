"use client";

import { createContext, useContext, useCallback } from "react";
import { usePathname } from "next/navigation";
import { useAppStore } from "@/stores/app-store";
import { cn } from "@/lib/utils";
import {
  Home,
  MapPin,
  ShoppingBag,
  Building2,
  Calendar,
  ShieldAlert,
  MessageSquare,
  Bell,
  Users,
  Plus,
} from "lucide-react";
import { type LucideIcon } from "lucide-react";
import { Button } from "@/components/ui/button";
import { routes } from "@/config";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { getInitials } from "@/lib/utils";
import { useAuth } from "@/providers/auth-provider";
import { ScrollArea } from "@/components/ui/scroll-area";

interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
  isActive: boolean;
}

interface SidebarContextType {
  isCollapsed: boolean;
  navItems: NavItem[];
  toggleSidebar: () => void;
}

const SidebarContext = createContext<SidebarContextType>({
  isCollapsed: false,
  navItems: [],
  toggleSidebar: () => {},
});

export function useSidebar() {
  return useContext(SidebarContext);
}

const mainNavItems: { label: string; href: string; icon: LucideIcon }[] = [
  { label: "Home", href: routes.feed, icon: Home },
  { label: "Neighborhood", href: routes.neighborhoods, icon: MapPin },
  { label: "Marketplace", href: routes.marketplace, icon: ShoppingBag },
  { label: "Businesses", href: routes.businesses, icon: Building2 },
  { label: "Events", href: routes.events, icon: Calendar },
  { label: "Safety", href: routes.safety, icon: ShieldAlert },
  { label: "Messages", href: routes.messages, icon: MessageSquare },
  { label: "Notifications", href: routes.notifications, icon: Bell },
];

export function SidebarProvider({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const sidebarOpen = useAppStore((state) => state.sidebarOpen);
  const toggleSidebar = useAppStore((state) => state.toggleSidebar);

  const navItems = mainNavItems.map((item) => ({
    ...item,
    isActive: pathname === item.href || pathname.startsWith(item.href + "/"),
  }));

  return (
    <SidebarContext.Provider
      value={{
        isCollapsed: !sidebarOpen,
        navItems,
        toggleSidebar,
      }}
    >
      {children}
    </SidebarContext.Provider>
  );
}

interface SidebarProps {
  className?: string;
}

export function Sidebar({ className }: SidebarProps) {
  const { isCollapsed, navItems } = useSidebar();
  const { user } = useAuth();

  return (
    <aside
      className={cn(
        "fixed left-0 top-16 z-30 hidden h-[calc(100vh-4rem)] border-r bg-sidebar transition-all duration-300 lg:block",
        isCollapsed ? "w-16" : "w-64",
        className
      )}
    >
      <div className="flex h-full flex-col">
        <div className={cn("p-4", isCollapsed && "p-2")}>
          <Button
            className={cn(
              "w-full gap-2",
              isCollapsed && "p-0 h-10 w-10 mx-auto"
            )}
            size={isCollapsed ? "icon" : "default"}
          >
            <Plus className="h-5 w-5" />
            {!isCollapsed && "Create Post"}
          </Button>
        </div>

        <ScrollArea className="flex-1 px-3">
          <nav className="space-y-1">
            {navItems.map((item) => (
              <a
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors hover:bg-sidebar-accent hover:text-sidebar-accent-foreground",
                  item.isActive &&
                    "bg-sidebar-accent text-sidebar-accent-foreground",
                  isCollapsed && "justify-center px-2"
                )}
                title={isCollapsed ? item.label : undefined}
              >
                <item.icon className="h-5 w-5 shrink-0" />
                {!isCollapsed && <span>{item.label}</span>}
              </a>
            ))}
          </nav>
        </ScrollArea>

        <div
          className={cn(
            "border-t p-4",
            isCollapsed && "p-2 flex justify-center"
          )}
        >
          {user && (
            <a
              href={routes.profile(user.id)}
              className={cn(
                "flex items-center gap-3 rounded-lg transition-colors hover:bg-sidebar-accent p-2",
                isCollapsed && "p-1"
              )}
            >
              <Avatar className="h-8 w-8">
                <AvatarImage src={user.avatar_url || undefined} />
                <AvatarFallback>{getInitials(user.full_name)}</AvatarFallback>
              </Avatar>
              {!isCollapsed && (
                <div className="flex-1 truncate">
                  <p className="text-sm font-medium">{user.full_name}</p>
                  <p className="text-xs text-muted-foreground">View profile</p>
                </div>
              )}
            </a>
          )}
        </div>
      </div>
    </aside>
  );
}
