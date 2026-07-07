"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { useCreatePost } from "@/hooks/use-posts";
import { useIsMobile } from "@/hooks/use-media-query";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { UserAvatar } from "@/components/shared/user-avatar";
import { ImageUpload } from "@/components/shared/image-upload";
import { getInitials, getErrorMessage } from "@/lib/utils";
import { appConfig } from "@/config";
import { toast } from "sonner";
import type { User } from "@/types";
import {
  ImageIcon,
  Video,
  BarChart3,
  MapPin,
  Smile,
  Send,
  X,
  Loader2,
  Globe,
  Users,
  Lock,
} from "lucide-react";

interface PostComposerProps {
  user: User | null;
  onPostCreated?: () => void;
  expanded?: boolean;
  placeholder?: string;
  className?: string;
}

const DRAFT_KEY = "localconnect-post-draft";

export function PostComposer({
  user,
  onPostCreated,
  expanded: initialExpanded = false,
  placeholder = "What's on your mind?",
  className,
}: PostComposerProps) {
  const [isExpanded, setIsExpanded] = useState(initialExpanded);
  const [content, setContent] = useState("");
  const [images, setImages] = useState<File[]>([]);
  const [visibility, setVisibility] = useState("public");
  const [location, setLocation] = useState("");
  const [showPollCreator, setShowPollCreator] = useState(false);
  const [charCount, setCharCount] = useState(0);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const composerRef = useRef<HTMLDivElement>(null);
  const isMobile = useIsMobile();
  const createPost = useCreatePost();

  useEffect(() => {
    try {
      const draft = localStorage.getItem(DRAFT_KEY);
      if (draft) {
        const parsed = JSON.parse(draft);
        setContent(parsed.content || "");
        setVisibility(parsed.visibility || "public");
        if (parsed.content) setIsExpanded(true);
      }
    } catch {}
  }, []);

  useEffect(() => {
    if (content || visibility !== "public") {
      try {
        localStorage.setItem(
          DRAFT_KEY,
          JSON.stringify({ content, visibility })
        );
      } catch {}
    }
  }, [content, visibility]);

  useEffect(() => {
    setCharCount(content.length);
  }, [content]);

  const handleExpand = useCallback(() => {
    setIsExpanded(true);
    setTimeout(() => {
      textareaRef.current?.focus();
    }, 100);
  }, []);

  const handleCollapse = useCallback(() => {
    if (!content.trim() && images.length === 0) {
      setIsExpanded(false);
    }
  }, [content, images.length]);

  const autoResizeTextarea = useCallback(() => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = "auto";
      textarea.style.height = `${Math.min(textarea.scrollHeight, 300)}px`;
    }
  }, []);

  const handleContentChange = useCallback(
    (e: React.ChangeEvent<HTMLTextAreaElement>) => {
      setContent(e.target.value);
      autoResizeTextarea();
    },
    [autoResizeTextarea]
  );

  const handleSubmit = useCallback(async () => {
    if (!content.trim() || createPost.isPending) return;

    try {
      const formData = new FormData();
      formData.append("content", content.trim());

      images.forEach((file) => {
        formData.append("images", file);
      });

      formData.append("visibility", visibility);
      if (location) formData.append("location", location);

      await createPost.mutateAsync(formData);
      setContent("");
      setImages([]);
      setLocation("");
      setVisibility("public");
      setIsExpanded(false);
      localStorage.removeItem(DRAFT_KEY);

      toast.success("Post created successfully");
      onPostCreated?.();
    } catch (error) {
      toast.error(getErrorMessage(error));
    }
  }, [content, createPost, images, location, visibility, onPostCreated]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
        e.preventDefault();
        handleSubmit();
      }
      if (e.key === "Escape") {
        handleCollapse();
      }
    },
    [handleSubmit, handleCollapse]
  );

  const handleDiscard = useCallback(() => {
    setContent("");
    setImages([]);
    setLocation("");
    setVisibility("public");
    setIsExpanded(false);
    localStorage.removeItem(DRAFT_KEY);
  }, []);

  if (!user) return null;

  const remainingChars = appConfig.limits.postMaxLength - charCount;
  const isOverLimit = charCount > appConfig.limits.postMaxLength;

  return (
    <div
      ref={composerRef}
      className={cn(
        "rounded-xl border bg-card shadow-sm transition-shadow",
        isExpanded && "shadow-md",
        className
      )}
    >
      <div className="p-4">
        {!isExpanded ? (
          <button
            onClick={handleExpand}
            className="flex w-full items-center gap-3"
          >
            <Avatar className="h-10 w-10 shrink-0">
              <AvatarImage src={user.avatar_url || undefined} />
              <AvatarFallback>{getInitials(user.full_name)}</AvatarFallback>
            </Avatar>
            <div className="flex-1 rounded-full bg-muted px-4 py-2.5 text-left text-sm text-muted-foreground transition-colors hover:bg-muted/80">
              {placeholder}
            </div>
          </button>
        ) : (
          <AnimatePresence>
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.2 }}
              className="space-y-4"
            >
              <div className="flex items-start gap-3">
                <UserAvatar
                  userId={user.id}
                  avatarUrl={user.avatar_url}
                  fullName={user.full_name}
                  size="md"
                />
                <div className="flex-1 space-y-3">
                  <textarea
                    ref={textareaRef}
                    value={content}
                    onChange={handleContentChange}
                    onKeyDown={handleKeyDown}
                    placeholder={placeholder}
                    className="w-full resize-none bg-transparent text-base outline-none placeholder:text-muted-foreground min-h-[100px]"
                    autoFocus
                    maxLength={appConfig.limits.postMaxLength + 100}
                  />

                  {images.length > 0 && (
                    <ImageUpload
                      files={images as any}
                      setFiles={(files) => setImages(files as unknown as File[])}
                      maxFiles={appConfig.upload.maxImagesPerPost}
                    />
                  )}

                  {location && (
                    <div className="flex items-center gap-2 rounded-lg bg-muted px-3 py-1.5 text-sm">
                      <MapPin className="h-3.5 w-3.5 text-primary" />
                      <span>{location}</span>
                      <button
                        onClick={() => setLocation("")}
                        className="ml-auto text-muted-foreground hover:text-foreground"
                      >
                        <X className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  )}
                </div>
              </div>

              <div className="flex items-center justify-between border-t pt-3">
                <div className="flex items-center gap-1">
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    className="gap-1.5 text-muted-foreground"
                    onClick={() =>
                      document.getElementById("image-upload")?.click()
                    }
                  >
                    <ImageIcon className="h-4 w-4" />
                    <span className="hidden sm:inline">Photo</span>
                  </Button>
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    className="gap-1.5 text-muted-foreground"
                  >
                    <Video className="h-4 w-4" />
                    <span className="hidden sm:inline">Video</span>
                  </Button>
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    className={cn(
                      "gap-1.5 text-muted-foreground",
                      showPollCreator && "text-primary"
                    )}
                    onClick={() => setShowPollCreator(!showPollCreator)}
                  >
                    <BarChart3 className="h-4 w-4" />
                    <span className="hidden sm:inline">Poll</span>
                  </Button>
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    className="gap-1.5 text-muted-foreground"
                    onClick={() => {
                      const loc = prompt("Enter a location:");
                      if (loc) setLocation(loc);
                    }}
                  >
                    <MapPin className="h-4 w-4" />
                    <span className="hidden sm:inline">Location</span>
                  </Button>
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    className="gap-1.5 text-muted-foreground"
                  >
                    <Smile className="h-4 w-4" />
                  </Button>
                </div>

                <div className="flex items-center gap-2">
                  <Select value={visibility} onValueChange={setVisibility}>
                    <SelectTrigger className="h-8 w-auto gap-1 border-0 bg-muted/50 px-2 text-xs">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="public" className="text-xs">
                        <span className="flex items-center gap-2">
                          <Globe className="h-3 w-3" /> Public
                        </span>
                      </SelectItem>
                      <SelectItem value="neighborhood" className="text-xs">
                        <span className="flex items-center gap-2">
                          <Users className="h-3 w-3" /> Neighborhood
                        </span>
                      </SelectItem>
                      <SelectItem value="private" className="text-xs">
                        <span className="flex items-center gap-2">
                          <Lock className="h-3 w-3" /> Private
                        </span>
                      </SelectItem>
                    </SelectContent>
                  </Select>

                  <div className="hidden items-center gap-2 sm:flex">
                    <span
                      className={cn(
                        "text-xs tabular-nums",
                        isOverLimit
                          ? "text-destructive font-medium"
                          : charCount > appConfig.limits.postMaxLength * 0.9
                            ? "text-warning"
                            : "text-muted-foreground"
                      )}
                    >
                      {charCount}/{appConfig.limits.postMaxLength}
                    </span>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={handleDiscard}
                      disabled={!content.trim() && images.length === 0}
                      className="text-muted-foreground"
                    >
                      Discard
                    </Button>
                    <Button
                      size="sm"
                      onClick={handleSubmit}
                      disabled={
                        !content.trim() || createPost.isPending || isOverLimit
                      }
                      loading={createPost.isPending}
                      className="gap-1.5"
                    >
                      <Send className="h-3.5 w-3.5" />
                      <span>Post</span>
                    </Button>
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-between border-t pt-3 sm:hidden">
                <span
                  className={cn(
                    "text-xs tabular-nums",
                    isOverLimit
                      ? "text-destructive font-medium"
                      : charCount > appConfig.limits.postMaxLength * 0.9
                        ? "text-warning"
                        : "text-muted-foreground"
                  )}
                >
                  {charCount}/{appConfig.limits.postMaxLength}
                </span>
                <div className="flex gap-2">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={handleDiscard}
                    disabled={!content.trim() && images.length === 0}
                  >
                    Discard
                  </Button>
                  <Button
                    size="sm"
                    onClick={handleSubmit}
                    disabled={
                      !content.trim() || createPost.isPending || isOverLimit
                    }
                    loading={createPost.isPending}
                  >
                    <Send className="h-3.5 w-3.5 mr-1" />
                    Post
                  </Button>
                </div>
              </div>
            </motion.div>
          </AnimatePresence>
        )}
      </div>
    </div>
  );
}
