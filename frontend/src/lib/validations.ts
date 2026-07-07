import { z } from "zod";

export const passwordSchema = z
  .string()
  .min(8, "Password must be at least 8 characters")
  .max(128, "Password must be less than 128 characters")
  .regex(/[A-Z]/, "Password must contain at least one uppercase letter")
  .regex(/[a-z]/, "Password must contain at least one lowercase letter")
  .regex(/[0-9]/, "Password must contain at least one number");

export const emailSchema = z
  .string()
  .email("Please enter a valid email address")
  .min(1, "Email is required");

export const loginSchema = z.object({
  email: emailSchema,
  password: z.string().min(1, "Password is required"),
  rememberMe: z.boolean().optional().default(false),
});

export const signupSchema = z
  .object({
    firstName: z
      .string()
      .min(2, "First name must be at least 2 characters")
      .max(50, "First name must be less than 50 characters"),
    lastName: z
      .string()
      .min(2, "Last name must be at least 2 characters")
      .max(50, "Last name must be less than 50 characters"),
    email: emailSchema,
    password: passwordSchema,
    confirmPassword: z.string(),
    agreeToTerms: z.literal(true, {
      errorMap: () => ({ message: "You must agree to the terms of service" }),
    }),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: "Passwords do not match",
    path: ["confirmPassword"],
  });

export const forgotPasswordSchema = z.object({
  email: emailSchema,
});

export const resetPasswordSchema = z
  .object({
    token: z.string().min(1, "Reset token is required"),
    password: passwordSchema,
    confirmPassword: z.string(),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: "Passwords do not match",
    path: ["confirmPassword"],
  });

export const createPostSchema = z.object({
  content: z
    .string()
    .min(1, "Post content is required")
    .max(5000, "Post content must be less than 5000 characters"),
  type: z.enum(["general", "question", "poll", "event", "offer", "lost_found"]).optional().default("general"),
  images: z.array(z.instanceof(File)).max(10, "Maximum 10 images allowed").optional().default([]),
  neighborhood_id: z.string().uuid().optional(),
  poll_options: z
    .array(z.string().min(1, "Poll option is required").max(200))
    .min(2, "At least 2 poll options are required")
    .max(10, "Maximum 10 poll options allowed")
    .optional(),
  is_anonymous: z.boolean().optional().default(false),
  tags: z.array(z.string()).max(10).optional().default([]),
});

export const createCommentSchema = z.object({
  content: z
    .string()
    .min(1, "Comment is required")
    .max(2000, "Comment must be less than 2000 characters"),
  parent_id: z.string().uuid().optional(),
  images: z.array(z.instanceof(File)).max(5, "Maximum 5 images allowed").optional().default([]),
});

export const createNeighborhoodSchema = z.object({
  name: z
    .string()
    .min(3, "Neighborhood name must be at least 3 characters")
    .max(100, "Neighborhood name must be less than 100 characters"),
  description: z
    .string()
    .min(10, "Description must be at least 10 characters")
    .max(1000, "Description must be less than 1000 characters"),
  location: z.object({
    address: z.string().min(1, "Address is required"),
    city: z.string().min(1, "City is required"),
    state: z.string().min(1, "State is required"),
    zip_code: z.string().min(5, "Valid zip code is required"),
    latitude: z.number().min(-90).max(90),
    longitude: z.number().min(-180).max(180),
  }),
  cover_image: z.instanceof(File).optional(),
  rules: z.array(z.string()).max(20).optional().default([]),
  categories: z.array(z.string()).max(10).optional().default([]),
});

export const createListingSchema = z.object({
  title: z
    .string()
    .min(3, "Title must be at least 3 characters")
    .max(200, "Title must be less than 200 characters"),
  description: z
    .string()
    .min(10, "Description must be at least 10 characters")
    .max(5000, "Description must be less than 5000 characters"),
  price: z.number().min(0, "Price must be non-negative"),
  currency: z.enum(["USD", "EUR", "GBP"]).optional().default("USD"),
  category: z.string().min(1, "Category is required"),
  condition: z.enum(["new", "like_new", "good", "fair", "poor"]).optional().default("good"),
  images: z.array(z.instanceof(File)).max(20, "Maximum 20 images allowed").optional().default([]),
  neighborhood_id: z.string().uuid().optional(),
  is_free: z.boolean().optional().default(false),
  is_negotiable: z.boolean().optional().default(false),
  tags: z.array(z.string()).max(10).optional().default([]),
});

export const createBusinessSchema = z.object({
  name: z
    .string()
    .min(2, "Business name must be at least 2 characters")
    .max(200, "Business name must be less than 200 characters"),
  description: z
    .string()
    .min(10, "Description must be at least 10 characters")
    .max(5000, "Description must be less than 5000 characters"),
  category: z.string().min(1, "Category is required"),
  address: z.string().min(1, "Address is required"),
  phone: z.string().optional(),
  website: z.string().url("Invalid URL").optional().or(z.literal("")),
  email: emailSchema.optional().or(z.literal("")),
  hours_of_operation: z.record(z.string(), z.string()).optional(),
  images: z.array(z.instanceof(File)).max(10).optional().default([]),
  tags: z.array(z.string()).max(10).optional().default([]),
  latitude: z.number().min(-90).max(90).optional(),
  longitude: z.number().min(-180).max(180).optional(),
});

export const createEventSchema = z.object({
  title: z
    .string()
    .min(3, "Title must be at least 3 characters")
    .max(200, "Title must be less than 200 characters"),
  description: z
    .string()
    .min(10, "Description must be at least 10 characters")
    .max(5000, "Description must be less than 5000 characters"),
  event_type: z.enum([
    "community",
    "social",
    "educational",
    "sports",
    "food",
    "charity",
    "other",
  ]),
  start_date: z.string().datetime("Invalid start date"),
  end_date: z.string().datetime("Invalid end date"),
  location: z.object({
    name: z.string().min(1, "Location name is required"),
    address: z.string().min(1, "Address is required"),
    latitude: z.number().min(-90).max(90),
    longitude: z.number().min(-180).max(180),
  }),
  cover_image: z.instanceof(File).optional(),
  max_attendees: z.number().int().positive().optional(),
  is_private: z.boolean().optional().default(false),
  is_free: z.boolean().optional().default(true),
  ticket_price: z.number().min(0).optional(),
  tags: z.array(z.string()).max(10).optional().default([]),
});

export const reportSchema = z.object({
  target_type: z.enum(["post", "comment", "user", "listing", "business", "event", "message"]),
  target_id: z.string().uuid("Invalid target ID"),
  reason: z
    .string()
    .min(10, "Please provide more details about the issue")
    .max(1000, "Report reason must be less than 1000 characters"),
  category: z.enum([
    "spam",
    "harassment",
    "inappropriate",
    "misleading",
    "violence",
    "illegal",
    "other",
  ]),
});

export const reviewSchema = z.object({
  rating: z.number().int().min(1, "Rating must be at least 1").max(5, "Rating must be at most 5"),
  title: z.string().min(3, "Title must be at least 3 characters").max(200).optional(),
  content: z
    .string()
    .min(10, "Review must be at least 10 characters")
    .max(2000, "Review must be less than 2000 characters"),
  images: z.array(z.instanceof(File)).max(5).optional().default([]),
});

export const profileUpdateSchema = z.object({
  firstName: z
    .string()
    .min(2, "First name must be at least 2 characters")
    .max(50)
    .optional(),
  lastName: z
    .string()
    .min(2, "Last name must be at least 2 characters")
    .max(50)
    .optional(),
  bio: z.string().max(500, "Bio must be less than 500 characters").optional(),
  avatar: z.instanceof(File).optional(),
  cover_photo: z.instanceof(File).optional(),
  phone: z.string().optional(),
  address: z.string().optional(),
  neighborhood_id: z.string().uuid().optional(),
  interests: z.array(z.string()).max(20).optional(),
  social_links: z
    .object({
      facebook: z.string().url().optional().or(z.literal("")),
      twitter: z.string().url().optional().or(z.literal("")),
      instagram: z.string().url().optional().or(z.literal("")),
      linkedin: z.string().url().optional().or(z.literal("")),
    })
    .optional(),
});

export const changePasswordSchema = z
  .object({
    currentPassword: z.string().min(1, "Current password is required"),
    newPassword: passwordSchema,
    confirmNewPassword: z.string(),
  })
  .refine((data) => data.newPassword === data.confirmNewPassword, {
    message: "Passwords do not match",
    path: ["confirmNewPassword"],
  });

export const messageSchema = z.object({
  content: z
    .string()
    .min(1, "Message cannot be empty")
    .max(5000, "Message must be less than 5000 characters"),
  receiver_id: z.string().uuid().optional(),
  group_id: z.string().uuid().optional(),
  message_type: z.enum(["text", "image", "file", "location"]).optional().default("text"),
  attachments: z.array(z.instanceof(File)).max(10).optional().default([]),
});

export const searchSchema = z.object({
  query: z.string().min(1, "Search query is required").max(500),
  type: z
    .enum(["all", "posts", "users", "businesses", "listings", "events", "neighborhoods"])
    .optional()
    .default("all"),
  neighborhood_id: z.string().uuid().optional(),
  category: z.string().optional(),
  radius: z.number().min(1).max(100).optional(),
  sort: z.enum(["relevance", "recent", "popular"]).optional().default("relevance"),
});

export type LoginFormData = z.infer<typeof loginSchema>;
export type SignupFormData = z.infer<typeof signupSchema>;
export type ForgotPasswordFormData = z.infer<typeof forgotPasswordSchema>;
export type ResetPasswordFormData = z.infer<typeof resetPasswordSchema>;
export type CreatePostFormData = z.infer<typeof createPostSchema>;
export type CreateCommentFormData = z.infer<typeof createCommentSchema>;
export type CreateNeighborhoodFormData = z.infer<typeof createNeighborhoodSchema>;
export type CreateListingFormData = z.infer<typeof createListingSchema>;
export type CreateBusinessFormData = z.infer<typeof createBusinessSchema>;
export type CreateEventFormData = z.infer<typeof createEventSchema>;
export type ReportFormData = z.infer<typeof reportSchema>;
export type ReviewFormData = z.infer<typeof reviewSchema>;
export type ProfileUpdateFormData = z.infer<typeof profileUpdateSchema>;
export type ChangePasswordFormData = z.infer<typeof changePasswordSchema>;
export type MessageFormData = z.infer<typeof messageSchema>;
export type SearchFormData = z.infer<typeof searchSchema>;
