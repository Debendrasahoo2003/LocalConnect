"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ChevronLeft, DollarSign, MapPin } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { Label } from "@radix-ui/react-label";
import {
  Select,
  SelectTrigger,
  SelectValue,
  SelectContent,
  SelectItem,
} from "@/components/ui/select";
import { ImageUpload } from "@/components/shared/image-upload";
import { useMutation } from "@tanstack/react-query";
import { apiPost } from "@/lib/api-client";
import type { MarketplaceListing } from "@/types";

const CATEGORIES = [
  { value: "furniture", label: "Furniture" },
  { value: "electronics", label: "Electronics" },
  { value: "clothing", label: "Clothing" },
  { value: "books", label: "Books" },
  { value: "toys", label: "Toys" },
  { value: "sports", label: "Sports" },
  { value: "tools", label: "Tools" },
  { value: "garden", label: "Garden" },
  { value: "automotive", label: "Automotive" },
  { value: "free", label: "Free" },
  { value: "other", label: "Other" },
] as const;

const CONDITIONS = [
  { value: "new", label: "New" },
  { value: "like_new", label: "Like New" },
  { value: "good", label: "Good" },
  { value: "fair", label: "Fair" },
  { value: "poor", label: "Poor" },
] as const;

interface FormData {
  title: string;
  description: string;
  category: string;
  condition: string;
  price: string;
  is_negotiable: boolean;
  location: string;
}

export default function CreateListingPage() {
  const router = useRouter();
  const [files, setFiles] = useState<Array<File & { preview?: string }>>([]);
  const [form, setForm] = useState<FormData>({
    title: "",
    description: "",
    category: "",
    condition: "",
    price: "",
    is_negotiable: false,
    location: "",
  });

  const mutation = useMutation({
    mutationFn: async () => {
      const formData = new FormData();
      formData.append("title", form.title);
      formData.append("description", form.description);
      formData.append("category", form.category);
      formData.append("condition", form.condition);
      formData.append("price", form.price);
      formData.append("is_negotiable", String(form.is_negotiable));
      if (form.location) formData.append("address", form.location);
      files.forEach((f) => formData.append("images", f));
      return apiPost<{ listing: MarketplaceListing }>("/marketplace", formData, true);
    },
    onSuccess: (data) => {
      router.push(`/marketplace/${data.listing.id}`);
    },
  });

  const isFormValid = form.title && form.description && form.category && form.condition && form.price;

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <Button variant="ghost" size="sm" onClick={() => router.back()} className="gap-2">
        <ChevronLeft className="h-4 w-4" />
        Back
      </Button>

      <div>
        <h1 className="text-2xl font-bold">Create Listing</h1>
        <p className="text-sm text-muted-foreground">Sell or give away items to your neighbors</p>
      </div>

      <div className="space-y-2">
        <Label className="text-sm font-medium">Photos *</Label>
        <ImageUpload files={files} setFiles={setFiles} maxFiles={20} />
      </div>

      <div className="space-y-2">
        <Label className="text-sm font-medium">Title *</Label>
        <Input
          placeholder="What are you selling?"
          value={form.title}
          onChange={(e) => setForm({ ...form, title: e.target.value })}
          maxLength={100}
        />
      </div>

      <div className="space-y-2">
        <Label className="text-sm font-medium">Description *</Label>
        <Textarea
          placeholder="Describe your item in detail..."
          value={form.description}
          onChange={(e) => setForm({ ...form, description: e.target.value })}
          rows={5}
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="space-y-2">
          <Label className="text-sm font-medium">Category *</Label>
          <Select
            value={form.category}
            onValueChange={(v) => setForm({ ...form, category: v })}
          >
            <SelectTrigger>
              <SelectValue placeholder="Select category" />
            </SelectTrigger>
            <SelectContent>
              {CATEGORIES.map((c) => (
                <SelectItem key={c.value} value={c.value}>{c.label}</SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <Label className="text-sm font-medium">Condition *</Label>
          <Select
            value={form.condition}
            onValueChange={(v) => setForm({ ...form, condition: v })}
          >
            <SelectTrigger>
              <SelectValue placeholder="Select condition" />
            </SelectTrigger>
            <SelectContent>
              {CONDITIONS.map((c) => (
                <SelectItem key={c.value} value={c.value}>{c.label}</SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="space-y-2">
          <Label className="text-sm font-medium">Price *</Label>
          <div className="relative">
            <DollarSign className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              type="number"
              placeholder="0.00"
              value={form.price}
              onChange={(e) => setForm({ ...form, price: e.target.value })}
              className="pl-10"
              min={0}
              step="0.01"
            />
          </div>
        </div>

        <div className="flex items-end pb-2">
          <div className="flex items-center gap-2">
            <Switch
              id="negotiable"
              checked={form.is_negotiable}
              onCheckedChange={(v) => setForm({ ...form, is_negotiable: v })}
            />
            <Label htmlFor="negotiable" className="text-sm">Price negotiable</Label>
          </div>
        </div>
      </div>

      <div className="space-y-2">
        <Label className="text-sm font-medium">Location</Label>
        <div className="relative">
          <MapPin className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Enter your location"
            value={form.location}
            onChange={(e) => setForm({ ...form, location: e.target.value })}
            className="pl-10"
          />
        </div>
      </div>

      <Button
        className="w-full"
        size="lg"
        disabled={!isFormValid}
        loading={mutation.isPending}
        onClick={() => mutation.mutate()}
      >
        {form.category === "free" ? "List for Free" : "Publish Listing"}
      </Button>

      {mutation.isError && (
        <p className="text-sm text-destructive text-center">
          Failed to create listing. Please try again.
        </p>
      )}
    </div>
  );
}
