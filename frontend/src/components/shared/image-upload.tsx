"use client";

import { useState, useCallback, useEffect } from "react";
import { useDropzone } from "react-dropzone";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import {
  Upload,
  X,
  Image as ImageIcon,
  Loader2,
  AlertCircle,
} from "lucide-react";

interface ImageFile extends File {
  preview?: string;
  progress?: number;
  error?: string;
}

interface ImageUploadProps {
  files: ImageFile[];
  setFiles: (files: ImageFile[]) => void;
  maxFiles?: number;
  maxSize?: number;
  acceptedTypes?: string[];
  className?: string;
  disabled?: boolean;
}

const DEFAULT_MAX_FILES = 10;
const DEFAULT_MAX_SIZE = 10 * 1024 * 1024;
const DEFAULT_ACCEPTED_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"];

export function ImageUpload({
  files,
  setFiles,
  maxFiles = DEFAULT_MAX_FILES,
  maxSize = DEFAULT_MAX_SIZE,
  acceptedTypes = DEFAULT_ACCEPTED_TYPES,
  className,
  disabled = false,
}: ImageUploadProps) {
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(
    <T extends File>(acceptedFiles: T[], rejectedFiles: import("react-dropzone").FileRejection[]) => {
      setError(null);

      if (rejectedFiles.length > 0) {
        const rejectedError = rejectedFiles[0]?.errors[0]?.message || "File upload failed";
        setError(rejectedError);
        return;
      }

      const remainingSlots = maxFiles - files.length;
      if (acceptedFiles.length > remainingSlots) {
        setError(`You can only upload ${remainingSlots} more file(s)`);
        return;
      }

      const newFiles = acceptedFiles.map((file) =>
        Object.assign(file, {
          preview: URL.createObjectURL(file),
          progress: 0,
        })
      ) as ImageFile[];

      setFiles([...files, ...newFiles]);
    },
    [files, maxFiles, setFiles]
  );

  const removeFile = useCallback(
    (index: number) => {
      const fileToRemove = files[index];
      if (fileToRemove?.preview) {
        URL.revokeObjectURL(fileToRemove.preview);
      }
      setFiles(files.filter((_, i) => i !== index));
      setError(null);
    },
    [files, setFiles]
  );

  useEffect(() => {
    return () => {
      files.forEach((file) => {
        if (file.preview) URL.revokeObjectURL(file.preview);
      });
    };
  }, [files]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: acceptedTypes.reduce(
      (acc, type) => ({ ...acc, [type]: [] }),
      {}
    ),
    maxSize,
    maxFiles,
    disabled: disabled || files.length >= maxFiles,
    multiple: true,
  });

  return (
    <div className={cn("space-y-4", className)}>
      <div
        {...getRootProps()}
        className={cn(
          "relative flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-6 transition-colors hover:bg-muted/50",
          isDragActive && "border-primary bg-primary/5",
          (disabled || files.length >= maxFiles) && "cursor-not-allowed opacity-50",
          error && "border-destructive"
        )}
      >
        <input {...getInputProps()} />
        <div className="flex flex-col items-center gap-2 text-center">
          {isDragActive ? (
            <Upload className="h-8 w-8 text-primary" />
          ) : (
            <ImageIcon className="h-8 w-8 text-muted-foreground" />
          )}
          <div className="text-sm">
            {isDragActive ? (
              <p className="text-primary">Drop files here</p>
            ) : (
              <>
                <p className="font-medium">
                  Drag & drop images here, or click to browse
                </p>
                <p className="mt-1 text-xs text-muted-foreground">
                  PNG, JPG, WEBP or GIF up to {Math.round(maxSize / 1024 / 1024)}MB
                  {maxFiles > 1 && ` (max ${maxFiles} files)`}
                </p>
              </>
            )}
          </div>
        </div>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-md bg-destructive/10 p-3 text-sm text-destructive">
          <AlertCircle className="h-4 w-4 shrink-0" />
          {error}
        </div>
      )}

      {files.length > 0 && (
        <div className="grid grid-cols-3 gap-3 sm:grid-cols-4 md:grid-cols-5">
          {files.map((file, index) => (
            <div
              key={`${file.name}-${index}`}
              className="group relative aspect-square overflow-hidden rounded-lg border bg-muted"
            >
              <img
                src={file.preview || URL.createObjectURL(file)}
                alt={file.name}
                className="h-full w-full object-cover"
              />
              {file.progress !== undefined && file.progress > 0 && file.progress < 100 && (
                <div className="absolute inset-0 flex items-center justify-center bg-black/50">
                  <div className="flex flex-col items-center gap-2">
                    <Loader2 className="h-6 w-6 animate-spin text-white" />
                    <span className="text-xs text-white">{file.progress}%</span>
                  </div>
                </div>
              )}
              <button
                type="button"
                onClick={() => removeFile(index)}
                className="absolute right-1 top-1 flex h-6 w-6 items-center justify-center rounded-full bg-black/50 text-white opacity-0 transition-opacity hover:bg-black/70 group-hover:opacity-100"
              >
                <X className="h-3 w-3" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
