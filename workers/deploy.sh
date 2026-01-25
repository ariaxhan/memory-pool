#!/bin/bash
set -e

echo "=== Memory Pool Workers Backend Deployment ==="
echo ""

# Check if logged in
echo "1. Checking Cloudflare authentication..."
npx wrangler whoami || (echo "Not logged in. Run: npx wrangler login" && exit 1)

# Create D1 database if needed
echo ""
echo "2. Creating D1 database (if not exists)..."
DB_OUTPUT=$(npx wrangler d1 create memory-pool-db 2>&1 || true)

if echo "$DB_OUTPUT" | grep -q "database_id"; then
  DB_ID=$(echo "$DB_OUTPUT" | grep "database_id" | sed 's/.*database_id = "\([^"]*\)".*/\1/')
  echo "Database created with ID: $DB_ID"

  # Update wrangler.toml with database ID
  if [ -n "$DB_ID" ]; then
    sed -i '' "s/database_id = \"\"/database_id = \"$DB_ID\"/" wrangler.toml
    echo "Updated wrangler.toml with database ID"
  fi
elif echo "$DB_OUTPUT" | grep -q "already exists"; then
  echo "Database already exists"
else
  echo "$DB_OUTPUT"
fi

# Apply schema
echo ""
echo "3. Applying database schema..."
npx wrangler d1 execute memory-pool-db --file=schema.sql --remote

# Install dependencies
echo ""
echo "4. Installing dependencies..."
npm install

# Deploy
echo ""
echo "5. Deploying Workers..."
npx wrangler deploy

echo ""
echo "=== Deployment Complete ==="
echo "Your API will be available at the URL shown above."
echo ""
echo "Next steps:"
echo "1. Update frontend/.env with the Workers URL"
echo "2. Redeploy frontend: cd ../frontend && ./deploy.sh"
