"use client";

import { useState, useCallback } from "react";
import { motion, Reorder } from "framer-motion";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Switch } from "@/components/ui/switch";
import { Label } from "@radix-ui/react-label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { appConfig } from "@/config";
import {
  Plus,
  X,
  GripVertical,
  BarChart3,
  HelpCircle,
} from "lucide-react";

interface PollCreatorProps {
  question: string;
  onQuestionChange: (question: string) => void;
  options: string[];
  onOptionsChange: (options: string[]) => void;
  isMultipleChoice: boolean;
  onMultipleChoiceChange: (value: boolean) => void;
  isAnonymous: boolean;
  onAnonymousChange: (value: boolean) => void;
  expiration: string;
  onExpirationChange: (expiration: string) => void;
  className?: string;
}

export function PollCreator({
  question,
  onQuestionChange,
  options,
  onOptionsChange,
  isMultipleChoice,
  onMultipleChoiceChange,
  isAnonymous,
  onAnonymousChange,
  expiration,
  onExpirationChange,
  className,
}: PollCreatorProps) {
  const handleAddOption = useCallback(() => {
    if (options.length < appConfig.limits.maxPollOptions) {
      onOptionsChange([...options, ""]);
    }
  }, [options, onOptionsChange]);

  const handleRemoveOption = useCallback(
    (index: number) => {
      if (options.length > appConfig.limits.minPollOptions) {
        const newOptions = options.filter((_, i) => i !== index);
        onOptionsChange(newOptions);
      }
    },
    [options, onOptionsChange]
  );

  const handleOptionChange = useCallback(
    (index: number, value: string) => {
      const newOptions = [...options];
      newOptions[index] = value;
      onOptionsChange(newOptions);
    },
    [options, onOptionsChange]
  );

  const canAddOption = options.length < appConfig.limits.maxPollOptions;
  const canRemoveOption = options.length > appConfig.limits.minPollOptions;
  const filledOptions = options.filter((o) => o.trim()).length;
  const isValid = question.trim() && filledOptions >= 2;

  return (
    <div
      className={cn(
        "rounded-xl border bg-muted/30 p-4 space-y-4",
        className
      )}
    >
      <div className="flex items-center gap-2">
        <BarChart3 className="h-4 w-4 text-primary" />
        <span className="text-sm font-medium">Create Poll</span>
      </div>

      <div className="space-y-2">
        <Label htmlFor="poll-question" className="text-xs font-medium text-muted-foreground">
          Question
        </Label>
        <Input
          id="poll-question"
          value={question}
          onChange={(e) => onQuestionChange(e.target.value)}
          placeholder="Ask a question..."
          className="text-sm"
          maxLength={200}
        />
      </div>

      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <Label className="text-xs font-medium text-muted-foreground">
            Options
            <span className="ml-1 font-normal">
              ({options.length}/{appConfig.limits.maxPollOptions})
            </span>
          </Label>
          {!canAddOption && (
            <span className="text-[10px] text-muted-foreground">
              Maximum options reached
            </span>
          )}
        </div>

        <Reorder.Group
          axis="y"
          values={options}
          onReorder={onOptionsChange}
          className="space-y-2"
        >
          {options.map((option, index) => (
            <Reorder.Item
              key={`poll-option-${index}`}
              value={option}
              className="flex items-center gap-2"
            >
              <div className="cursor-grab active:cursor-grabbing text-muted-foreground hover:text-foreground">
                <GripVertical className="h-4 w-4" />
              </div>
              <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-xs text-muted-foreground">
                {String.fromCharCode(65 + index)}
              </div>
              <Input
                value={option}
                onChange={(e) => handleOptionChange(index, e.target.value)}
                placeholder={`Option ${index + 1}`}
                className="flex-1 text-sm h-8"
                maxLength={100}
              />
              <Button
                type="button"
                variant="ghost"
                size="icon-sm"
                disabled={!canRemoveOption}
                onClick={() => handleRemoveOption(index)}
                className="text-muted-foreground hover:text-destructive shrink-0"
              >
                <X className="h-3.5 w-3.5" />
              </Button>
            </Reorder.Item>
          ))}
        </Reorder.Group>

        {canAddOption && (
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={handleAddOption}
            className="w-full gap-1.5 text-muted-foreground"
          >
            <Plus className="h-3.5 w-3.5" />
            Add option
          </Button>
        )}
      </div>

      <div className="space-y-3 border-t pt-3">
        <div className="flex items-center justify-between">
          <div className="space-y-0.5">
            <Label
              htmlFor="poll-multiple"
              className="text-sm cursor-pointer"
            >
              Multiple choice
            </Label>
            <p className="text-xs text-muted-foreground">
              Allow voters to select multiple options
            </p>
          </div>
          <Switch
            id="poll-multiple"
            checked={isMultipleChoice}
            onCheckedChange={onMultipleChoiceChange}
          />
        </div>

        <div className="flex items-center justify-between">
          <div className="space-y-0.5">
            <Label
              htmlFor="poll-anonymous"
              className="text-sm cursor-pointer"
            >
              Anonymous voting
            </Label>
            <p className="text-xs text-muted-foreground">
              Hide voters&apos; identities
            </p>
          </div>
          <Switch
            id="poll-anonymous"
            checked={isAnonymous}
            onCheckedChange={onAnonymousChange}
          />
        </div>

        <div className="space-y-1.5">
          <Label
            htmlFor="poll-expiration"
            className="text-xs font-medium text-muted-foreground"
          >
            Poll duration
          </Label>
          <Select value={expiration} onValueChange={onExpirationChange}>
            <SelectTrigger id="poll-expiration" className="w-full h-8 text-sm">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="1">1 hour</SelectItem>
              <SelectItem value="6">6 hours</SelectItem>
              <SelectItem value="12">12 hours</SelectItem>
              <SelectItem value="24">24 hours</SelectItem>
              <SelectItem value="48">2 days</SelectItem>
              <SelectItem value="72">3 days</SelectItem>
              <SelectItem value="168">7 days</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>
    </div>
  );
}
