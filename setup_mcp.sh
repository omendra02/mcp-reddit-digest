#!/bin/bash

# Setup script for Reddit Digest MCP Server
# This script helps you set up and test the MCP server for Claude Desktop

set -e

echo "🚀 Reddit Digest MCP Server Setup"
echo "=================================="
echo ""

# Check Python version
echo "📋 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Found Python $PYTHON_VERSION"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
if [ -f "requirements-mcp.txt" ]; then
    pip install -r requirements-mcp.txt
    echo "✅ Dependencies installed"
else
    echo "❌ requirements-mcp.txt not found"
    exit 1
fi
echo ""

# Check for .env file
echo "🔐 Checking environment variables..."
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo ""
    echo "Please create a .env file with the following variables:"
    echo "  REDDIT_CLIENT_ID=your_client_id"
    echo "  REDDIT_CLIENT_SECRET=your_client_secret"
    echo "  REDDIT_USERNAME=your_username"
    echo "  REDDIT_PASSWORD=your_password"
    echo "  USER_AGENT=RedditDigestMCP/1.0"
    echo "  AZURE_OPENAI_KEY=your_openai_key"
    echo "  AZURE_OPENAI_API_VERSION=2024-02-15-preview"
    echo "  AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com"
    echo "  AZURE_OPENAI_DEPLOYMENT=your_deployment_name"
    echo ""
    echo "Optional (for Slack integration):"
    echo "  SLACK_BOT_TOKEN=xoxb-your-slack-bot-token"
    echo "  SLACK_CHANNEL_ID=C1234567890"
    echo ""
    read -p "Press Enter to continue anyway, or Ctrl+C to exit..."
else
    echo "✅ .env file found"
fi
echo ""

# Create output directory
echo "📁 Creating output directory..."
mkdir -p output
echo "✅ Output directory ready"
echo ""

# Test MCP server
echo "🧪 Testing MCP server..."
echo "This will start the server briefly. Press Ctrl+C if it hangs."
echo ""

timeout 5 python3 -m mcp_server.mcp_main 2>&1 | head -n 10 || true

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Configure Claude Desktop (see CLAUDE_DESKTOP_SETUP.md)"
echo "2. Add this to your Claude Desktop config:"
echo ""
echo "   {"
echo "     \"mcpServers\": {"
echo "       \"reddit-digest\": {"
echo "         \"command\": \"$(pwd)/venv/bin/python3\","
echo "         \"args\": [\"-m\", \"mcp_server.mcp_main\"],"
echo "         \"cwd\": \"$(pwd)\""
echo "       }"
echo "     }"
echo "   }"
echo ""
echo "3. Restart Claude Desktop"
echo "4. Test with: 'Use the hello tool to test the Reddit Digest server'"
echo ""
