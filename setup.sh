#!/bin/bash
set -e

# Create backend directory structure
mkdir -p backend/app/api/v1/auth
mkdir -p backend/app/api/v1/users
mkdir -p backend/app/api/v1/neighborhoods
mkdir -p backend/app/api/v1/posts
mkdir -p backend/app/api/v1/marketplace
mkdir -p backend/app/api/v1/businesses
mkdir -p backend/app/api/v1/events
mkdir -p backend/app/api/v1/safety
mkdir -p backend/app/api/v1/messaging
mkdir -p backend/app/api/v1/notifications
mkdir -p backend/app/api/v1/search
mkdir -p backend/app/api/v1/admin
mkdir -p backend/app/api/v1/moderator
mkdir -p backend/app/api/v1/analytics
mkdir -p backend/app/api/v1/health
mkdir -p backend/app/api/deps
mkdir -p backend/app/core
mkdir -p backend/app/models
mkdir -p backend/app/schemas
mkdir -p backend/app/services
mkdir -p backend/app/repositories
mkdir -p backend/app/tasks
mkdir -p backend/app/utils
mkdir -p backend/app/tests/api
mkdir -p backend/app/tests/services
mkdir -p backend/app/tests/models
mkdir -p backend/app/tests/conftest
mkdir -p backend/migrations/versions

# Create frontend directory structure
mkdir -p frontend/src/app/auth/login
mkdir -p frontend/src/app/auth/signup
mkdir -p frontend/src/app/auth/verify-email
mkdir -p frontend/src/app/auth/forgot-password
mkdir -p frontend/src/app/auth/reset-password
mkdir -p frontend/src/app/auth/otp
mkdir -p frontend/src/app/\(main\)/home
mkdir -p frontend/src/app/\(main\)/neighborhoods
mkdir -p frontend/src/app/\(main\)/posts
mkdir -p frontend/src/app/\(main\)/marketplace
mkdir -p frontend/src/app/\(main\)/businesses
mkdir -p frontend/src/app/\(main\)/events
mkdir -p frontend/src/app/\(main\)/safety
mkdir -p frontend/src/app/\(main\)/messaging
mkdir -p frontend/src/app/\(main\)/notifications
mkdir -p frontend/src/app/\(main\)/search
mkdir -p frontend/src/app/\(main\)/profile
mkdir -p frontend/src/app/\(main\)/settings
mkdir -p frontend/src/app/\(main\)/admin
mkdir -p frontend/src/app/\(main\)/moderator
mkdir -p frontend/src/app/\(main\)/bookmarks
mkdir -p frontend/src/app/api/auth
mkdir -p frontend/src/app/api/users
mkdir -p frontend/src/app/api/neighborhoods
mkdir -p frontend/src/app/api/posts
mkdir -p frontend/src/app/api/marketplace
mkdir -p frontend/src/app/api/businesses
mkdir -p frontend/src/app/api/events
mkdir -p frontend/src/app/api/safety
mkdir -p frontend/src/app/api/messaging
mkdir -p frontend/src/app/api/notifications
mkdir -p frontend/src/app/api/search
mkdir -p frontend/src/app/api/upload
mkdir -p frontend/src/components/ui
mkdir -p frontend/src/components/layout
mkdir -p frontend/src/components/posts
mkdir -p frontend/src/components/marketplace
mkdir -p frontend/src/components/businesses
mkdir -p frontend/src/components/events
mkdir -p frontend/src/components/safety
mkdir -p frontend/src/components/messaging
mkdir -p frontend/src/components/notifications
mkdir -p frontend/src/components/search
mkdir -p frontend/src/components/profile
mkdir -p frontend/src/components/maps
mkdir -p frontend/src/components/shared
mkdir -p frontend/src/components/forms
mkdir -p frontend/src/components/modals
mkdir -p frontend/src/components/admin
mkdir -p frontend/src/lib
mkdir -p frontend/src/hooks
mkdir -p frontend/src/stores
mkdir -p frontend/src/types
mkdir -p frontend/src/styles
mkdir -p frontend/src/config
mkdir -p frontend/src/providers
mkdir -p frontend/public/images
mkdir -p frontend/public/icons
mkdir -p frontend/public/fonts

# Create docker and CI/CD directories
mkdir -p docker/nginx
mkdir -p docker/postgres
mkdir -p docker/redis
mkdir -p .github/workflows
mkdir -p scripts
mkdir -p docs

# Create placeholder files
touch backend/requirements.txt
touch backend/Dockerfile
touch backend/.env.example
touch backend/alembic.ini
touch frontend/package.json
touch frontend/tsconfig.json
touch frontend/next.config.ts
touch frontend/tailwind.config.ts
touch frontend/postcss.config.mjs
touch frontend/.env.example
touch frontend/Dockerfile
touch docker/docker-compose.yml
touch docker/docker-compose.prod.yml
touch docker/nginx/nginx.conf
touch docker/nginx/default.conf
touch docker/postgres/init.sql
touch docker/redis/redis.conf
touch .github/workflows/ci.yml
touch .github/workflows/cd.yml
touch README.md

echo "Directory structure created successfully"
