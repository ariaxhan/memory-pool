# Cloudflare MCP Servers Setup

Set up Cloudflare MCP servers to help Claude assist with Cloudflare development.

---

## Relevant Servers for Memory Pool

For developing on Cloudflare, these MCP servers are most useful:

| Server | URL | Purpose |
|--------|-----|---------|
| **Workers Bindings** | `https://bindings.mcp.cloudflare.com/mcp` | Manage Workers bindings (D1, R2, KV) |
| **Workers Builds** | `https://builds.mcp.cloudflare.com/mcp` | Build and deploy Workers |
| **Documentation** | `https://docs.mcp.cloudflare.com/mcp` | Access Cloudflare docs |
| **Observability** | `https://observability.mcp.cloudflare.com/mcp` | View logs and analytics |
| **Browser Rendering** | `https://browser.mcp.cloudflare.com/mcp` | Test rendered pages |

---

## Installation

### 1. Install mcp-remote
```bash
npm install -g mcp-remote
```

### 2. Find Your Claude Config File

**macOS**:
```bash
# Check both locations
ls ~/Library/Application\ Support/Claude/claude_desktop_config.json
# or
ls ~/.claude/claude_desktop_config.json
```

**Location**: Usually `~/Library/Application Support/Claude/claude_desktop_config.json`

### 3. Add Cloudflare Servers to Config

Open the config file and add:

```json
{
  "mcpServers": {
    "cloudflare-workers": {
      "command": "npx",
      "args": ["mcp-remote", "https://bindings.mcp.cloudflare.com/mcp"]
    },
    "cloudflare-docs": {
      "command": "npx",
      "args": ["mcp-remote", "https://docs.mcp.cloudflare.com/mcp"]
    },
    "cloudflare-observability": {
      "command": "npx",
      "args": ["mcp-remote", "https://observability.mcp.cloudflare.com/mcp"]
    },
    "cloudflare-builds": {
      "command": "npx",
      "args": ["mcp-remote", "https://builds.mcp.cloudflare.com/mcp"]
    }
  }
}
```

**If you already have MCP servers configured**, add the Cloudflare entries to your existing `mcpServers` object.

### 4. Restart Claude Desktop

**macOS**: Cmd+R or quit and reopen

### 5. Authenticate

When Claude restarts, a browser window will open for OAuth authentication:
1. Log in to your Cloudflare account
2. Authorize the MCP servers
3. Return to Claude

---

## Testing

After setup, test with:
- "Can you show me Cloudflare Workers documentation for D1 databases?"
- "What bindings are available in my Cloudflare account?"
- "Help me deploy a Worker to Cloudflare"

---

## Authentication (If Needed)

Some servers require API tokens with specific permissions. Create at:
https://dash.cloudflare.com/profile/api-tokens

**Required Permissions** (depends on server):
- Workers Scripts: Read/Edit
- Account Settings: Read
- Account Analytics: Read
- D1: Read/Edit
- R2: Read/Edit

---

## Troubleshooting

### "Command not found: npx"
```bash
# Install Node.js if not installed
brew install node
```

### "Authentication failed"
1. Check you're logged into Cloudflare dashboard
2. Verify API token has correct permissions
3. Try re-authorizing in Claude settings

### "Server not responding"
1. Check your internet connection
2. Verify server URL is correct
3. Try restarting Claude Desktop

---

## Manual Configuration (Alternative)

If `mcp-remote` doesn't work, you can install Cloudflare's MCP server locally:

```bash
git clone https://github.com/cloudflare/mcp-server-cloudflare
cd mcp-server-cloudflare
npm install
npm run build
```

Then configure Claude to point to the local installation.

---

## Next Steps

Once MCP servers are configured:
1. Ask Claude to help set up Workers project
2. Configure D1 database schema
3. Deploy frontend to Cloudflare Pages
4. Build Workers API with Claude's help

---

## Sources

- [Cloudflare MCP Servers Documentation](https://developers.cloudflare.com/agents/model-context-protocol/mcp-servers-for-cloudflare/)
- [Building MCP Servers on Cloudflare](https://mcpservers.org/claude-skills/cloudflare/building-mcp-server-on-cloudflare)
- [Cloudflare MCP GitHub Repository](https://github.com/cloudflare/mcp-server-cloudflare)
- [Testing Remote MCP Servers](https://developers.cloudflare.com/agents/guides/test-remote-mcp-server/)
