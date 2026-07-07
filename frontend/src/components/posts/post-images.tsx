"use client";

import { useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Dialog,
  DialogContent,
  DialogClose,
} from "@/components/ui/dialog";
import { X, ChevronLeft, ChevronRight, ImageIcon } from "lucide-react";

interface PostImagesProps {
  images: string[];
  className?: string;
}

export function PostImages({ images, className }: PostImagesProps) {
  const [lightboxOpen, setLightboxOpen] = useState(false);
  const [lightboxIndex, setLightboxIndex] = useState(0);
  const [loadedImages, setLoadedImages] = useState<Set<number>>(new Set());
  const [failedImages, setFailedImages] = useState<Set<number>>(new Set());

  const handleImageClick = useCallback((index: number) => {
    setLightboxIndex(index);
    setLightboxOpen(true);
  }, []);

  const handlePrevImage = useCallback(() => {
    setLightboxIndex((prev) => (prev > 0 ? prev - 1 : images.length - 1));
  }, [images.length]);

  const handleNextImage = useCallback(() => {
    setLightboxIndex((prev) => (prev < images.length - 1 ? prev + 1 : 0));
  }, [images.length]);

  const handleImageLoad = useCallback((index: number) => {
    setLoadedImages((prev) => new Set(prev).add(index));
  }, []);

  const handleImageError = useCallback((index: number) => {
    setFailedImages((prev) => new Set(prev).add(index));
  }, []);

  if (!images || images.length === 0) return null;

  const renderImage = (
    src: string,
    index: number,
    className: string,
    onClick?: () => void
  ) => (
    <div
      key={index}
      className={cn("relative overflow-hidden", className)}
      onClick={onClick}
    >
      {!loadedImages.has(index) && !failedImages.has(index) && (
        <div className="absolute inset-0 flex items-center justify-center bg-muted">
          <ImageIcon className="h-8 w-8 text-muted-foreground/50" />
        </div>
      )}
      {failedImages.has(index) ? (
        <div className="flex h-full items-center justify-center bg-muted">
          <div className="text-center">
            <ImageIcon className="mx-auto h-8 w-8 text-muted-foreground/50" />
            <p className="mt-1 text-xs text-muted-foreground">Failed to load</p>
          </div>
        </div>
      ) : (
        <img
          src={src}
          alt={`Post image ${index + 1}`}
          className={cn(
            "h-full w-full object-cover transition-opacity duration-300",
            loadedImages.has(index) ? "opacity-100" : "opacity-0"
          )}
          loading="lazy"
          onLoad={() => handleImageLoad(index)}
          onError={() => handleImageError(index)}
        />
      )}
    </div>
  );

  return (
    <>
      <div className={cn("grid gap-1 rounded-xl overflow-hidden", className)}>
        {images.length === 1 && (
          <div
            className="cursor-pointer aspect-video"
            onClick={() => handleImageClick(0)}
          >
            {renderImage(images[0]!, 0, "w-full h-full")}
          </div>
        )}

        {images.length === 2 && (
          <div className="grid grid-cols-2 gap-1 aspect-video">
            {images.slice(0, 2).map((src, i) => (
              <div
                key={i}
                className="cursor-pointer"
                onClick={() => handleImageClick(i)}
              >
                {renderImage(src, i, "w-full h-full")}
              </div>
            ))}
          </div>
        )}

        {images.length === 3 && (
          <div className="grid grid-cols-2 gap-1 aspect-[4/3]">
            <div
              className="row-span-2 cursor-pointer"
              onClick={() => handleImageClick(0)}
            >
{renderImage(images[0]!, 0, "w-full h-full")}
            </div>
            {images.slice(1, 3).map((src, i) => (
              <div
                key={i + 1}
                className="cursor-pointer"
                onClick={() => handleImageClick(i + 1)}
              >
                {renderImage(src, i + 1, "w-full h-full")}
              </div>
            ))}
          </div>
        )}

        {images.length >= 4 && (
          <div className="grid grid-cols-2 gap-1 aspect-square">
            {images.slice(0, 4).map((src, i) => (
              <div
                key={i}
                className="relative cursor-pointer"
                onClick={() => handleImageClick(i)}
              >
                {renderImage(src, i, "w-full h-full")}
                {i === 3 && images.length > 4 && (
                  <div className="absolute inset-0 flex items-center justify-center bg-black/50">
                    <span className="text-xl font-bold text-white">
                      +{images.length - 4}
                    </span>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      <Dialog open={lightboxOpen} onOpenChange={setLightboxOpen}>
        <DialogContent className="max-w-5xl p-0 bg-black/95 border-0">
          <div className="relative flex items-center justify-center min-h-[50vh] max-h-[85vh]">
            <DialogClose className="absolute right-4 top-4 z-10 rounded-full bg-black/50 p-2 text-white hover:bg-black/70">
              <X className="h-5 w-5" />
            </DialogClose>

            {images.length > 1 && (
              <>
                <button
                  onClick={handlePrevImage}
                  className="absolute left-4 z-10 rounded-full bg-black/50 p-2 text-white hover:bg-black/70"
                >
                  <ChevronLeft className="h-6 w-6" />
                </button>
                <button
                  onClick={handleNextImage}
                  className="absolute right-4 z-10 rounded-full bg-black/50 p-2 text-white hover:bg-black/70"
                >
                  <ChevronRight className="h-6 w-6" />
                </button>
              </>
            )}

            <div className="flex items-center justify-center p-8 w-full h-full">
              <img
                src={images[lightboxIndex]!}
                alt={`Image ${lightboxIndex + 1}`}
                className="max-h-[75vh] max-w-full object-contain rounded-lg"
              />
            </div>

            {images.length > 1 && (
              <div className="absolute bottom-4 left-1/2 -translate-x-1/2 rounded-full bg-black/50 px-3 py-1">
                <span className="text-sm text-white">
                  {lightboxIndex + 1} / {images.length}
                </span>
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
}

export function PostImagesSkeleton() {
  return <Skeleton className="aspect-video w-full rounded-xl" />;
}
