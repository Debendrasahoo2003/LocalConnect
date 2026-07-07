"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  Home,
  MapPin,
  ShoppingBag,
  MessageSquare,
  Bell,
  Plus,
} from "lucide-react";
import { routes } from "@/config";

const mobileNavItems = [
  { label: "Home", href: routes.feed, icon: Home },
  { label: "Neighborhood", href: routes.neighborhoods, icon: MapPin },
  { label: "Create", href: "#", icon: Plus, isCreate: true },
  { label: "Marketplace", href: routes.marketplace, icon: ShoppingBag },
  { label: "Messages", href: routes.messages, icon: MessageSquare },
];

export function MobileNav() {
  const pathname = usePathname();

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-50 border-t bg-background lg:hidden">
      <div className="flex items-center justify-around h-14">
        {mobileNavItems.map((item) => {
          const isActive = pathname === item.href;
          if (item.isCreate) {
            return (
              <button
                key={item.label}
                className="flex flex-col items-center justify-center -mt-4"
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary text-primary-foreground shadow-lg">
                  <item.icon className="h-6 w-6" />
                </div>
              </button>
            );
          }
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex flex-col items-center justify-center px-3 py-1 text-xs font-medium transition-colors",
                isActive
                  ? "text-primary"
                  : "text-muted-foreground hover:text-foreground"
              )}
            >
              <item.icon className="h-5 w-5 mb-0.5" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
