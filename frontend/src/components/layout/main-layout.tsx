"use client";

import { type ReactNode } from "react";
import { cn } from "@/lib/utils";
import { useSidebar } from "./sidebar";
import { Header } from "./header";
import { MobileNav } from "./mobile-nav";

interface MainLayoutProps {
  children: ReactNode;
}

export function MainLayout({ children }: MainLayoutProps) {
  const { isCollapsed } = useSidebar();

  return (
    <div className="min-h-screen bg-background">
      <Header />
      <div className="flex">
        <aside
          className={cn(
            "fixed left-0 top-16 z-30 hidden h-[calc(100vh-4rem)] border-r bg-sidebar transition-all duration-300 lg:block",
            isCollapsed ? "w-16" : "w-64"
          )}
        >
          <SidebarContent />
        </aside>
        <main
          className={cn(
            "flex-1 pt-16 transition-all duration-300 lg:pl-64",
            isCollapsed && "lg:pl-16"
          )}
        >
          <div className="mx-auto max-w-4xl px-4 py-6 sm:px-6 lg:px-8">
            {children}
          </div>
        </main>
      </div>
      <MobileNav />
    </div>
  );
}

function SidebarContent() {
  const { isCollapsed, navItems } = useSidebar();

  return (
    <nav className="flex h-full flex-col gap-2 p-3">
      <div className="flex-1 space-y-1">
        {navItems.map((item) => (
          <a
            key={item.href}
            href={item.href}
            className={cn(
              "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors hover:bg-sidebar-accent hover:text-sidebar-accent-foreground",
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
      </div>
    </nav>
  );
}
