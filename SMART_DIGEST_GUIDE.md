# 🌟 Smart Reddit Digest - User Guide

## What's New?

Your Reddit Digest MCP Server now has **AI-powered intelligent topic detection**! Just ask naturally and it will automatically figure out what subreddits to fetch from.

## New Tool: `smart_reddit_digest`

### How It Works

1. **You ask naturally** - No need to specify subreddits or topics
2. **AI detects intent** - Uses Azure OpenAI to understand what you want
3. **Fetches from right places** - Automatically selects relevant subreddits
4. **Generates digest** - Summarizes posts and creates a PDF

## Example Queries

### AI & Technology
```
"What's happening in AI today?"
"Latest machine learning news"
"I want to know about AI developments"
```
→ Fetches from: r/MachineLearning, r/Singularity, r/artificial, r/LocalLLaMA

### Travel
```
"I want to travel to Udaipur, give me an itinerary"
"Best places to visit in Rajasthan"
"Travel tips for India"
```
→ Fetches from: r/udaipur, r/rajasthan, r/india, r/IndiaTourism

### News
```
"What's the latest news in India?"
"Give me today's news"
"What's happening in the world?"
```
→ Fetches from: r/india, r/IndiaTech, r/IndiaSpeaks, r/IndiaNews

### Tech News
```
"Latest tech news"
"Technology updates today"
"Programming trends"
```
→ Fetches from: r/technology, r/technews, r/programming

### Business & Finance
```
"Cryptocurrency news"
"Stock market updates"
"Startup news from India"
```
→ Fetches from relevant business/crypto/startup subreddits

### Lifestyle
```
"Best recipes today"
"Fitness tips"
"Latest gaming news"
```
→ Fetches from r/food, r/Fitness, r/gaming

### Daily Everything
```
"Give me a daily news summary"
"Everything happening today"
"Complete news roundup"
```
→ Fetches from: r/news, r/worldnews, r/technology, r/science, r/business

## How to Use in Claude Desktop

### Simple Natural Language
Just ask naturally:
```
Give me news about AI and machine learning
```

```
I'm planning a trip to Udaipur, what should I know?
```

```
What's happening in India today?
```

### Formal Tool Call
Or use it explicitly:
```
Use smart_reddit_digest with query "AI news today"
```

## What You Get

Every digest includes:

1. **🤖 Smart Detection Info**
   - Your original query
   - What topic was detected
   - AI's reasoning
   - Which subreddits it fetched from

2. **📰 Summarized Posts**
   - Top posts from each subreddit
   - AI-generated summaries
   - Organized by subreddit

3. **📄 PDF Report**
   - Saved to `/Users/facets/Documents/basic-mcp-server/output/`
   - Professional formatting
   - Includes all summaries

## Supported Topics

The smart detector knows about:

### Technology
- AI, Machine Learning, Data Science
- Programming, Coding
- Cybersecurity
- General Technology, Gadgets

### News & Current Events
- World News
- India News
- USA News
- Business News
- Politics

### Travel & Places
- General Travel
- India Tourism
- Specific cities (Udaipur, Delhi, etc.)
- Europe Travel
- Solo Travel, Backpacking

### Finance
- Cryptocurrency
- Stock Market
- Investing
- Personal Finance
- India Investing

### Lifestyle
- Food, Cooking, Recipes
- Fitness, Health
- Gaming
- Movies, Music
- Books

### Science & Education
- Science
- Space, Astronomy
- Health

### Business
- Startups
- Entrepreneurship
- India Startups

## Comparison with Other Tools

| Tool | Use When |
|------|----------|
| `smart_reddit_digest` | 🌟 Natural queries, don't know exact subreddits |
| `reddit_digest_by_topic` | You want predefined topics (ai, programming, etc.) |
| `reddit_digest_by_subreddits` | You know exactly which subreddits you want |

## Examples for Different Scenarios

### Scenario 1: Research
```
"Latest research in machine learning"
"Recent developments in quantum computing"
```

### Scenario 2: Travel Planning
```
"Best time to visit Udaipur"
"Backpacking through Europe tips"
"Solo travel safety tips"
```

### Scenario 3: Stay Updated
```
"Daily tech news"
"What's trending in India?"
"Cryptocurrency market today"
```

### Scenario 4: Hobby & Interest
```
"New gaming releases"
"Vegetarian recipe ideas"
"Best sci-fi books recommendations"
```

### Scenario 5: Professional
```
"Startup funding news"
"Programming best practices"
"Cybersecurity threats this week"
```

## Smart Features

### 1. Location Detection
Mentions "Udaipur" → Adds r/udaipur, r/rajasthan
Mentions "India" → Adds India-specific subreddits

### 2. Intent Understanding
"I want to travel" → Uses travel subreddits
"Latest news" → Uses news subreddits
"How to..." → Uses educational/help subreddits

### 3. Automatic Fallback
Can't detect topic? → Defaults to general news
Misspelled or unclear? → Uses closest match

## Sending to Slack

Add `send_to_slack: true` to send the PDF to your configured Slack channel:

```
Use smart_reddit_digest with query "AI news" and send_to_slack true
```

## Tips for Best Results

1. **Be specific about location**
   - Good: "Travel tips for Udaipur"
   - Better: "Best restaurants in Udaipur"

2. **Mention time if relevant**
   - "Latest AI news"
   - "Today's cryptocurrency updates"

3. **Include context for better detection**
   - Instead of: "programming"
   - Try: "latest programming trends and best practices"

4. **Combine topics**
   - "AI and machine learning news from India"
   - "Startup and business news today"

## Behind the Scenes

The smart detector:
1. Sends your query to Azure OpenAI (GPT-4)
2. GPT-4 analyzes and extracts intent
3. Maps to 50+ pre-configured topic → subreddit combinations
4. Can add custom subreddits for specific locations/topics
5. Limits to top 5 most relevant subreddits to avoid overload

## Viewing Results

PDFs are saved to:
```
/Users/facets/Documents/basic-mcp-server/output/
```

View the latest:
```bash
open /Users/facets/Documents/basic-mcp-server/output/reddit_digest_*.pdf
```

List all digests:
```bash
ls -lth /Users/facets/Documents/basic-mcp-server/output/
```

## What's Next?

Try these example queries:

1. **"What's trending in AI?"**
2. **"I want to visit Udaipur, suggest an itinerary"**
3. **"Latest news from India"**
4. **"Cryptocurrency updates today"**
5. **"Give me a complete daily news summary"**
6. **"Best programming practices and trends"**
7. **"Startup funding news from India"**
8. **"Travel tips for solo female travelers"**

The more specific you are, the better the results!

---

**Ready to try it?** Just restart Claude Desktop and start asking naturally! 🚀
