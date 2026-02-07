# =====================
# Builder stage
# =====================
FROM node:20-bullseye AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install ALL dependencies (important!)
RUN npm ci

# Copy source code
COPY . .

# Build Next.js app
RUN npm run build


# =====================
# Production stage
# =====================
FROM node:20-bullseye AS runner

WORKDIR /app
ENV NODE_ENV=production

# Copy only needed files
COPY --from=builder /app/package*.json ./
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/next.config.js ./next.config.js

EXPOSE 3000

CMD ["npm", "start"]
