#!/usr/bin/env python3
"""
MCP Server for Reddit Digest
Implements the Model Context Protocol for Claude Desktop integration
"""
import asyncio
import logging
from typing import Any
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from mcp_server.tools.reddit_digest.reddit_fetcher import fetch_subreddit_posts, fetch_from_subreddits
from mcp_server.core.summarizer import summarize_posts
from mcp_server.tools.reddit_digest.markdown_generator import generate_markdown
from mcp_server.tools.reddit_digest.pdf_generator import save_pdf_from_markdown
from mcp_server.core.slack_notifiers import send_pdf_to_slack
from mcp_server.core.topic_detector import detect_topic_and_subreddits

from dotenv import load_dotenv
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("reddit-digest-mcp")

# Create server instance
server = Server("reddit-digest")

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """
    List available tools.
    Each tool specifies its arguments using JSON Schema validation.
    """
    return [
        Tool(
            name="reddit_digest_by_topic",
            description="Fetch and summarize Reddit posts by topic (ai, cybersecurity, tech update, programming, startups). Returns a digest with summaries and generates a PDF report.",
            inputSchema={
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Topic to fetch posts about. Options: 'ai', 'cybersecurity', 'tech update', 'programming', 'startups'",
                        "enum": ["ai", "cybersecurity", "tech update", "programming", "startups"]
                    },
                    "send_to_slack": {
                        "type": "boolean",
                        "description": "Whether to send the PDF to Slack (requires SLACK_BOT_TOKEN and SLACK_CHANNEL_ID in .env)",
                        "default": False
                    }
                },
                "required": ["topic"]
            },
        ),
        Tool(
            name="reddit_digest_by_subreddits",
            description="Fetch and summarize Reddit posts from specific subreddits. Returns a digest with summaries and generates a PDF report.",
            inputSchema={
                "type": "object",
                "properties": {
                    "subreddits": {
                        "type": "string",
                        "description": "Comma-separated list of subreddit names (without 'r/'). Example: 'MachineLearning, programming, technology'",
                    },
                    "send_to_slack": {
                        "type": "boolean",
                        "description": "Whether to send the PDF to Slack (requires SLACK_BOT_TOKEN and SLACK_CHANNEL_ID in .env)",
                        "default": False
                    }
                },
                "required": ["subreddits"]
            },
        ),
        Tool(
            name="hello",
            description="A simple test tool that echoes back a greeting message.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name to greet",
                    }
                },
                "required": ["name"]
            },
        ),
        Tool(
            name="smart_reddit_digest",
            description="🌟 SMART TOOL: Automatically detects what you're asking for and fetches relevant Reddit posts. Just ask naturally! Examples: 'I want news about AI', 'Travel itinerary for Udaipur', 'What's happening in India?', 'Latest tech news', 'Daily news summary'",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Your natural language query. Examples: 'AI news', 'travel to Udaipur', 'India news', 'cryptocurrency updates', 'programming trends', 'daily news summary'",
                    },
                    "send_to_slack": {
                        "type": "boolean",
                        "description": "Whether to send the PDF to Slack",
                        "default": False
                    }
                },
                "required": ["query"]
            },
        ),
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[TextContent]:
    """
    Handle tool execution requests.
    Tools can fetch Reddit data, generate summaries, and create PDF reports.
    """
    try:
        if name == "hello":
            name_arg = arguments.get("name", "World") if arguments else "World"
            return [
                TextContent(
                    type="text",
                    text=f"Hello, {name_arg}! 👋 Reddit Digest MCP Server is running."
                )
            ]

        elif name == "reddit_digest_by_topic":
            topic = arguments.get("topic", "tech update")
            send_to_slack_flag = arguments.get("send_to_slack", False)

            logger.info(f"Fetching Reddit posts for topic: {topic}")

            # Step 1: Fetch posts
            posts = fetch_subreddit_posts(topic=topic)

            if not posts:
                return [TextContent(
                    type="text",
                    text=f"❌ No posts found for topic: {topic}"
                )]

            # Step 2: Summarize using OpenAI
            logger.info(f"Summarizing {len(posts)} posts...")
            summaries = summarize_posts(posts)

            # Step 3: Generate Markdown and PDF
            markdown_text = generate_markdown(topic, summaries)
            _, pdf_path = save_pdf_from_markdown(markdown_text, topic)

            logger.info(f"Generated digest at: {pdf_path}")

            # Step 4: Optionally send to Slack
            slack_status = ""
            if send_to_slack_flag:
                success = send_pdf_to_slack(pdf_path, title=f"Reddit Digest: {topic}")
                slack_status = "\n✅ PDF sent to Slack!" if success else "\n⚠️ Failed to send to Slack"

            return [
                TextContent(
                    type="text",
                    text=f"✅ **Reddit Digest Generated for: {topic}**\n\n{markdown_text}\n\n📄 PDF saved to: `{pdf_path}`{slack_status}"
                )
            ]

        elif name == "reddit_digest_by_subreddits":
            subreddits = arguments.get("subreddits", "technology")
            send_to_slack_flag = arguments.get("send_to_slack", False)

            logger.info(f"Fetching Reddit posts from: {subreddits}")

            # Step 1: Fetch posts from specific subreddits
            posts = fetch_from_subreddits(subreddits)

            if not posts:
                return [TextContent(
                    type="text",
                    text=f"❌ No posts found for subreddits: {subreddits}"
                )]

            # Step 2: Summarize
            logger.info(f"Summarizing {len(posts)} posts...")
            summaries = summarize_posts(posts)

            # Step 3: Generate digest
            markdown_text = generate_markdown(subreddits, summaries)
            _, pdf_path = save_pdf_from_markdown(markdown_text, subreddits)

            logger.info(f"Generated digest at: {pdf_path}")

            # Step 4: Optionally send to Slack
            slack_status = ""
            if send_to_slack_flag:
                success = send_pdf_to_slack(pdf_path, title=f"Reddit Digest: {subreddits}")
                slack_status = "\n✅ PDF sent to Slack!" if success else "\n⚠️ Failed to send to Slack"

            return [
                TextContent(
                    type="text",
                    text=f"✅ **Reddit Digest Generated for: {subreddits}**\n\n{markdown_text}\n\n📄 PDF saved to: `{pdf_path}`{slack_status}"
                )
            ]

        elif name == "smart_reddit_digest":
            query = arguments.get("query", "")
            send_to_slack_flag = arguments.get("send_to_slack", False)

            logger.info(f"🤖 Smart digest request: {query}")

            # Step 1: Use AI to detect topic and subreddits
            detection_result = detect_topic_and_subreddits(query)
            detected_topic = detection_result["detected_topic"]
            subreddits_list = detection_result["subreddits"]
            reasoning = detection_result["reasoning"]

            logger.info(f"🎯 Detected topic: {detected_topic}")
            logger.info(f"📍 Subreddits: {subreddits_list}")
            logger.info(f"💭 Reasoning: {reasoning}")

            # Convert list to comma-separated string
            subreddits = ", ".join(subreddits_list)

            # Step 2: Fetch posts from detected subreddits
            posts = fetch_from_subreddits(subreddits)

            if not posts:
                return [TextContent(
                    type="text",
                    text=f"❌ No posts found for query: '{query}'\n\nDetected topic: {detected_topic}\nTried subreddits: {subreddits}"
                )]

            # Step 3: Summarize
            logger.info(f"Summarizing {len(posts)} posts...")
            summaries = summarize_posts(posts)

            # Step 4: Generate digest with smart title
            title = f"{detected_topic}_{query.replace(' ', '_')[:30]}"
            markdown_text = generate_markdown(title, summaries)

            # Add AI detection info to the top of the markdown
            smart_header = f"🤖 **Smart Detection Result**\n"
            smart_header += f"- **Your Query:** {query}\n"
            smart_header += f"- **Detected Topic:** {detected_topic}\n"
            smart_header += f"- **Reasoning:** {reasoning}\n"
            smart_header += f"- **Fetched from:** {subreddits}\n\n---\n\n"

            markdown_with_header = smart_header + markdown_text

            _, pdf_path = save_pdf_from_markdown(markdown_with_header, title)

            logger.info(f"Generated smart digest at: {pdf_path}")

            # Step 5: Optionally send to Slack
            slack_status = ""
            if send_to_slack_flag:
                success = send_pdf_to_slack(pdf_path, title=f"Smart Reddit Digest: {query}")
                slack_status = "\n✅ PDF sent to Slack!" if success else "\n⚠️ Failed to send to Slack"

            return [
                TextContent(
                    type="text",
                    text=f"✅ **Smart Reddit Digest Generated**\n\n{markdown_with_header}\n\n📄 PDF saved to: `{pdf_path}`{slack_status}"
                )
            ]

        else:
            return [
                TextContent(
                    type="text",
                    text=f"❌ Unknown tool: {name}"
                )
            ]

    except Exception as e:
        logger.error(f"Error executing tool {name}: {e}", exc_info=True)
        return [
            TextContent(
                type="text",
                text=f"❌ Error executing {name}: {str(e)}"
            )
        ]

async def main():
    """Main entry point for the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        logger.info("Reddit Digest MCP Server starting...")
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="reddit-digest",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
