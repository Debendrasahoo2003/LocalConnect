"""initial schema

Revision ID: 187f475d6ded
Revises: 
Create Date: 2026-07-07 07:55:59

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "187f475d6ded"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'neighborhoods',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('slug', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('cover_image_url', sa.String(), nullable=True),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('city', sa.String(), nullable=False),
        sa.Column('state', sa.String(), nullable=False),
        sa.Column('country', sa.String(), nullable=False),
        sa.Column('zip_code', sa.String(), nullable=False),
        sa.Column('boundary_coordinates', sa.JSON(), nullable=True),
        sa.Column('is_private', sa.Boolean(), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
        sa.Column('member_count', sa.Integer(), nullable=False),
        sa.Column('post_count', sa.Integer(), nullable=False),
        sa.Column('rules', sa.JSON(), nullable=False),
        sa.Column('created_by_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('moderation_settings', sa.JSON(), nullable=False)
    )

    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('username', sa.String(), nullable=False),
        sa.Column('full_name', sa.String(), nullable=False),
        sa.Column('bio', sa.Text(), nullable=True),
        sa.Column('phone_number', sa.String(), nullable=True),
        sa.Column('hashed_password', sa.String(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
        sa.Column('is_superuser', sa.Boolean(), nullable=False),
        sa.Column('role', sa.Enum('GUEST', 'RESIDENT', 'VERIFIED_RESIDENT', 'BUSINESS_OWNER', 'MODERATOR', 'ADMINISTRATOR', 'SUPER_ADMINISTRATOR', name='userrole'), nullable=False),
        sa.Column('profile_picture_url', sa.String(), nullable=True),
        sa.Column('cover_image_url', sa.String(), nullable=True),
        sa.Column('address', sa.String(), nullable=True),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=True, sa.ForeignKey('neighborhoods.id')),
        sa.Column('city', sa.String(), nullable=True),
        sa.Column('state', sa.String(), nullable=True),
        sa.Column('country', sa.String(), nullable=True),
        sa.Column('zip_code', sa.String(), nullable=True),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('interests', sa.JSON(), nullable=False),
        sa.Column('skills', sa.JSON(), nullable=False),
        sa.Column('badges', sa.JSON(), nullable=False),
        sa.Column('google_id', sa.String(), nullable=True),
        sa.Column('last_login', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_ip_address', sa.String(), nullable=True),
        sa.Column('email_verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('phone_verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('two_factor_enabled', sa.Boolean(), nullable=False),
        sa.Column('account_locked_until', sa.DateTime(timezone=True), nullable=True),
        sa.Column('login_attempts', sa.Integer(), nullable=False),
        sa.Column('is_online', sa.Boolean(), nullable=False),
        sa.Column('notification_preferences', sa.JSON(), nullable=False),
        sa.Column('privacy_settings', sa.JSON(), nullable=False)
    )

    op.create_table(
        'neighborhood_members',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=False, sa.ForeignKey('neighborhoods.id')),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('role', sa.Enum('MEMBER', 'MODERATOR', 'ADMIN', name='memberrole'), nullable=False),
        sa.Column('joined_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('invited_by_id', postgresql.UUID(), nullable=True, sa.ForeignKey('users.id')),
        sa.Column('is_approved', sa.Boolean(), nullable=False),
        sa.Column('contribution_score', sa.Integer(), nullable=False)
    )

    op.create_table(
        'posts',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('content_html', sa.Text(), nullable=True),
        sa.Column('author_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=True, sa.ForeignKey('neighborhoods.id')),
        sa.Column('type', sa.Enum('TEXT', 'IMAGE', 'VIDEO', 'POLL', 'EVENT', 'BUSINESS_PROMOTION', 'MARKETPLACE', 'SAFETY_ALERT', 'ANNOUNCEMENT', name='posttype'), nullable=False),
        sa.Column('status', sa.Enum('DRAFT', 'PUBLISHED', 'ARCHIVED', 'DELETED', 'SCHEDULED', name='poststatus'), nullable=False),
        sa.Column('visibility', sa.Enum('PUBLIC', 'NEIGHBORHOOD', 'PRIVATE', name='visibility'), nullable=False),
        sa.Column('is_pinned', sa.Boolean(), nullable=False),
        sa.Column('is_trending', sa.Boolean(), nullable=False),
        sa.Column('is_sponsored', sa.Boolean(), nullable=False),
        sa.Column('location_lat', sa.Float(), nullable=True),
        sa.Column('location_lng', sa.Float(), nullable=True),
        sa.Column('location_name', sa.String(), nullable=True),
        sa.Column('hashtags', sa.JSON(), nullable=False),
        sa.Column('mentions', sa.JSON(), nullable=False),
        sa.Column('tags', sa.JSON(), nullable=False),
        sa.Column('like_count', sa.Integer(), nullable=False),
        sa.Column('comment_count', sa.Integer(), nullable=False),
        sa.Column('share_count', sa.Integer(), nullable=False),
        sa.Column('view_count', sa.Integer(), nullable=False),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('edited_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('edit_history', sa.JSON(), nullable=False),
        sa.Column('moderation_status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', name='moderationstatus'), nullable=False),
        sa.Column('moderation_note', sa.Text(), nullable=True),
        sa.Column('ai_category', sa.String(), nullable=True),
        sa.Column('ai_summary', sa.Text(), nullable=True)
    )

    op.create_table(
        'post_images',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('post_id', postgresql.UUID(), nullable=False, sa.ForeignKey('posts.id')),
        sa.Column('image_url', sa.String(), nullable=False),
        sa.Column('thumbnail_url', sa.String(), nullable=False),
        sa.Column('alt_text', sa.String(), nullable=True),
        sa.Column('sort_order', sa.Integer(), nullable=False),
        sa.Column('width', sa.Integer(), nullable=True),
        sa.Column('height', sa.Integer(), nullable=True),
        sa.Column('file_size', sa.Integer(), nullable=True)
    )

    op.create_table(
        'comments',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('content_html', sa.Text(), nullable=True),
        sa.Column('author_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('post_id', postgresql.UUID(), nullable=True, sa.ForeignKey('posts.id')),
        sa.Column('parent_id', postgresql.UUID(), nullable=True, sa.ForeignKey('comments.id')),
        sa.Column('is_deleted', sa.Boolean(), nullable=False),
        sa.Column('edited_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('edit_history', sa.JSON(), nullable=False),
        sa.Column('like_count', sa.Integer(), nullable=False),
        sa.Column('reply_count', sa.Integer(), nullable=False),
        sa.Column('moderation_status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', name='moderationstatus'), nullable=False)
    )

    op.create_table(
        'reactions',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('entity_type', sa.Enum('POST', 'COMMENT', 'MESSAGE', 'REVIEW', 'EVENT', name='reactionentitytype'), nullable=False),
        sa.Column('entity_id', postgresql.UUID(), nullable=False),
        sa.Column('reaction_type', sa.Enum('LIKE', 'LOVE', 'LAUGH', 'WOW', 'SAD', 'ANGRY', 'CARE', 'SUPPORT', name='reactiontype'), nullable=False)
    )

    op.create_table(
        'bookmarks',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('entity_type', sa.Enum('POST', 'MARKETPLACE', 'BUSINESS', 'EVENT', name='bookmarkentitytype'), nullable=False),
        sa.Column('entity_id', postgresql.UUID(), nullable=False),
        sa.Column('collection_name', sa.String(), nullable=True)
    )

    op.create_table(
        'reports',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('reporter_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('entity_type', sa.Enum('POST', 'COMMENT', 'USER', 'BUSINESS', 'MARKETPLACE', 'EVENT', 'MESSAGE', name='reportentitytype'), nullable=False),
        sa.Column('entity_id', postgresql.UUID(), nullable=False),
        sa.Column('reason', sa.Enum('SPAM', 'HARASSMENT', 'HATE_SPEECH', 'VIOLENCE', 'FALSE_INFO', 'INAPPROPRIATE', 'COPYRIGHT', 'OTHER', name='reportreason'), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('status', sa.Enum('PENDING', 'REVIEWED', 'DISMISSED', 'ACTION_TAKEN', name='reportstatus'), nullable=False),
        sa.Column('reviewed_by_id', postgresql.UUID(), nullable=True, sa.ForeignKey('users.id')),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('action_taken', sa.Text(), nullable=True),
        sa.Column('is_anonymous', sa.Boolean(), nullable=False)
    )

    op.create_table(
        'events',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('organizer_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=True, sa.ForeignKey('neighborhoods.id')),
        sa.Column('category', sa.String(), nullable=True),
        sa.Column('event_type', sa.Enum('IN_PERSON', 'ONLINE', 'HYBRID', name='eventtype'), nullable=False),
        sa.Column('location_name', sa.String(), nullable=True),
        sa.Column('address', sa.String(), nullable=True),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('cover_image_url', sa.String(), nullable=True),
        sa.Column('max_attendees', sa.Integer(), nullable=True),
        sa.Column('is_recurring', sa.Boolean(), nullable=False),
        sa.Column('recurring_pattern', sa.JSON(), nullable=True),
        sa.Column('status', sa.Enum('DRAFT', 'PUBLISHED', 'CANCELLED', 'COMPLETED', name='eventstatus'), nullable=False),
        sa.Column('rsvp_count', sa.Integer(), nullable=False),
        sa.Column('interested_count', sa.Integer(), nullable=False),
        sa.Column('view_count', sa.Integer(), nullable=False),
        sa.Column('is_featured', sa.Boolean(), nullable=False),
        sa.Column('moderation_status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', name='moderationstatus'), nullable=False),
        sa.Column('tags', sa.JSON(), nullable=False)
    )

    op.create_table(
        'event_attendees',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('event_id', postgresql.UUID(), nullable=False, sa.ForeignKey('events.id')),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('status', sa.Enum('GOING', 'INTERESTED', 'NOT_GOING', 'INVITED', name='attendeestatus'), nullable=False),
        sa.Column('responded_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('invited_by_id', postgresql.UUID(), nullable=True, sa.ForeignKey('users.id'))
    )

    op.create_table(
        'announcements',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=False, sa.ForeignKey('neighborhoods.id')),
        sa.Column('author_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('is_pinned', sa.Boolean(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('priority', sa.Enum('LOW', 'NORMAL', 'HIGH', 'URGENT', name='priority'), nullable=False)
    )

    op.create_table(
        'polls',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('post_id', postgresql.UUID(), nullable=False, sa.ForeignKey('posts.id')),
        sa.Column('question', sa.Text(), nullable=False),
        sa.Column('is_multiple_choice', sa.Boolean(), nullable=False),
        sa.Column('is_anonymous', sa.Boolean(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('total_votes', sa.Integer(), nullable=False)
    )

    op.create_table(
        'poll_options',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('poll_id', postgresql.UUID(), nullable=False, sa.ForeignKey('polls.id')),
        sa.Column('text', sa.String(), nullable=False),
        sa.Column('sort_order', sa.Integer(), nullable=False),
        sa.Column('vote_count', sa.Integer(), nullable=False)
    )

    op.create_table(
        'chat_groups',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('cover_image_url', sa.String(), nullable=True),
        sa.Column('created_by_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('group_type', sa.Enum('DIRECT', 'GROUP', 'NEIGHBORHOOD', 'EVENT', name='chatgrouptype'), nullable=False),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=True, sa.ForeignKey('neighborhoods.id')),
        sa.Column('event_id', postgresql.UUID(), nullable=True, sa.ForeignKey('events.id')),
        sa.Column('is_archived', sa.Boolean(), nullable=False)
    )

    op.create_table(
        'messages',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('sender_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('receiver_id', postgresql.UUID(), nullable=True, sa.ForeignKey('users.id')),
        sa.Column('group_id', postgresql.UUID(), nullable=True, sa.ForeignKey('chat_groups.id')),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('content_type', sa.Enum('TEXT', 'IMAGE', 'VIDEO', 'FILE', 'VOICE_NOTE', 'GIF', 'LOCATION', name='messagecontenttype'), nullable=False),
        sa.Column('file_url', sa.String(), nullable=True),
        sa.Column('thumbnail_url', sa.String(), nullable=True),
        sa.Column('file_name', sa.String(), nullable=True),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('duration', sa.Integer(), nullable=True),
        sa.Column('is_read', sa.Boolean(), nullable=False),
        sa.Column('read_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_delivered', sa.Boolean(), nullable=False),
        sa.Column('delivered_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), nullable=False),
        sa.Column('edited_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('reply_to_id', postgresql.UUID(), nullable=True, sa.ForeignKey('messages.id')),
        sa.Column('forwarded_from_id', postgresql.UUID(), nullable=True, sa.ForeignKey('messages.id'))
    )

    op.create_table(
        'chat_group_members',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('group_id', postgresql.UUID(), nullable=False, sa.ForeignKey('chat_groups.id')),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('role', sa.Enum('MEMBER', 'ADMIN', name='chatmemberrole'), nullable=False),
        sa.Column('joined_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_read_at', sa.DateTime(timezone=True), nullable=False)
    )

    op.create_table(
        'devices',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('device_name', sa.String(), nullable=False),
        sa.Column('device_type', sa.Enum('IOS', 'ANDROID', 'WEB', 'OTHER', name='devicetype'), nullable=False),
        sa.Column('device_token', sa.String(), nullable=False),
        sa.Column('refresh_token', sa.String(), nullable=False),
        sa.Column('ip_address', sa.String(), nullable=False),
        sa.Column('user_agent', sa.String(), nullable=True),
        sa.Column('last_used_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False)
    )

    op.create_table(
        'sessions',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('session_token', sa.String(), nullable=False),
        sa.Column('ip_address', sa.String(), nullable=False),
        sa.Column('user_agent', sa.String(), nullable=True),
        sa.Column('device_info', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_activity_at', sa.DateTime(timezone=True), nullable=False)
    )

    op.create_table(
        'categories',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('slug', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('icon', sa.String(), nullable=True),
        sa.Column('parent_id', postgresql.UUID(), nullable=True, sa.ForeignKey('categories.id')),
        sa.Column('sort_order', sa.Integer(), nullable=False),
        sa.Column('type', sa.Enum('MARKETPLACE', 'BUSINESS', 'EVENT', 'POST', name='categorytype'), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False)
    )

    op.create_table(
        'businesses',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('slug', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('category_id', postgresql.UUID(), nullable=False, sa.ForeignKey('categories.id')),
        sa.Column('owner_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('phone', sa.String(), nullable=False),
        sa.Column('website', sa.String(), nullable=True),
        sa.Column('address', sa.String(), nullable=False),
        sa.Column('city', sa.String(), nullable=False),
        sa.Column('state', sa.String(), nullable=False),
        sa.Column('country', sa.String(), nullable=False),
        sa.Column('zip_code', sa.String(), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('cover_image_url', sa.String(), nullable=True),
        sa.Column('logo_url', sa.String(), nullable=True),
        sa.Column('photos', sa.JSON(), nullable=False),
        sa.Column('business_hours', sa.JSON(), nullable=True),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
        sa.Column('is_featured', sa.Boolean(), nullable=False),
        sa.Column('status', sa.Enum('ACTIVE', 'INACTIVE', 'SUSPENDED', name='businessstatus'), nullable=False),
        sa.Column('average_rating', sa.Float(), nullable=False),
        sa.Column('review_count', sa.Integer(), nullable=False),
        sa.Column('follower_count', sa.Integer(), nullable=False),
        sa.Column('view_count', sa.Integer(), nullable=False),
        sa.Column('special_offers', sa.JSON(), nullable=False),
        sa.Column('social_links', sa.JSON(), nullable=False)
    )

    op.create_table(
        'reviews',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('reviewer_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('entity_type', sa.Enum('BUSINESS', 'MARKETPLACE_SELLER', 'EVENT', name='reviewentitytype'), nullable=False),
        sa.Column('entity_id', postgresql.UUID(), nullable=False),
        sa.Column('rating', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('is_verified_purchase', sa.Boolean(), nullable=False),
        sa.Column('is_anonymous', sa.Boolean(), nullable=False),
        sa.Column('likes_count', sa.Integer(), nullable=False),
        sa.Column('moderation_status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', name='moderationstatus'), nullable=False)
    )

    op.create_table(
        'promotions',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('business_id', postgresql.UUID(), nullable=False, sa.ForeignKey('businesses.id')),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('discount_percentage', sa.Numeric(), nullable=True),
        sa.Column('discount_amount', sa.Numeric(), nullable=True),
        sa.Column('coupon_code', sa.String(), nullable=True),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('image_url', sa.String(), nullable=True),
        sa.Column('terms_conditions', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('view_count', sa.Integer(), nullable=False),
        sa.Column('click_count', sa.Integer(), nullable=False)
    )

    op.create_table(
        'marketplace_listings',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('price', sa.Numeric(), nullable=False),
        sa.Column('original_price', sa.Numeric(), nullable=True),
        sa.Column('is_negotiable', sa.Boolean(), nullable=False),
        sa.Column('condition', sa.Enum('NEW', 'LIKE_NEW', 'GOOD', 'FAIR', 'POOR', name='listingcondition'), nullable=False),
        sa.Column('category_id', postgresql.UUID(), nullable=False, sa.ForeignKey('categories.id')),
        sa.Column('seller_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=True, sa.ForeignKey('neighborhoods.id')),
        sa.Column('status', sa.Enum('ACTIVE', 'SOLD', 'RESERVED', 'DELETED', 'EXPIRED', name='listingstatus'), nullable=False),
        sa.Column('location_lat', sa.Float(), nullable=True),
        sa.Column('location_lng', sa.Float(), nullable=True),
        sa.Column('location_name', sa.String(), nullable=True),
        sa.Column('city', sa.String(), nullable=True),
        sa.Column('state', sa.String(), nullable=True),
        sa.Column('zip_code', sa.String(), nullable=True),
        sa.Column('view_count', sa.Integer(), nullable=False),
        sa.Column('wishlist_count', sa.Integer(), nullable=False),
        sa.Column('is_featured', sa.Boolean(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('moderation_status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', name='moderationstatus'), nullable=False)
    )

    op.create_table(
        'marketplace_images',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('listing_id', postgresql.UUID(), nullable=False, sa.ForeignKey('marketplace_listings.id')),
        sa.Column('image_url', sa.String(), nullable=False),
        sa.Column('thumbnail_url', sa.String(), nullable=False),
        sa.Column('sort_order', sa.Integer(), nullable=False),
        sa.Column('is_primary', sa.Boolean(), nullable=False)
    )

    op.create_table(
        'wishlists',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('listing_id', postgresql.UUID(), nullable=False, sa.ForeignKey('marketplace_listings.id'))
    )

    op.create_table(
        'offers',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('listing_id', postgresql.UUID(), nullable=False, sa.ForeignKey('marketplace_listings.id')),
        sa.Column('buyer_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('amount', sa.Numeric(), nullable=False),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('status', sa.Enum('PENDING', 'ACCEPTED', 'REJECTED', 'COUNTERED', 'WITHDRAWN', name='offerstatus'), nullable=False),
        sa.Column('counter_amount', sa.Numeric(), nullable=True),
        sa.Column('responded_at', sa.DateTime(timezone=True), nullable=True)
    )

    op.create_table(
        'notifications',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('type', sa.Enum('LIKE', 'COMMENT', 'REPLY', 'FOLLOW', 'MENTION', 'FRIEND_REQUEST', 'MARKETPLACE', 'BUSINESS', 'EVENT', 'SAFETY', 'SYSTEM', 'ADMIN', 'MESSAGE', 'POST_SHARED', 'REVIEW', 'PROMOTION', name='notificationtype'), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('data', sa.JSON(), nullable=True),
        sa.Column('entity_type', sa.String(), nullable=True),
        sa.Column('entity_id', postgresql.UUID(), nullable=True),
        sa.Column('is_read', sa.Boolean(), nullable=False),
        sa.Column('read_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_seen', sa.Boolean(), nullable=False),
        sa.Column('sender_id', postgresql.UUID(), nullable=True, sa.ForeignKey('users.id')),
        sa.Column('image_url', sa.String(), nullable=True),
        sa.Column('action_url', sa.String(), nullable=True),
        sa.Column('notification_category', sa.Enum('ALL', 'PUSH', 'EMAIL', 'SMS', name='notificationcategory'), nullable=False),
        sa.Column('sent_via_push', sa.Boolean(), nullable=False),
        sa.Column('sent_via_email', sa.Boolean(), nullable=False),
        sa.Column('sent_via_sms', sa.Boolean(), nullable=False)
    )

    op.create_table(
        'safety_alerts',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('alert_type', sa.Enum('CRIME', 'ROAD_CLOSURE', 'POWER_OUTAGE', 'WATER_ISSUE', 'WEATHER', 'LOST_PET', 'FOUND_PET', 'LOST_ITEM', 'FOUND_ITEM', 'EMERGENCY', 'WATCH', 'POLICE', name='alerttype'), nullable=False),
        sa.Column('severity', sa.Enum('LOW', 'MEDIUM', 'HIGH', 'CRITICAL', name='severity'), nullable=False),
        sa.Column('location_name', sa.String(), nullable=True),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('address', sa.String(), nullable=True),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=True, sa.ForeignKey('neighborhoods.id')),
        sa.Column('reporter_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('status', sa.Enum('REPORTED', 'VERIFIED', 'RESOLVED', 'DISMISSED', name='alertstatus'), nullable=False),
        sa.Column('is_anonymous', sa.Boolean(), nullable=False),
        sa.Column('image_urls', sa.JSON(), nullable=False),
        sa.Column('view_count', sa.Integer(), nullable=False),
        sa.Column('resolution_note', sa.Text(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True)
    )

    op.create_table(
        'followers',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('follower_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('following_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('followed_at', sa.DateTime(timezone=True), nullable=False)
    )

    op.create_table(
        'poll_votes',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('poll_option_id', postgresql.UUID(), nullable=False, sa.ForeignKey('poll_options.id')),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('poll_id', postgresql.UUID(), nullable=False, sa.ForeignKey('polls.id'))
    )

    op.create_table(
        'audit_logs',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('user_id', postgresql.UUID(), nullable=True, sa.ForeignKey('users.id')),
        sa.Column('action', sa.Enum('CREATE', 'READ', 'UPDATE', 'DELETE', 'LOGIN', 'LOGOUT', 'REPORT', 'MODERATE', 'VERIFY', 'SUSPEND', name='auditaction'), nullable=False),
        sa.Column('entity_type', sa.String(), nullable=True),
        sa.Column('entity_id', postgresql.UUID(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('ip_address', sa.String(), nullable=True),
        sa.Column('user_agent', sa.String(), nullable=True),
        sa.Column('changes', sa.JSON(), nullable=True),
        sa.Column('severity', sa.Enum('INFO', 'WARNING', 'ERROR', 'CRITICAL', name='auditseverity'), nullable=False)
    )

    op.create_table(
        'activity_logs',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('user_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('activity_type', sa.Enum('POST_CREATED', 'POST_LIKED', 'POST_COMMENTED', 'POST_SHARED', 'USER_FOLLOWED', 'JOINED_NEIGHBORHOOD', 'LEFT_NEIGHBORHOOD', 'MARKETPLACE_LISTED', 'MARKETPLACE_SOLD', 'BUSINESS_REVIEWED', 'EVENT_RSVPED', 'SAFETY_REPORTED', name='activitytype'), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.JSON(), nullable=True),
        sa.Column('ip_address', sa.String(), nullable=True)
    )

    op.create_table(
        'invitations',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('neighborhood_id', postgresql.UUID(), nullable=False, sa.ForeignKey('neighborhoods.id')),
        sa.Column('inviter_id', postgresql.UUID(), nullable=False, sa.ForeignKey('users.id')),
        sa.Column('invitee_email', sa.String(), nullable=False),
        sa.Column('invitee_id', postgresql.UUID(), nullable=True, sa.ForeignKey('users.id')),
        sa.Column('token', sa.String(), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'ACCEPTED', 'DECLINED', 'EXPIRED', name='invitationstatus'), nullable=False),
        sa.Column('responded_at', sa.DateTime(timezone=True), nullable=True)
    )

    op.create_table(
        'advertisements',
        sa.Column('id', postgresql.UUID(), nullable=False, primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('image_url', sa.String(), nullable=False),
        sa.Column('target_url', sa.String(), nullable=False),
        sa.Column('placement', sa.Enum('HOMEPAGE', 'FEED', 'SIDEBAR', 'MARKETPLACE', 'BUSINESS', name='adplacement'), nullable=False),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('budget', sa.Numeric(), nullable=True),
        sa.Column('cost_per_click', sa.Numeric(), nullable=True),
        sa.Column('cost_per_impression', sa.Numeric(), nullable=True),
        sa.Column('total_clicks', sa.Integer(), nullable=False),
        sa.Column('total_impressions', sa.Integer(), nullable=False),
        sa.Column('status', sa.Enum('ACTIVE', 'PAUSED', 'COMPLETED', 'CANCELLED', name='adstatus'), nullable=False),
        sa.Column('advertiser_id', postgresql.UUID(), nullable=True, sa.ForeignKey('users.id')),
        sa.Column('targeting_criteria', sa.JSON(), nullable=False),
        sa.Column('is_approved', sa.Boolean(), nullable=False)
    )

    op.create_unique_constraint('uq_neighborhood_member', 'neighborhood_members', ['neighborhood_id', 'user_id'])
    op.create_unique_constraint('uq_user_entity_reaction', 'reactions', ['user_id', 'entity_type', 'entity_id', 'reaction_type'])
    op.create_unique_constraint('uq_user_bookmark', 'bookmarks', ['user_id', 'entity_type', 'entity_id'])
    op.create_unique_constraint('uq_event_attendee', 'event_attendees', ['event_id', 'user_id'])
    op.create_unique_constraint('uq_chat_group_member', 'chat_group_members', ['group_id', 'user_id'])
    op.create_unique_constraint('uq_wishlist', 'wishlists', ['user_id', 'listing_id'])
    op.create_unique_constraint('uq_follow', 'followers', ['follower_id', 'following_id'])
    op.create_unique_constraint('uq_poll_vote', 'poll_votes', ['poll_option_id', 'user_id'])
    op.create_index('ix_neighborhoods_city_state', 'neighborhoods', ['city', 'state'])
    op.create_index('ix_neighborhoods_slug', 'neighborhoods', ['slug'])
    op.create_index('ix_neighborhoods_created_by_id', 'neighborhoods', ['created_by_id'])
    op.create_index('ix_users_username', 'users', ['username'])
    op.create_index('ix_users_neighborhood_id', 'users', ['neighborhood_id'])
    op.create_index('ix_users_role', 'users', ['role'])
    op.create_index('ix_users_email', 'users', ['email'])
    op.create_index('ix_neighborhood_members_neighborhood_id', 'neighborhood_members', ['neighborhood_id'])
    op.create_index('ix_neighborhood_members_user_id', 'neighborhood_members', ['user_id'])
    op.create_index('ix_neighborhood_members_role', 'neighborhood_members', ['role'])
    op.create_index('ix_posts_created_at', 'posts', ['created_at'])
    op.create_index('ix_posts_moderation_status', 'posts', ['moderation_status'])
    op.create_index('ix_posts_is_pinned', 'posts', ['is_pinned'])
    op.create_index('ix_posts_author_id', 'posts', ['author_id'])
    op.create_index('ix_posts_neighborhood_id', 'posts', ['neighborhood_id'])
    op.create_index('ix_posts_type', 'posts', ['type'])
    op.create_index('ix_posts_status', 'posts', ['status'])
    op.create_index('ix_post_images_sort_order', 'post_images', ['post_id', 'sort_order'])
    op.create_index('ix_post_images_post_id', 'post_images', ['post_id'])
    op.create_index('ix_comments_parent_id', 'comments', ['parent_id'])
    op.create_index('ix_comments_moderation_status', 'comments', ['moderation_status'])
    op.create_index('ix_comments_created_at', 'comments', ['created_at'])
    op.create_index('ix_comments_author_id', 'comments', ['author_id'])
    op.create_index('ix_comments_post_id', 'comments', ['post_id'])
    op.create_index('ix_reactions_user_id', 'reactions', ['user_id'])
    op.create_index('ix_reactions_entity', 'reactions', ['entity_type', 'entity_id'])
    op.create_index('ix_reactions_entity_id', 'reactions', ['entity_id'])
    op.create_index('ix_bookmarks_entity', 'bookmarks', ['entity_type', 'entity_id'])
    op.create_index('ix_bookmarks_entity_id', 'bookmarks', ['entity_id'])
    op.create_index('ix_bookmarks_user_id', 'bookmarks', ['user_id'])
    op.create_index('ix_reports_entity', 'reports', ['entity_type', 'entity_id'])
    op.create_index('ix_reports_reporter_id', 'reports', ['reporter_id'])
    op.create_index('ix_reports_status', 'reports', ['status'])
    op.create_index('ix_reports_entity_id', 'reports', ['entity_id'])
    op.create_index('ix_events_organizer_id', 'events', ['organizer_id'])
    op.create_index('ix_events_neighborhood_id', 'events', ['neighborhood_id'])
    op.create_index('ix_events_status', 'events', ['status'])
    op.create_index('ix_events_start_date', 'events', ['start_date'])
    op.create_index('ix_events_moderation_status', 'events', ['moderation_status'])
    op.create_index('ix_event_attendees_user_id', 'event_attendees', ['user_id'])
    op.create_index('ix_event_attendees_event_id', 'event_attendees', ['event_id'])
    op.create_index('ix_announcements_author_id', 'announcements', ['author_id'])
    op.create_index('ix_announcements_priority', 'announcements', ['priority'])
    op.create_index('ix_announcements_is_pinned', 'announcements', ['is_pinned'])
    op.create_index('ix_announcements_neighborhood_id', 'announcements', ['neighborhood_id'])
    op.create_index('ix_polls_post_id', 'polls', ['post_id'])
    op.create_index('ix_poll_options_sort_order', 'poll_options', ['poll_id', 'sort_order'])
    op.create_index('ix_poll_options_poll_id', 'poll_options', ['poll_id'])
    op.create_index('ix_chat_groups_group_type', 'chat_groups', ['group_type'])
    op.create_index('ix_chat_groups_created_by_id', 'chat_groups', ['created_by_id'])
    op.create_index('ix_messages_created_at', 'messages', ['created_at'])
    op.create_index('ix_messages_receiver_id', 'messages', ['receiver_id'])
    op.create_index('ix_messages_sender_id', 'messages', ['sender_id'])
    op.create_index('ix_messages_group_id', 'messages', ['group_id'])
    op.create_index('ix_chat_group_members_group_id', 'chat_group_members', ['group_id'])
    op.create_index('ix_chat_group_members_user_id', 'chat_group_members', ['user_id'])
    op.create_index('ix_devices_device_token', 'devices', ['device_token'])
    op.create_index('ix_devices_user_id', 'devices', ['user_id'])
    op.create_index('ix_sessions_expires_at', 'sessions', ['expires_at'])
    op.create_index('ix_sessions_user_id', 'sessions', ['user_id'])
    op.create_index('ix_sessions_session_token', 'sessions', ['session_token'])
    op.create_index('ix_categories_parent_id', 'categories', ['parent_id'])
    op.create_index('ix_categories_slug', 'categories', ['slug'])
    op.create_index('ix_categories_type', 'categories', ['type'])
    op.create_index('ix_businesses_city_state', 'businesses', ['city', 'state'])
    op.create_index('ix_businesses_slug', 'businesses', ['slug'])
    op.create_index('ix_businesses_status', 'businesses', ['status'])
    op.create_index('ix_businesses_owner_id', 'businesses', ['owner_id'])
    op.create_index('ix_businesses_category_id', 'businesses', ['category_id'])
    op.create_index('ix_reviews_reviewer_id', 'reviews', ['reviewer_id'])
    op.create_index('ix_reviews_moderation_status', 'reviews', ['moderation_status'])
    op.create_index('ix_reviews_entity_id', 'reviews', ['entity_id'])
    op.create_index('ix_reviews_entity', 'reviews', ['entity_type', 'entity_id'])
    op.create_index('ix_promotions_is_active', 'promotions', ['is_active'])
    op.create_index('ix_promotions_business_id', 'promotions', ['business_id'])
    op.create_index('ix_promotions_start_date', 'promotions', ['start_date'])
    op.create_index('ix_promotions_end_date', 'promotions', ['end_date'])
    op.create_index('ix_marketplace_listings_moderation_status', 'marketplace_listings', ['moderation_status'])
    op.create_index('ix_marketplace_listings_neighborhood_id', 'marketplace_listings', ['neighborhood_id'])
    op.create_index('ix_marketplace_listings_seller_id', 'marketplace_listings', ['seller_id'])
    op.create_index('ix_marketplace_listings_category_id', 'marketplace_listings', ['category_id'])
    op.create_index('ix_marketplace_listings_status', 'marketplace_listings', ['status'])
    op.create_index('ix_marketplace_listings_created_at', 'marketplace_listings', ['created_at'])
    op.create_index('ix_marketplace_images_listing_sort', 'marketplace_images', ['listing_id', 'sort_order'])
    op.create_index('ix_marketplace_images_listing_id', 'marketplace_images', ['listing_id'])
    op.create_index('ix_wishlists_listing_id', 'wishlists', ['listing_id'])
    op.create_index('ix_wishlists_user_id', 'wishlists', ['user_id'])
    op.create_index('ix_offers_listing_id', 'offers', ['listing_id'])
    op.create_index('ix_offers_status', 'offers', ['status'])
    op.create_index('ix_offers_buyer_id', 'offers', ['buyer_id'])
    op.create_index('ix_notifications_type', 'notifications', ['type'])
    op.create_index('ix_notifications_is_read', 'notifications', ['user_id', 'is_read'])
    op.create_index('ix_notifications_user_id', 'notifications', ['user_id'])
    op.create_index('ix_notifications_created_at', 'notifications', ['created_at'])
    op.create_index('ix_safety_alerts_alert_type', 'safety_alerts', ['alert_type'])
    op.create_index('ix_safety_alerts_severity', 'safety_alerts', ['severity'])
    op.create_index('ix_safety_alerts_status', 'safety_alerts', ['status'])
    op.create_index('ix_safety_alerts_created_at', 'safety_alerts', ['created_at'])
    op.create_index('ix_safety_alerts_reporter_id', 'safety_alerts', ['reporter_id'])
    op.create_index('ix_safety_alerts_neighborhood_id', 'safety_alerts', ['neighborhood_id'])
    op.create_index('ix_followers_following_id', 'followers', ['following_id'])
    op.create_index('ix_followers_follower_id', 'followers', ['follower_id'])
    op.create_index('ix_poll_votes_poll_id', 'poll_votes', ['poll_id'])
    op.create_index('ix_poll_votes_user_id', 'poll_votes', ['user_id'])
    op.create_index('ix_poll_votes_poll_option_id', 'poll_votes', ['poll_option_id'])
    op.create_index('ix_audit_logs_entity', 'audit_logs', ['entity_type', 'entity_id'])
    op.create_index('ix_audit_logs_severity', 'audit_logs', ['severity'])
    op.create_index('ix_audit_logs_created_at', 'audit_logs', ['created_at'])
    op.create_index('ix_audit_logs_user_id', 'audit_logs', ['user_id'])
    op.create_index('ix_audit_logs_action', 'audit_logs', ['action'])
    op.create_index('ix_activity_logs_created_at', 'activity_logs', ['created_at'])
    op.create_index('ix_activity_logs_user_id', 'activity_logs', ['user_id'])
    op.create_index('ix_activity_logs_activity_type', 'activity_logs', ['activity_type'])
    op.create_index('ix_invitations_neighborhood_id', 'invitations', ['neighborhood_id'])
    op.create_index('ix_invitations_inviter_id', 'invitations', ['inviter_id'])
    op.create_index('ix_invitations_invitee_email', 'invitations', ['invitee_email'])
    op.create_index('ix_invitations_token', 'invitations', ['token'])
    op.create_index('ix_invitations_status', 'invitations', ['status'])
    op.create_index('ix_advertisements_status', 'advertisements', ['status'])
    op.create_index('ix_advertisements_advertiser_id', 'advertisements', ['advertiser_id'])
    op.create_index('ix_advertisements_start_date', 'advertisements', ['start_date'])
    op.create_index('ix_advertisements_end_date', 'advertisements', ['end_date'])
    op.create_index('ix_advertisements_placement', 'advertisements', ['placement'])

def downgrade() -> None:
    op.drop_table('advertisements')
    op.drop_table('invitations')
    op.drop_table('activity_logs')
    op.drop_table('audit_logs')
    op.drop_table('poll_votes')
    op.drop_table('followers')
    op.drop_table('safety_alerts')
    op.drop_table('notifications')
    op.drop_table('offers')
    op.drop_table('wishlists')
    op.drop_table('marketplace_images')
    op.drop_table('marketplace_listings')
    op.drop_table('promotions')
    op.drop_table('reviews')
    op.drop_table('businesses')
    op.drop_table('categories')
    op.drop_table('sessions')
    op.drop_table('devices')
    op.drop_table('chat_group_members')
    op.drop_table('messages')
    op.drop_table('chat_groups')
    op.drop_table('poll_options')
    op.drop_table('polls')
    op.drop_table('announcements')
    op.drop_table('event_attendees')
    op.drop_table('events')
    op.drop_table('reports')
    op.drop_table('bookmarks')
    op.drop_table('reactions')
    op.drop_table('comments')
    op.drop_table('post_images')
    op.drop_table('posts')
    op.drop_table('neighborhood_members')
    op.drop_table('users')
    op.drop_table('neighborhoods')
