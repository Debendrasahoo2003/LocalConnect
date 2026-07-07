export enum Role {
  USER = "user",
  ADMIN = "admin",
  MODERATOR = "moderator",
  BUSINESS_OWNER = "business_owner",
}

export enum PostType {
  GENERAL = "general",
  QUESTION = "question",
  POLL = "poll",
  EVENT = "event",
  OFFER = "offer",
  LOST_FOUND = "lost_found",
}

export enum PostStatus {
  PUBLISHED = "published",
  DRAFT = "draft",
  ARCHIVED = "archived",
  REPORTED = "reported",
  REMOVED = "removed",
}

export enum ListingCondition {
  NEW = "new",
  LIKE_NEW = "like_new",
  GOOD = "good",
  FAIR = "fair",
  POOR = "poor",
}

export enum EventType {
  COMMUNITY = "community",
  SOCIAL = "social",
  EDUCATIONAL = "educational",
  SPORTS = "sports",
  FOOD = "food",
  CHARITY = "charity",
  OTHER = "other",
}

export enum ReportCategory {
  SPAM = "spam",
  HARASSMENT = "harassment",
  INAPPROPRIATE = "inappropriate",
  MISLEADING = "misleading",
  VIOLENCE = "violence",
  ILLEGAL = "illegal",
  OTHER = "other",
}

export enum ReportTargetType {
  POST = "post",
  COMMENT = "comment",
  USER = "user",
  LISTING = "listing",
  BUSINESS = "business",
  EVENT = "event",
  MESSAGE = "message",
}

export enum NotificationType {
  POST_LIKE = "post_like",
  POST_COMMENT = "post_comment",
  COMMENT_REPLY = "comment_reply",
  FRIEND_REQUEST = "friend_request",
  FRIEND_ACCEPT = "friend_accept",
  MESSAGE = "message",
  EVENT_INVITE = "event_invite",
  EVENT_REMINDER = "event_reminder",
  NEIGHBORHOOD_INVITE = "neighborhood_invite",
  SYSTEM = "system",
  BUSINESS_VERIFIED = "business_verified",
  LISTING_SOLD = "listing_sold",
  SAFETY_ALERT = "safety_alert",
}

export enum MessageType {
  TEXT = "text",
  IMAGE = "image",
  FILE = "file",
  LOCATION = "location",
}

// Auth
export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  avatar_url: string | null;
  cover_url: string | null;
  bio: string | null;
  phone: string | null;
  address: string | null;
  role: Role;
  is_verified: boolean;
  is_active: boolean;
  neighborhood_id: string | null;
  neighborhood_name: string | null;
  interests: string[];
  social_links: Record<string, string> | null;
  created_at: string;
  updated_at: string;
}

export interface UserPublic {
  id: string;
  first_name: string;
  last_name: string;
  full_name: string;
  avatar_url: string | null;
  bio: string | null;
  role: Role;
  is_verified: boolean;
  neighborhood_name: string | null;
  created_at: string;
}

export interface UserResponse {
  user: User;
  tokens?: AuthTokens;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  expires_in: number;
  token_type: string;
}

export interface LoginRequest {
  email: string;
  password: string;
  remember_me?: boolean;
}

export interface SignupRequest {
  first_name: string;
  last_name: string;
  email: string;
  password: string;
  agree_to_terms: boolean;
}

// Posts
export interface Post {
  id: string;
  author: UserPublic;
  content: string;
  type: PostType;
  status: PostStatus;
  images: string[];
  tags: string[];
  neighborhood_id: string | null;
  is_anonymous: boolean;
  is_pinned: boolean;
  is_edited: boolean;
  poll: Poll | null;
  reaction_counts: ReactionCount;
  user_reaction: string | null;
  comment_count: number;
  share_count: number;
  bookmark_count: number;
  created_at: string;
  updated_at: string;
}

export interface PostResponse {
  post: Post;
}

export interface PostListResponse {
  posts: Post[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface PostCreate {
  content: string;
  type: PostType;
  images?: File[];
  neighborhood_id?: string;
  poll_options?: string[];
  is_anonymous?: boolean;
  tags?: string[];
}

// Comments
export interface Comment {
  id: string;
  author: UserPublic;
  post_id: string;
  content: string;
  parent_id: string | null;
  images: string[];
  is_edited: boolean;
  is_deleted: boolean;
  reaction_counts: ReactionCount;
  user_reaction: string | null;
  reply_count: number;
  created_at: string;
  updated_at: string;
  replies?: Comment[];
}

export interface CommentResponse {
  comment: Comment;
}

// Reactions
export interface Reaction {
  id: string;
  user_id: string;
  target_id: string;
  target_type: string;
  reaction_type: string;
  created_at: string;
}

export interface ReactionCount {
  like: number;
  love: number;
  laugh: number;
  surprised: number;
  sad: number;
  angry: number;
  [key: string]: number;
}

// Neighborhood
export interface Neighborhood {
  id: string;
  name: string;
  description: string;
  location: {
    address: string;
    city: string;
    state: string;
    zip_code: string;
    latitude: number;
    longitude: number;
  };
  cover_image: string | null;
  member_count: number;
  post_count: number;
  rules: string[];
  categories: string[];
  is_verified: boolean;
  is_joinable: boolean;
  created_by: string;
  created_at: string;
  updated_at: string;
}

export interface NeighborhoodResponse {
  neighborhood: Neighborhood;
  is_member: boolean;
  member_count: number;
}

// Marketplace
export interface MarketplaceListing {
  id: string;
  seller: UserPublic;
  title: string;
  description: string;
  price: number;
  currency: string;
  category: string;
  condition: ListingCondition;
  images: string[];
  neighborhood_id: string | null;
  is_free: boolean;
  is_negotiable: boolean;
  is_sold: boolean;
  tags: string[];
  view_count: number;
  bookmark_count: number;
  created_at: string;
  updated_at: string;
}

export interface MarketplaceListingResponse {
  listing: MarketplaceListing;
}

// Business
export interface Business {
  id: string;
  owner: UserPublic;
  name: string;
  description: string;
  category: string;
  address: string;
  phone: string | null;
  website: string | null;
  email: string | null;
  hours_of_operation: Record<string, string> | null;
  images: string[];
  tags: string[];
  rating: number;
  review_count: number;
  is_verified: boolean;
  is_open: boolean;
  latitude: number | null;
  longitude: number | null;
  created_at: string;
  updated_at: string;
}

export interface BusinessResponse {
  business: Business;
}

// Events
export interface LocalEvent {
  id: string;
  organizer: UserPublic;
  title: string;
  description: string;
  event_type: EventType;
  start_date: string;
  end_date: string;
  location: {
    name: string;
    address: string;
    latitude: number;
    longitude: number;
  };
  cover_image: string | null;
  max_attendees: number | null;
  attendee_count: number;
  is_private: boolean;
  is_free: boolean;
  ticket_price: number | null;
  tags: string[];
  status: string;
  created_at: string;
  updated_at: string;
}

export interface EventResponse {
  event: LocalEvent;
}

// Safety
export interface SafetyAlert {
  id: string;
  author: UserPublic;
  title: string;
  description: string;
  alert_type: string;
  severity: string;
  location: {
    address: string;
    latitude: number;
    longitude: number;
  };
  neighborhood_id: string | null;
  images: string[];
  status: string;
  confirmed_count: number;
  created_at: string;
  updated_at: string;
}

export interface SafetyAlertResponse {
  alert: SafetyAlert;
}

// Messages
export interface Message {
  id: string;
  sender: UserPublic;
  receiver_id: string | null;
  group_id: string | null;
  content: string;
  message_type: MessageType;
  attachments: string[];
  is_read: boolean;
  is_deleted: boolean;
  created_at: string;
  updated_at: string;
}

export interface MessageResponse {
  message: Message;
}

export interface ChatGroup {
  id: string;
  name: string;
  avatar_url: string | null;
  members: UserPublic[];
  last_message: Message | null;
  unread_count: number;
  is_group: boolean;
  created_at: string;
  updated_at: string;
}

export interface ChatGroupResponse {
  group: ChatGroup;
}

// Notifications
export interface Notification {
  id: string;
  user_id: string;
  type: NotificationType;
  title: string;
  body: string;
  data: Record<string, unknown> | null;
  is_read: boolean;
  created_at: string;
}

export interface NotificationResponse {
  notification: Notification;
}

export interface NotificationPreferences {
  email_notifications: boolean;
  push_notifications: boolean;
  sms_notifications: boolean;
  post_likes: boolean;
  post_comments: boolean;
  comment_replies: boolean;
  messages: boolean;
  event_invites: boolean;
  neighborhood_updates: boolean;
  safety_alerts: boolean;
  marketing_emails: boolean;
}

// Reports
export interface Report {
  id: string;
  reporter_id: string;
  target_type: ReportTargetType;
  target_id: string;
  reason: string;
  category: ReportCategory;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface ReportCreate {
  target_type: ReportTargetType;
  target_id: string;
  reason: string;
  category: ReportCategory;
}

// Reviews
export interface Review {
  id: string;
  author: UserPublic;
  target_id: string;
  target_type: string;
  rating: number;
  title: string | null;
  content: string;
  images: string[];
  is_edited: boolean;
  created_at: string;
  updated_at: string;
}

export interface ReviewResponse {
  review: Review;
}

// Categories
export interface Category {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  icon: string | null;
  parent_id: string | null;
  children?: Category[];
}

// Polls
export interface Poll {
  id: string;
  question: string;
  options: PollOption[];
  total_votes: number;
  is_multiple_choice: boolean;
  expires_at: string | null;
  user_votes: string[];
  created_at: string;
}

export interface PollOption {
  id: string;
  text: string;
  vote_count: number;
  percentage: number;
}

export interface PollResults {
  total_votes: number;
  options: PollOption[];
}

// Generic
export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface APIResponse<T> {
  success: boolean;
  message?: string;
  data: T;
  error?: string;
}

export interface SortParams {
  sort_by?: string;
  sort_order?: "asc" | "desc";
}

export interface FilterParams {
  search?: string;
  category?: string;
  neighborhood_id?: string;
  status?: string;
  type?: string;
  tags?: string[];
  date_from?: string;
  date_to?: string;
  price_min?: number;
  price_max?: number;
  rating_min?: number;
  radius?: number;
  latitude?: number;
  longitude?: number;
}
