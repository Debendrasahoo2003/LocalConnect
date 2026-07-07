"use client";

import { useState } from "react";
import Image from "next/image";
import { cn, formatDate } from "@/lib/utils";
import {
  Check,
  CheckCheck,
  FileText,
  Download,
  MoreVertical,
  Copy,
  Trash2,
  Reply,
  Forward,
} from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Button } from "@/components/ui/button";
import type { Message, MessageType } from "@/types";

interface MessageBubbleProps {
  message: Message;
  isOwn: boolean;
  onReply?: (message: Message) => void;
  onDelete?: (id: string) => void;
  onForward?: (message: Message) => void;
  onCopy?: (content: string) => void;
  replyPreview?: { sender: string; content: string } | null;
  showTimestamp?: boolean;
}

export function MessageBubble({
  message,
  isOwn,
  onReply,
  onDelete,
  onForward,
  onCopy,
  replyPreview,
  showTimestamp = true,
}: MessageBubbleProps) {
  const [imageLoaded, setImageLoaded] = useState(false);

  const readIcon = () => {
    if (!isOwn) return null;
    if (message.is_read) return <CheckCheck className="h-3.5 w-3.5 text-blue-500" />;
    return <Check className="h-3.5 w-3.5 text-muted-foreground" />;
  };

  const renderContent = () => {
    switch (message.message_type as MessageType) {
      case "image":
        return (
          <div className="space-y-1">
            {message.attachments[0] && (
              <div className="relative max-w-[250px] rounded-lg overflow-hidden">
                <Image
                  src={message.attachments[0]}
                  alt="Image"
                  width={250}
                  height={200}
                  className="object-cover"
                  onLoad={() => setImageLoaded(true)}
                />
              </div>
            )}
            {message.content && (
              <p className="text-sm">{message.content}</p>
            )}
          </div>
        );
      case "file":
        return (
          <div className="flex items-center gap-2 rounded-lg bg-muted p-2">
            <FileText className="h-8 w-8 text-muted-foreground" />
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium truncate">
                {message.attachments[0]?.split("/").pop() || "File"}
              </p>
              <Button variant="ghost" size="sm" className="h-6 px-1 gap-1 text-xs">
                <Download className="h-3 w-3" />
                Download
              </Button>
            </div>
          </div>
        );
      default:
        return <p className="text-sm whitespace-pre-wrap break-words">{message.content}</p>;
    }
  };

  const contextMenu = (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button
          variant="ghost"
          size="icon-sm"
          className="opacity-0 group-hover:opacity-100 transition-opacity h-6 w-6"
        >
          <MoreVertical className="h-3.5 w-3.5" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align={isOwn ? "end" : "start"} className="w-40">
        {onCopy && (
          <DropdownMenuItem onClick={() => onCopy(message.content)}>
            <Copy className="h-4 w-4 mr-2" />
            Copy
          </DropdownMenuItem>
        )}
        {onReply && (
          <DropdownMenuItem onClick={() => onReply(message)}>
            <Reply className="h-4 w-4 mr-2" />
            Reply
          </DropdownMenuItem>
        )}
        {onForward && (
          <DropdownMenuItem onClick={() => onForward(message)}>
            <Forward className="h-4 w-4 mr-2" />
            Forward
          </DropdownMenuItem>
        )}
        {isOwn && onDelete && (
          <DropdownMenuItem onClick={() => onDelete(message.id)} className="text-destructive">
            <Trash2 className="h-4 w-4 mr-2" />
            Delete
          </DropdownMenuItem>
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  );

  return (
    <div
      className={cn(
        "group flex items-end gap-2 px-4",
        isOwn ? "flex-row-reverse" : "flex-row"
      )}
    >
      <div className={cn("max-w-[75%] space-y-1", isOwn ? "items-end" : "items-start")}>
        {replyPreview && (
          <div
            className={cn(
              "rounded-lg px-3 py-1.5 text-xs border-l-2 bg-muted/50",
              isOwn ? "border-r-2 border-l-0 text-right" : "border-l-2"
            )}
          >
            <p className="font-medium">{replyPreview.sender}</p>
            <p className="text-muted-foreground truncate">{replyPreview.content}</p>
          </div>
        )}

        <div
          className={cn(
            "relative rounded-2xl px-4 py-2 shadow-sm",
            isOwn
              ? "bg-primary text-primary-foreground rounded-br-md"
              : "bg-muted text-foreground rounded-bl-md"
          )}
        >
          {renderContent()}

          {showTimestamp && (
            <div
              className={cn(
                "flex items-center gap-1 mt-1",
                isOwn ? "justify-end" : "justify-start"
              )}
            >
              <span
                className={cn(
                  "text-[10px]",
                  isOwn ? "text-primary-foreground/70" : "text-muted-foreground"
                )}
              >
                {formatDate(message.created_at, "h:mm a")}
              </span>
              {readIcon()}
            </div>
          )}
        </div>
      </div>

      {contextMenu}
    </div>
  );
}
