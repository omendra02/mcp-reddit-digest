# Claude Desktop Integration Guide

This guide will help you integrate the Reddit Digest MCP Server with Claude Desktop.

## Prerequisites

1. **Claude Desktop** installed on your system
2. **Python 3.8+** installed
3. **API Credentials**:
   - Reddit API credentials ([Get them here](https://www.reddit.com/prefs/apps))
   - Azure OpenAI API access
   - Slack Bot Token (optional, for sending PDFs to Slack)

## Step 1: Install Dependencies

```bash
cd /Users/facets/Documents/basic-mcp-server

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-mcp.txt
```

## Step 2: Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# Reddit API
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USERNAME=your_username
REDDIT_PASSWORD=your_password
USER_AGENT=RedditDigestMCP/1.0

# Azure OpenAI
AZURE_OPENAI_KEY=your_openai_key
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com
AZURE_OPENAI_DEPLOYMENT=your_deployment_name

# Slack (Optional)
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
SLACK_CHANNEL_ID=C1234567890
```

## Step 3: Test the MCP Server Locally

Before integrating with Claude Desktop, test the server:

```bash
# Make sure you're in the project directory
cd /Users/facets/Documents/basic-mcp-server

# Run the MCP server
python -m mcp_server.mcp_main
```

The server should start and wait for stdio input. If there are no errors, press `Ctrl+C` to stop.

## Step 4: Configure Claude Desktop

### Find Your Claude Desktop Config File

The location depends on your OS:

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

### Add the Server Configuration

Edit the config file and add the `reddit-digest` server:

```json
{
  "mcpServers": {
    "reddit-digest": {
      "command": "python",
      "args": [
        "-m",
        "mcp_server.mcp_main"
      ],
      "cwd": "/Users/facets/Documents/basic-mcp-server"
    }
  }
}
```

**Important Notes:**
- Update the `cwd` path to match your actual project location
- If using a virtual environment, you may need to use the full path to the Python executable:
  ```json
  "command": "/Users/facets/Documents/basic-mcp-server/venv/bin/python"
  ```
- Environment variables will be read from your `.env` file automatically

### Alternative: Using Environment Variables in Config

If you prefer not to use a `.env` file, you can add environment variables directly:

```json
{
  "mcpServers": {
    "reddit-digest": {
      "command": "python",
      "args": ["-m", "mcp_server.mcp_main"],
      "cwd": "/Users/facets/Documents/basic-mcp-server",
      "env": {
        "REDDIT_CLIENT_ID": "your_reddit_client_id",
        "REDDIT_CLIENT_SECRET": "your_reddit_client_secret",
        "REDDIT_USERNAME": "your_reddit_username",
        "REDDIT_PASSWORD": "your_reddit_password",
        "USER_AGENT": "RedditDigestMCP/1.0",
        "AZURE_OPENAI_KEY": "your_azure_openai_key",
        "AZURE_OPENAI_API_VERSION": "2024-02-15-preview",
        "AZURE_OPENAI_ENDPOINT": "https://your-resource.openai.azure.com",
        "AZURE_OPENAI_DEPLOYMENT": "your_deployment_name",
        "SLACK_BOT_TOKEN": "xoxb-your-slack-bot-token",
        "SLACK_CHANNEL_ID": "C1234567890"
      }
    }
  }
}
```

## Step 5: Restart Claude Desktop

1. Quit Claude Desktop completely
2. Reopen Claude Desktop
3. The Reddit Digest tools should now be available

## Step 6: Test in Claude Desktop

Try these prompts in Claude Desktop:

### Test 1: Hello Tool
```
Use the hello tool to test if the Reddit Digest server is working
```

### Test 2: Fetch AI News
```
Use the reddit_digest_by_topic tool to fetch the latest AI news
```

### Test 3: Custom Subreddits
```
Use the reddit_digest_by_subreddits tool to get posts from "MachineLearning, programming"
```

### Test 4: With Slack Integration
```
Use the reddit_digest_by_topic tool to fetch cybersecurity news and send it to Slack
```

## Available Tools

### 1. `hello`
Simple test tool to verify the server is running.

**Parameters:**
- `name` (string): Name to greet

### 2. `reddit_digest_by_topic`
Fetch and summarize Reddit posts by predefined topic.

**Parameters:**
- `topic` (string): One of: "ai", "cybersecurity", "tech update", "programming", "startups"
- `send_to_slack` (boolean, optional): Send PDF to Slack

### 3. `reddit_digest_by_subreddits`
Fetch and summarize Reddit posts from specific subreddits.

**Parameters:**
- `subreddits` (string): Comma-separated list of subreddit names (e.g., "MachineLearning, technology")
- `send_to_slack` (boolean, optional): Send PDF to Slack

## Troubleshooting

### Server Not Appearing in Claude Desktop

1. **Check the config file syntax**: Ensure valid JSON (no trailing commas)
2. **Verify paths**: Make sure `cwd` points to the correct directory
3. **Check Python path**: If using a virtual environment, use the full path to Python
4. **View logs**: Check Claude Desktop logs for errors

### Environment Variables Not Loading

1. **Check `.env` file**: Ensure it's in the project root
2. **Use absolute paths**: In the config file, use absolute paths
3. **Add env to config**: Add environment variables directly to the config file

### Reddit API Errors

1. **Verify credentials**: Check your Reddit API credentials at https://www.reddit.com/prefs/apps
2. **Rate limiting**: Reddit has rate limits; wait a few minutes if you hit them
3. **User agent**: Make sure USER_AGENT is set to a unique value

### OpenAI Errors

1. **Check Azure endpoint**: Ensure AZURE_OPENAI_ENDPOINT is correct
2. **Verify deployment**: Confirm AZURE_OPENAI_DEPLOYMENT matches your deployment name
3. **API version**: Use a valid API version (e.g., "2024-02-15-preview")

### PDF Generation Issues

1. **Check output directory**: Ensure `output/` directory exists
2. **Permissions**: Verify write permissions in the project directory
3. **ReportLab**: Make sure `reportlab` is installed

### Finding Logs

**macOS:**
```bash
# View Claude Desktop logs
tail -f ~/Library/Logs/Claude/mcp*.log
```

**Windows:**
```
%LOCALAPPDATA%\Claude\logs\
```

## Next Steps

1. **Customize topics**: Edit `mcp_server/tools/reddit_digest/reddit_fetcher.py` to add more topic mappings
2. **Adjust summaries**: Modify `mcp_server/core/summarizer.py` to change summarization behavior
3. **Customize PDF styling**: Edit `mcp_server/tools/reddit_digest/style.css` for PDF appearance
4. **Add more tools**: Extend `mcp_main.py` with additional MCP tools

## Keeping Both Servers

You can run both the FastAPI server (for HTTP access) and the MCP server (for Claude Desktop):

- **MCP Server**: Use `python -m mcp_server.mcp_main` (for Claude Desktop)
- **FastAPI Server**: Use `uvicorn mcp_server.main:app --reload` (for HTTP/REST API access)

They share the same core functionality but have different interfaces.
