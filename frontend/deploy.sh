#!/bin/bash
set -e

echo "Building Memory Pool frontend for Cloudflare Pages..."
npm run build

echo ""
echo "Deploying to Cloudflare Pages..."
npx wrangler pages deploy .svelte-kit/cloudflare --project-name=memory-pool --commit-dirty=true

echo ""
echo "Deployment complete!"
echo "Your app will be available at: https://memory-pool.pages.dev"
