import enum


class UserRole(str, enum.Enum):
    GUEST = "GUEST"
    RESIDENT = "RESIDENT"
    VERIFIED_RESIDENT = "VERIFIED_RESIDENT"
    BUSINESS_OWNER = "BUSINESS_OWNER"
    MODERATOR = "MODERATOR"
    ADMINISTRATOR = "ADMINISTRATOR"
    SUPER_ADMINISTRATOR = "SUPER_ADMINISTRATOR"


class MemberRole(str, enum.Enum):
    MEMBER = "MEMBER"
    MODERATOR = "MODERATOR"
    ADMIN = "ADMIN"


class PostType(str, enum.Enum):
    TEXT = "TEXT"
    IMAGE = "IMAGE"
    VIDEO = "VIDEO"
    POLL = "POLL"
    EVENT = "EVENT"
    BUSINESS_PROMOTION = "BUSINESS_PROMOTION"
    MARKETPLACE = "MARKETPLACE"
    SAFETY_ALERT = "SAFETY_ALERT"
    ANNOUNCEMENT = "ANNOUNCEMENT"


class PostStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"
    DELETED = "DELETED"
    SCHEDULED = "SCHEDULED"


class Visibility(str, enum.Enum):
    PUBLIC = "PUBLIC"
    NEIGHBORHOOD = "NEIGHBORHOOD"
    PRIVATE = "PRIVATE"


class ModerationStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ReactionEntityType(str, enum.Enum):
    POST = "POST"
    COMMENT = "COMMENT"
    MESSAGE = "MESSAGE"
    REVIEW = "REVIEW"
    EVENT = "EVENT"


class ReactionType(str, enum.Enum):
    LIKE = "LIKE"
    LOVE = "LOVE"
    LAUGH = "LAUGH"
    WOW = "WOW"
    SAD = "SAD"
    ANGRY = "ANGRY"
    CARE = "CARE"
    SUPPORT = "SUPPORT"


class ListingCondition(str, enum.Enum):
    NEW = "NEW"
    LIKE_NEW = "LIKE_NEW"
    GOOD = "GOOD"
    FAIR = "FAIR"
    POOR = "POOR"


class ListingStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    SOLD = "SOLD"
    RESERVED = "RESERVED"
    DELETED = "DELETED"
    EXPIRED = "EXPIRED"


class BusinessStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"


class EventType(str, enum.Enum):
    IN_PERSON = "IN_PERSON"
    ONLINE = "ONLINE"
    HYBRID = "HYBRID"


class EventStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"


class AttendeeStatus(str, enum.Enum):
    GOING = "GOING"
    INTERESTED = "INTERESTED"
    NOT_GOING = "NOT_GOING"
    INVITED = "INVITED"


class AlertType(str, enum.Enum):
    CRIME = "CRIME"
    ROAD_CLOSURE = "ROAD_CLOSURE"
    POWER_OUTAGE = "POWER_OUTAGE"
    WATER_ISSUE = "WATER_ISSUE"
    WEATHER = "WEATHER"
    LOST_PET = "LOST_PET"
    FOUND_PET = "FOUND_PET"
    LOST_ITEM = "LOST_ITEM"
    FOUND_ITEM = "FOUND_ITEM"
    EMERGENCY = "EMERGENCY"
    WATCH = "WATCH"
    POLICE = "POLICE"


class Severity(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class AlertStatus(str, enum.Enum):
    REPORTED = "REPORTED"
    VERIFIED = "VERIFIED"
    RESOLVED = "RESOLVED"
    DISMISSED = "DISMISSED"


class MessageContentType(str, enum.Enum):
    TEXT = "TEXT"
    IMAGE = "IMAGE"
    VIDEO = "VIDEO"
    FILE = "FILE"
    VOICE_NOTE = "VOICE_NOTE"
    GIF = "GIF"
    LOCATION = "LOCATION"


class ChatGroupType(str, enum.Enum):
    DIRECT = "DIRECT"
    GROUP = "GROUP"
    NEIGHBORHOOD = "NEIGHBORHOOD"
    EVENT = "EVENT"


class ChatMemberRole(str, enum.Enum):
    MEMBER = "MEMBER"
    ADMIN = "ADMIN"


class NotificationType(str, enum.Enum):
    LIKE = "LIKE"
    COMMENT = "COMMENT"
    REPLY = "REPLY"
    FOLLOW = "FOLLOW"
    MENTION = "MENTION"
    FRIEND_REQUEST = "FRIEND_REQUEST"
    MARKETPLACE = "MARKETPLACE"
    BUSINESS = "BUSINESS"
    EVENT = "EVENT"
    SAFETY = "SAFETY"
    SYSTEM = "SYSTEM"
    ADMIN = "ADMIN"
    MESSAGE = "MESSAGE"
    POST_SHARED = "POST_SHARED"
    REVIEW = "REVIEW"
    PROMOTION = "PROMOTION"


class NotificationCategory(str, enum.Enum):
    ALL = "ALL"
    PUSH = "PUSH"
    EMAIL = "EMAIL"
    SMS = "SMS"


class ReportEntityType(str, enum.Enum):
    POST = "POST"
    COMMENT = "COMMENT"
    USER = "USER"
    BUSINESS = "BUSINESS"
    MARKETPLACE = "MARKETPLACE"
    EVENT = "EVENT"
    MESSAGE = "MESSAGE"


class ReportReason(str, enum.Enum):
    SPAM = "SPAM"
    HARASSMENT = "HARASSMENT"
    HATE_SPEECH = "HATE_SPEECH"
    VIOLENCE = "VIOLENCE"
    FALSE_INFO = "FALSE_INFO"
    INAPPROPRIATE = "INAPPROPRIATE"
    COPYRIGHT = "COPYRIGHT"
    OTHER = "OTHER"


class ReportStatus(str, enum.Enum):
    PENDING = "PENDING"
    REVIEWED = "REVIEWED"
    DISMISSED = "DISMISSED"
    ACTION_TAKEN = "ACTION_TAKEN"


class ReviewEntityType(str, enum.Enum):
    BUSINESS = "BUSINESS"
    MARKETPLACE_SELLER = "MARKETPLACE_SELLER"
    EVENT = "EVENT"


class CategoryType(str, enum.Enum):
    MARKETPLACE = "MARKETPLACE"
    BUSINESS = "BUSINESS"
    EVENT = "EVENT"
    POST = "POST"


class BookmarkEntityType(str, enum.Enum):
    POST = "POST"
    MARKETPLACE = "MARKETPLACE"
    BUSINESS = "BUSINESS"
    EVENT = "EVENT"


class AuditAction(str, enum.Enum):
    CREATE = "CREATE"
    READ = "READ"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    REPORT = "REPORT"
    MODERATE = "MODERATE"
    VERIFY = "VERIFY"
    SUSPEND = "SUSPEND"


class AuditSeverity(str, enum.Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class ActivityType(str, enum.Enum):
    POST_CREATED = "POST_CREATED"
    POST_LIKED = "POST_LIKED"
    POST_COMMENTED = "POST_COMMENTED"
    POST_SHARED = "POST_SHARED"
    USER_FOLLOWED = "USER_FOLLOWED"
    JOINED_NEIGHBORHOOD = "JOINED_NEIGHBORHOOD"
    LEFT_NEIGHBORHOOD = "LEFT_NEIGHBORHOOD"
    MARKETPLACE_LISTED = "MARKETPLACE_LISTED"
    MARKETPLACE_SOLD = "MARKETPLACE_SOLD"
    BUSINESS_REVIEWED = "BUSINESS_REVIEWED"
    EVENT_RSVPED = "EVENT_RSVPED"
    SAFETY_REPORTED = "SAFETY_REPORTED"


class OfferStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    COUNTERED = "COUNTERED"
    WITHDRAWN = "WITHDRAWN"


class InvitationStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    EXPIRED = "EXPIRED"


class AdPlacement(str, enum.Enum):
    HOMEPAGE = "HOMEPAGE"
    FEED = "FEED"
    SIDEBAR = "SIDEBAR"
    MARKETPLACE = "MARKETPLACE"
    BUSINESS = "BUSINESS"


class AdStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class DeviceType(str, enum.Enum):
    IOS = "IOS"
    ANDROID = "ANDROID"
    WEB = "WEB"
    OTHER = "OTHER"


class Priority(str, enum.Enum):
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    URGENT = "URGENT"
