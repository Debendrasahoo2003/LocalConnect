"use client";

import Link from "next/link";
import { cn } from "@/lib/utils";
import { getInitials } from "@/lib/utils";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { routes } from "@/config";

interface UserAvatarProps {
  userId: string;
  avatarUrl: string | null;
  fullName: string;
  size?: "sm" | "md" | "lg" | "xl";
  showOnlineStatus?: boolean;
  isOnline?: boolean;
  isLink?: boolean;
  className?: string;
}

const sizeMap = {
  sm: "h-8 w-8",
  md: "h-10 w-10",
  lg: "h-12 w-12",
  xl: "h-16 w-16",
};

const dotSizeMap = {
  sm: "h-2.5 w-2.5",
  md: "h-3 w-3",
  lg: "h-3.5 w-3.5",
  xl: "h-4 w-4",
};

export function UserAvatar({
  userId,
  avatarUrl,
  fullName,
  size = "md",
  showOnlineStatus = false,
  isOnline = false,
  isLink = true,
  className,
}: UserAvatarProps) {
  const avatar = (
    <div className={cn("relative inline-flex shrink-0", className)}>
      <Avatar className={cn(sizeMap[size])}>
        <AvatarImage src={avatarUrl || undefined} alt={fullName} />
        <AvatarFallback className="text-sm font-medium">
          {getInitials(fullName)}
        </AvatarFallback>
      </Avatar>
      {showOnlineStatus && (
        <span
          className={cn(
            "absolute bottom-0 right-0 rounded-full border-2 border-background",
            dotSizeMap[size],
            isOnline ? "bg-success" : "bg-muted-foreground"
          )}
        />
      )}
    </div>
  );

  if (isLink) {
    return (
      <Link href={routes.profile(userId)} className="hover:opacity-80 transition-opacity">
        {avatar}
      </Link>
    );
  }

  return avatar;
}
