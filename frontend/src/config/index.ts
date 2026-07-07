export const siteConfig = {
  name: "LocalConnect",
  description: "Connect with your neighborhood. Share, discover, and engage with your local community.",
  url: process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000",
  ogImage: `${process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000"}/og.png`,
  author: "LocalConnect Team",
  keywords: [
    "neighborhood",
    "community",
    "local",
    "social network",
    "local business",
    "events",
    "marketplace",
  ],
};

export const routes = {
  home: "/",
  feed: "/feed",
  explore: "/explore",

  // Auth
  login: "/auth/login",
  signup: "/auth/signup",
  forgotPassword: "/auth/forgot-password",
  resetPassword: "/auth/reset-password",
  verifyEmail: "/auth/verify-email",
  logout: "/auth/logout",

  // Profile
  profile: (userId: string) => `/profile/${userId}`,
  profileEdit: "/profile/edit",
  profileSettings: "/profile/settings",

  // Neighborhood
  neighborhoods: "/neighborhoods",
  neighborhood: (id: string) => `/neighborhoods/${id}`,
  createNeighborhood: "/neighborhoods/create",

  // Marketplace
  marketplace: "/marketplace",
  listing: (id: string) => `/marketplace/${id}`,
  createListing: "/marketplace/create",
  myListings: "/marketplace/my-listings",

  // Businesses
  businesses: "/businesses",
  business: (id: string) => `/businesses/${id}`,
  createBusiness: "/businesses/create",
  myBusinesses: "/businesses/my-businesses",

  // Events
  events: "/events",
  event: (id: string) => `/events/${id}`,
  createEvent: "/events/create",
  myEvents: "/events/my-events",

  // Safety
  safety: "/safety",
  safetyAlert: (id: string) => `/safety/${id}`,
  createSafetyAlert: "/safety/create",

  // Messages
  messages: "/messages",
  messageChat: (id: string) => `/messages/${id}`,

  // Notifications
  notifications: "/notifications",
  notificationSettings: "/notifications/settings",

  // Search
  search: "/search",

  // Admin
  admin: "/admin",
  adminUsers: "/admin/users",
  adminReports: "/admin/reports",
  adminNeighborhoods: "/admin/neighborhoods",

  // Settings
  settings: "/settings",
  settingsAccount: "/settings/account",
  settingsPrivacy: "/settings/privacy",
  settingsNotifications: "/settings/notifications",
  settingsAppearance: "/settings/appearance",

  // Static
  about: "/about",
  privacy: "/privacy",
  terms: "/terms",
  help: "/help",
  contact: "/contact",
} as const;

export const apiRoutes = {
  // Auth
  auth: {
    login: "/auth/login",
    signup: "/auth/signup",
    logout: "/auth/logout",
    refresh: "/auth/refresh",
    verifyEmail: "/auth/verify-email",
    forgotPassword: "/auth/forgot-password",
    resetPassword: "/auth/reset-password",
    googleLogin: "/auth/google",
    me: "/auth/me",
    updateProfile: "/auth/profile",
    changePassword: "/auth/change-password",
    deleteAccount: "/auth/delete-account",
  },

  // Posts
  posts: {
    list: "/posts",
    create: "/posts",
    detail: (id: string) => `/posts/${id}`,
    update: (id: string) => `/posts/${id}`,
    delete: (id: string) => `/posts/${id}`,
    feed: "/posts/feed",
    trending: "/posts/trending",
    nearby: "/posts/nearby",
    bookmarks: "/posts/bookmarks",
    bookmark: (id: string) => `/posts/${id}/bookmark`,
    share: (id: string) => `/posts/${id}/share`,
    reactions: (id: string) => `/posts/${id}/reactions`,
    react: (id: string) => `/posts/${id}/react`,
  },

  // Comments
  comments: {
    list: (postId: string) => `/posts/${postId}/comments`,
    create: (postId: string) => `/posts/${postId}/comments`,
    update: (postId: string, commentId: string) =>
      `/posts/${postId}/comments/${commentId}`,
    delete: (postId: string, commentId: string) =>
      `/posts/${postId}/comments/${commentId}`,
    react: (postId: string, commentId: string) =>
      `/posts/${postId}/comments/${commentId}/react`,
  },

  // Neighborhoods
  neighborhoods: {
    list: "/neighborhoods",
    create: "/neighborhoods",
    detail: (id: string) => `/neighborhoods/${id}`,
    update: (id: string) => `/neighborhoods/${id}`,
    delete: (id: string) => `/neighborhoods/${id}`,
    join: (id: string) => `/neighborhoods/${id}/join`,
    leave: (id: string) => `/neighborhoods/${id}/leave`,
    members: (id: string) => `/neighborhoods/${id}/members`,
    posts: (id: string) => `/neighborhoods/${id}/posts`,
  },

  // Marketplace
  marketplace: {
    list: "/marketplace",
    create: "/marketplace",
    detail: (id: string) => `/marketplace/${id}`,
    update: (id: string) => `/marketplace/${id}`,
    delete: (id: string) => `/marketplace/${id}`,
    myListings: "/marketplace/my-listings",
    categories: "/marketplace/categories",
    bookmarks: "/marketplace/bookmarks",
    bookmark: (id: string) => `/marketplace/${id}/bookmark`,
    markSold: (id: string) => `/marketplace/${id}/mark-sold`,
  },

  // Businesses
  businesses: {
    list: "/businesses",
    create: "/businesses",
    detail: (id: string) => `/businesses/${id}`,
    update: (id: string) => `/businesses/${id}`,
    delete: (id: string) => `/businesses/${id}`,
    myBusinesses: "/businesses/my-businesses",
    categories: "/businesses/categories",
    reviews: (id: string) => `/businesses/${id}/reviews`,
  },

  // Events
  events: {
    list: "/events",
    create: "/events",
    detail: (id: string) => `/events/${id}`,
    update: (id: string) => `/events/${id}`,
    delete: (id: string) => `/events/${id}`,
    myEvents: "/events/my-events",
    attend: (id: string) => `/events/${id}/attend`,
    unattend: (id: string) => `/events/${id}/unattend`,
    attendees: (id: string) => `/events/${id}/attendees`,
  },

  // Safety
  safety: {
    list: "/safety-alerts",
    create: "/safety-alerts",
    detail: (id: string) => `/safety-alerts/${id}`,
    update: (id: string) => `/safety-alerts/${id}`,
    confirm: (id: string) => `/safety-alerts/${id}/confirm`,
  },

  // Messages
  messages: {
    list: "/messages",
    send: "/messages",
    chat: (id: string) => `/messages/${id}`,
    markRead: (id: string) => `/messages/${id}/read`,
    groups: "/messages/groups",
    createGroup: "/messages/groups",
  },

  // Notifications
  notifications: {
    list: "/notifications",
    markRead: (id: string) => `/notifications/${id}/read`,
    markAllRead: "/notifications/read-all",
    preferences: "/notifications/preferences",
    unreadCount: "/notifications/unread-count",
  },

  // Search
  search: {
    all: "/search",
    posts: "/search/posts",
    users: "/search/users",
    businesses: "/search/businesses",
    listings: "/search/listings",
    events: "/search/events",
    neighborhoods: "/search/neighborhoods",
  },

  // Users
  users: {
    profile: (id: string) => `/users/${id}`,
    posts: (id: string) => `/users/${id}/posts`,
    reviews: (id: string) => `/users/${id}/reviews`,
    followers: (id: string) => `/users/${id}/followers`,
    following: (id: string) => `/users/${id}/following`,
    follow: (id: string) => `/users/${id}/follow`,
    unfollow: (id: string) => `/users/${id}/unfollow`,
  },

  // Admin
  admin: {
    dashboard: "/admin/dashboard",
    users: "/admin/users",
    reports: "/admin/reports",
    neighborhoods: "/admin/neighborhoods",
    businesses: "/admin/businesses",
    stats: "/admin/stats",
  },

  // Upload
  upload: {
    image: "/upload/image",
    file: "/upload/file",
    delete: "/upload/delete",
  },

  // Reviews
  reviews: {
    create: (targetType: string, targetId: string) =>
      `/${targetType}/${targetId}/reviews`,
    list: (targetType: string, targetId: string) =>
      `/${targetType}/${targetId}/reviews`,
  },

  // Reports
  reports: {
    create: "/reports",
  },
} as const;

export const appConfig = {
  pagination: {
    defaultPageSize: 20,
    maxPageSize: 100,
    feedPageSize: 10,
    commentPageSize: 25,
    messagePageSize: 50,
    notificationPageSize: 30,
  },

  upload: {
    maxImageSize: 10 * 1024 * 1024,
    maxFileSize: 50 * 1024 * 1024,
    allowedImageTypes: ["image/jpeg", "image/png", "image/webp", "image/gif"],
    allowedFileTypes: [
      "application/pdf",
      "application/msword",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      "text/plain",
    ],
    maxImagesPerPost: 10,
    maxImagesPerListing: 20,
    maxImagesPerBusiness: 10,
    maxImagesPerEvent: 1,
    maxImagesPerMessage: 10,
    maxImagesPerReview: 5,
  },

  limits: {
    postMaxLength: 5000,
    commentMaxLength: 2000,
    messageMaxLength: 5000,
    bioMaxLength: 500,
    maxPollOptions: 10,
    minPollOptions: 2,
    maxTags: 10,
  },

  features: {
    enableMarketplace: true,
    enableBusinesses: true,
    enableEvents: true,
    enableSafety: true,
    enablePolls: true,
    enableAnonymousPosts: true,
    enableNeighborhoods: true,
    enableGoogleAuth: true,
    enableRealTimeMessaging: true,
    enablePushNotifications: true,
    enableMapView: true,
    enableRatings: true,
  },

  map: {
    defaultCenter: { lat: 40.7128, lng: -74.006 },
    defaultZoom: 12,
    searchRadius: 10,
  },

  theme: {
    defaultTheme: "system",
    storageKey: "localconnect-theme",
  },
} as const;
