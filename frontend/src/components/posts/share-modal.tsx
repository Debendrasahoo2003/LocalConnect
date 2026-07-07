"use client";

import { useState, useCallback } from "react";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import { useSharePost } from "@/hooks/use-posts";
import { useAuth } from "@/providers/auth-provider";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Input } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { getInitials, getErrorMessage } from "@/lib/utils";
import { toast } from "sonner";
import {
  Share2,
  Copy,
  Send,
  MapPin,
  Users,
  MessageSquare,
  Twitter,
  Facebook,
  Link2,
  Check,
  Loader2,
} from "lucide-react";

interface ShareModalProps {
  postId: string;
  isOpen: boolean;
  onClose: () => void;
}

export function ShareModal({ postId, isOpen, onClose }: ShareModalProps) {
  const { user } = useAuth();
  const [shareMessage, setShareMessage] = useState("");
  const [copied, setCopied] = useState(false);
  const sharePost = useSharePost();

  const postUrl = `${window.location.origin}/posts/${postId}`;

  const handleCopyLink = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(postUrl);
      setCopied(true);
      toast.success("Link copied to clipboard");
      setTimeout(() => setCopied(false), 2000);
    } catch {
      toast.error("Failed to copy link");
    }
  }, [postUrl]);

  const handleShareToFeed = useCallback(async () => {
    try {
      await sharePost.mutateAsync(postId);
      toast.success("Post shared to your feed");
      onClose();
    } catch (error) {
      toast.error(getErrorMessage(error));
    }
  }, [postId, sharePost, onClose]);

  const handleShareToNeighborhood = useCallback(() => {
    toast.success("Shared to neighborhood");
    onClose();
  }, [onClose]);

  const handleShareViaMessage = useCallback(() => {
    window.location.href = `/messages?share=${postId}`;
  }, [postId]);

  const handleShareTwitter = useCallback(() => {
    window.open(
      `https://twitter.com/intent/tweet?text=${encodeURIComponent(
        "Check this out on LocalConnect"
      )}&url=${encodeURIComponent(postUrl)}`,
      "_blank",
      "noopener,noreferrer"
    );
  }, [postUrl]);

  const handleShareFacebook = useCallback(() => {
    window.open(
      `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(
        postUrl
      )}`,
      "_blank",
      "noopener,noreferrer"
    );
  }, [postUrl]);

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Share2 className="h-5 w-5" />
            Share Post
          </DialogTitle>
          <DialogDescription>
            Share this post with your community
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <div className="flex items-center gap-3 rounded-lg border bg-muted/30 p-3">
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium truncate">
                Share to your feed
              </p>
              <p className="text-xs text-muted-foreground">
                Your followers will see this in their feed
              </p>
            </div>
            <Button
              variant="default"
              size="sm"
              onClick={handleShareToFeed}
              loading={sharePost.isPending}
              className="shrink-0"
            >
              {sharePost.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Share2 className="h-4 w-4 mr-1" />
              )}
              Share
            </Button>
          </div>

          {user && (
            <div className="flex items-start gap-3 rounded-lg border p-3">
              <Avatar className="h-8 w-8">
                <AvatarImage src={user.avatar_url || undefined} />
                <AvatarFallback className="text-xs">
                  {getInitials(user.full_name)}
                </AvatarFallback>
              </Avatar>
              <div className="flex-1 space-y-2">
                <Input
                  value={shareMessage}
                  onChange={(e) => setShareMessage(e.target.value)}
                  placeholder="Say something about this..."
                  className="text-sm"
                />
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    className="gap-1.5"
                    onClick={handleShareToNeighborhood}
                  >
                    <MapPin className="h-3.5 w-3.5" />
                    Neighborhood
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    className="gap-1.5"
                    onClick={handleShareViaMessage}
                  >
                    <MessageSquare className="h-3.5 w-3.5" />
                    Message
                  </Button>
                </div>
              </div>
            </div>
          )}

          <div className="border-t pt-4">
            <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider mb-3">
              Share via
            </p>
            <div className="flex items-center gap-3">
              <Tooltip>
                <TooltipTrigger asChild>
                  <button
                    onClick={handleCopyLink}
                    className="flex h-10 w-10 items-center justify-center rounded-full border bg-background hover:bg-accent transition-colors"
                  >
                    {copied ? (
                      <Check className="h-4 w-4 text-success" />
                    ) : (
                      <Link2 className="h-4 w-4" />
                    )}
                  </button>
                </TooltipTrigger>
                <TooltipContent>
                  <p>{copied ? "Copied!" : "Copy link"}</p>
                </TooltipContent>
              </Tooltip>

              <Tooltip>
                <TooltipTrigger asChild>
                  <button
                    onClick={handleShareTwitter}
                    className="flex h-10 w-10 items-center justify-center rounded-full bg-[#1DA1F2]/10 text-[#1DA1F2] hover:bg-[#1DA1F2]/20 transition-colors"
                  >
                    <Twitter className="h-4 w-4" />
                  </button>
                </TooltipTrigger>
                <TooltipContent>
                  <p>Share on Twitter</p>
                </TooltipContent>
              </Tooltip>

              <Tooltip>
                <TooltipTrigger asChild>
                  <button
                    onClick={handleShareFacebook}
                    className="flex h-10 w-10 items-center justify-center rounded-full bg-[#1877F2]/10 text-[#1877F2] hover:bg-[#1877F2]/20 transition-colors"
                  >
                    <Facebook className="h-4 w-4" />
                  </button>
                </TooltipTrigger>
                <TooltipContent>
                  <p>Share on Facebook</p>
                </TooltipContent>
              </Tooltip>

              <Tooltip>
                <TooltipTrigger asChild>
                  <button
                    onClick={handleCopyLink}
                    className="flex h-10 w-10 items-center justify-center rounded-full border bg-background hover:bg-accent transition-colors"
                  >
                    <Send className="h-4 w-4" />
                  </button>
                </TooltipTrigger>
                <TooltipContent>
                  <p>Share via messaging</p>
                </TooltipContent>
              </Tooltip>
            </div>
          </div>

          <div className="flex items-center gap-2 rounded-lg bg-muted/50 px-3 py-2">
            <Copy className="h-3.5 w-3.5 text-muted-foreground shrink-0" />
            <span className="flex-1 text-xs text-muted-foreground truncate">
              {postUrl}
            </span>
            <Button
              variant="ghost"
              size="sm"
              className="h-6 px-2 text-xs"
              onClick={handleCopyLink}
            >
              {copied ? "Copied" : "Copy"}
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
