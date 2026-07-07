"use client";

import { useState, useRef, useCallback, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { useCreatePost } from "@/hooks/use-posts";
import { useAuth } from "@/providers/auth-provider";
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
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import { UserAvatar } from "@/components/shared/user-avatar";
import { ImageUpload } from "@/components/shared/image-upload";
import { PollCreator } from "@/components/forms/poll-creator";
import { getInitials, getErrorMessage } from "@/lib/utils";
import { appConfig } from "@/config";
import { toast } from "sonner";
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
  Calendar,
  Clock,
  Hash,
} from "lucide-react";

interface CreatePostModalProps {
  isOpen: boolean;
  onClose: () => void;
  onPostCreated?: () => void;
}

const DRAFT_KEY = "localconnect-create-post-draft";

export function CreatePostModal({
  isOpen,
  onClose,
  onPostCreated,
}: CreatePostModalProps) {
  const { user } = useAuth();
  const [content, setContent] = useState("");
  const [images, setImages] = useState<File[]>([]);
  const [visibility, setVisibility] = useState("public");
  const [location, setLocation] = useState("");
  const [tags, setTags] = useState<string[]>([]);
  const [tagInput, setTagInput] = useState("");
  const [showPoll, setShowPoll] = useState(false);
  const [pollOptions, setPollOptions] = useState<string[]>(["", ""]);
  const [pollQuestion, setPollQuestion] = useState("");
  const [pollMultipleChoice, setPollMultipleChoice] = useState(false);
  const [pollAnonymous, setPollAnonymous] = useState(false);
  const [pollExpiration, setPollExpiration] = useState("24");
  const [charCount, setCharCount] = useState(0);
  const [hasUnsaved, setHasUnsaved] = useState(false);
  const [showCloseConfirm, setShowCloseConfirm] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const createPost = useCreatePost();

  useEffect(() => {
    if (isOpen) {
      try {
        const draft = localStorage.getItem(DRAFT_KEY);
        if (draft) {
          const parsed = JSON.parse(draft);
          setContent(parsed.content || "");
          setVisibility(parsed.visibility || "public");
          setLocation(parsed.location || "");
          setPollQuestion(parsed.pollQuestion || "");
          setPollOptions(parsed.pollOptions || ["", ""]);
          setShowPoll(parsed.showPoll || false);
        }
      } catch {}
      setTimeout(() => textareaRef.current?.focus(), 100);
    }
  }, [isOpen]);

  useEffect(() => {
    if (content || images.length > 0 || location || showPoll) {
      setHasUnsaved(true);
      try {
        localStorage.setItem(
          DRAFT_KEY,
          JSON.stringify({
            content,
            visibility,
            location,
            pollQuestion,
            pollOptions,
            showPoll,
          })
        );
      } catch {}
    } else {
      setHasUnsaved(false);
    }
  }, [content, visibility, location, showPoll, pollQuestion, pollOptions, images.length]);

  useEffect(() => {
    setCharCount(content.length);
  }, [content]);

  const autoResize = useCallback(() => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = "auto";
      textarea.style.height = `${Math.min(textarea.scrollHeight, 400)}px`;
    }
  }, []);

  const handleClose = useCallback(() => {
    if (hasUnsaved) {
      setShowCloseConfirm(true);
    } else {
      handleDiscard();
    }
  }, [hasUnsaved]);

  const handleDiscard = useCallback(() => {
    setContent("");
    setImages([]);
    setVisibility("public");
    setLocation("");
    setTags([]);
    setTagInput("");
    setShowPoll(false);
    setPollQuestion("");
    setPollOptions(["", ""]);
    setPollMultipleChoice(false);
    setPollAnonymous(false);
    setPollExpiration("24");
    setHasUnsaved(false);
    localStorage.removeItem(DRAFT_KEY);
    setShowCloseConfirm(false);
    onClose();
  }, [onClose]);

  const handleAddTag = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === "Enter" && tagInput.trim()) {
        e.preventDefault();
        const tag = tagInput.trim().replace(/^#/, "");
        if (tag && !tags.includes(tag) && tags.length < appConfig.limits.maxTags) {
          setTags([...tags, tag]);
        }
        setTagInput("");
      }
    },
    [tagInput, tags]
  );

  const handleRemoveTag = useCallback(
    (tag: string) => {
      setTags(tags.filter((t) => t !== tag));
    },
    [tags]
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
      if (tags.length > 0) formData.append("tags", JSON.stringify(tags));

      if (showPoll && pollQuestion.trim() && pollOptions.filter((o) => o.trim()).length >= 2) {
        formData.append("poll_question", pollQuestion.trim());
        pollOptions
          .filter((o) => o.trim())
          .forEach((opt, i) => {
            formData.append(`poll_options[${i}]`, opt.trim());
          });
        formData.append("poll_multiple_choice", String(pollMultipleChoice));
        formData.append("poll_anonymous", String(pollAnonymous));
        formData.append("poll_expires_in", pollExpiration);
      }

      await createPost.mutateAsync(formData);
      handleDiscard();
      toast.success("Post created successfully");
      onPostCreated?.();
    } catch (error) {
      toast.error(getErrorMessage(error));
    }
  }, [
    content,
    createPost,
    images,
    visibility,
    location,
    tags,
    showPoll,
    pollQuestion,
    pollOptions,
    pollMultipleChoice,
    pollAnonymous,
    pollExpiration,
    handleDiscard,
    onPostCreated,
  ]);

  const remainingChars = appConfig.limits.postMaxLength - charCount;
  const isOverLimit = charCount > appConfig.limits.postMaxLength;

  if (!user) return null;

  return (
    <>
      <Dialog open={isOpen} onOpenChange={handleClose}>
        <DialogContent className="sm:max-w-2xl max-h-[90vh] flex flex-col p-0 gap-0">
          <DialogHeader className="px-6 py-4 border-b shrink-0">
            <div className="flex items-center justify-between">
              <DialogTitle>Create Post</DialogTitle>
              <Button variant="ghost" size="icon-sm" onClick={handleClose}>
                <X className="h-4 w-4" />
              </Button>
            </div>
            <DialogDescription>
              Share what&apos;s on your mind with your community
            </DialogDescription>
          </DialogHeader>

          <div className="flex-1 overflow-y-auto p-6 space-y-4">
            <div className="flex items-start gap-3">
              <UserAvatar
                userId={user.id}
                avatarUrl={user.avatar_url}
                fullName={user.full_name}
                size="md"
              />
              <div className="flex-1 space-y-3">
                <Select value={visibility} onValueChange={setVisibility}>
                  <SelectTrigger className="h-7 w-auto gap-1.5 border-0 bg-muted/50 px-2.5 text-xs">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="public">
                      <span className="flex items-center gap-2 text-xs">
                        <Globe className="h-3 w-3" /> Public
                      </span>
                    </SelectItem>
                    <SelectItem value="neighborhood">
                      <span className="flex items-center gap-2 text-xs">
                        <Users className="h-3 w-3" /> Neighborhood
                      </span>
                    </SelectItem>
                    <SelectItem value="private">
                      <span className="flex items-center gap-2 text-xs">
                        <Lock className="h-3 w-3" /> Private
                      </span>
                    </SelectItem>
                  </SelectContent>
                </Select>

                <textarea
                  ref={textareaRef}
                  value={content}
                  onChange={(e) => {
                    setContent(e.target.value);
                    autoResize();
                  }}
                  placeholder="What's on your mind?"
                  className="w-full resize-none bg-transparent text-base outline-none placeholder:text-muted-foreground min-h-[160px]"
                />
              </div>
            </div>

            <ImageUpload
              files={images as any}
              setFiles={(files) => setImages(files as unknown as File[])}
              maxFiles={appConfig.upload.maxImagesPerPost}
            />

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

            <div className="flex flex-wrap gap-1.5">
              {tags.map((tag) => (
                <span
                  key={tag}
                  className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2.5 py-0.5 text-xs font-medium text-primary"
                >
                  #{tag}
                  <button
                    onClick={() => handleRemoveTag(tag)}
                    className="hover:text-destructive"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </span>
              ))}
            </div>
            <div className="relative">
              <Hash className="absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
              <input
                value={tagInput}
                onChange={(e) => setTagInput(e.target.value)}
                onKeyDown={handleAddTag}
                placeholder="Add tags (press Enter)"
                className="w-full rounded-lg border bg-muted/50 pl-8 pr-3 py-1.5 text-sm outline-none focus:border-primary focus:bg-background transition-colors"
                disabled={tags.length >= appConfig.limits.maxTags}
              />
            </div>

            <AnimatePresence>
              {showPoll && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: "auto" }}
                  exit={{ opacity: 0, height: 0 }}
                  transition={{ duration: 0.2 }}
                >
                  <PollCreator
                    question={pollQuestion}
                    onQuestionChange={setPollQuestion}
                    options={pollOptions}
                    onOptionsChange={setPollOptions}
                    isMultipleChoice={pollMultipleChoice}
                    onMultipleChoiceChange={setPollMultipleChoice}
                    isAnonymous={pollAnonymous}
                    onAnonymousChange={setPollAnonymous}
                    expiration={pollExpiration}
                    onExpirationChange={setPollExpiration}
                  />
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          <div className="flex items-center justify-between border-t px-6 py-4 shrink-0">
            <div className="flex items-center gap-1">
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="gap-1.5 text-muted-foreground"
                onClick={() =>
                  document.querySelector<HTMLElement>('[data-file-input]')?.click()
                }
              >
                <ImageIcon className="h-4 w-4" />
                <span className="hidden sm:inline">Image</span>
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
                  showPoll && "text-primary"
                )}
                onClick={() => setShowPoll(!showPoll)}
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

            <div className="flex items-center gap-3">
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
                size="sm"
                onClick={handleSubmit}
                disabled={
                  !content.trim() || createPost.isPending || isOverLimit
                }
                loading={createPost.isPending}
                className="gap-1.5"
              >
                <Send className="h-3.5 w-3.5" />
                Post
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={showCloseConfirm} onOpenChange={setShowCloseConfirm}>
        <DialogContent className="sm:max-w-sm">
          <DialogHeader>
            <DialogTitle>Discard post?</DialogTitle>
            <DialogDescription>
              You have unsaved content. Are you sure you want to discard this
              post? Your draft will be saved.
            </DialogDescription>
          </DialogHeader>
          <div className="flex justify-end gap-3">
            <Button
              variant="outline"
              onClick={() => setShowCloseConfirm(false)}
            >
              Keep editing
            </Button>
            <Button variant="destructive" onClick={handleDiscard}>
              Discard
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
}
