"""
Smart topic detection for Reddit digest
Uses Azure OpenAI to understand user intent and map to subreddits
"""
import os
from openai import AzureOpenAI
from typing import List, Dict

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

# Comprehensive subreddit mapping for various topics
SUBREDDIT_MAPPINGS = {
    # Technology & AI
    "ai": ["MachineLearning", "Singularity", "artificial", "LocalLLaMA"],
    "machine learning": ["MachineLearning", "deeplearning", "artificial"],
    "technology": ["technology", "technews", "gadgets", "Futurology"],
    "programming": ["programming", "learnprogramming", "python", "javascript"],
    "cybersecurity": ["cybersecurity", "netsec", "Malware", "AskNetsec"],
    "data science": ["datascience", "MachineLearning", "statistics"],

    # News & Current Events
    "world news": ["worldnews", "news", "GlobalTalk"],
    "india": ["india", "IndiaTech", "IndiaSpeaks", "IndiaNews"],
    "usa": ["news", "politics", "uspolitics"],
    "business": ["business", "economics", "stocks", "investing"],
    "politics": ["politics", "worldpolitics", "NeutralPolitics"],

    # Travel & Places
    "travel": ["travel", "backpacking", "solotravel", "TravelHacks"],
    "india travel": ["IndiaTourism", "IndiaTravel", "incredibleindia"],
    "udaipur": ["udaipur", "india", "IndiaTourism"],
    "rajasthan": ["rajasthan", "india", "IndiaTourism"],
    "europe travel": ["travel", "solotravel", "europeantravel"],

    # Lifestyle & Entertainment
    "food": ["food", "Cooking", "recipes", "IndianFood"],
    "fitness": ["Fitness", "bodyweightfitness", "running"],
    "gaming": ["gaming", "Games", "pcgaming"],
    "movies": ["movies", "MovieSuggestions", "TrueFilm"],
    "music": ["Music", "listentothis", "LetsTalkMusic"],
    "books": ["books", "suggestmeabook", "Fantasy"],

    # Finance & Crypto
    "cryptocurrency": ["CryptoCurrency", "Bitcoin", "ethereum"],
    "investing": ["investing", "stocks", "IndiaInvestments"],
    "personal finance": ["personalfinance", "financialindependence"],

    # Science & Education
    "science": ["science", "AskScience", "EverythingScience"],
    "space": ["space", "SpaceX", "nasa", "Astronomy"],
    "health": ["Health", "HealthIT", "nutrition"],

    # Startups & Entrepreneurship
    "startups": ["startups", "Entrepreneur", "smallbusiness"],
    "india startups": ["IndianStartups", "india", "IndiaTech"],

    # General Daily News
    "daily news": ["news", "worldnews", "technews", "business"],
    "everything": ["news", "worldnews", "technology", "science", "business"]
}

def detect_topic_and_subreddits(user_query: str) -> Dict[str, any]:
    """
    Uses AI to understand the user's query and map to appropriate subreddits

    Args:
        user_query: Natural language query from user

    Returns:
        Dictionary with detected_topic, subreddits, and confidence
    """

    # Create a prompt for GPT to analyze the query
    subreddit_list = "\n".join([f"- {k}: {v}" for k, v in SUBREDDIT_MAPPINGS.items()])

    prompt = f"""Analyze this user query and determine what topic they're interested in.

User Query: "{user_query}"

Available Topics and their Subreddits:
{subreddit_list}

Instructions:
1. Identify the main topic/intent from the user query
2. Select the most relevant topic from the list above
3. If the query mentions specific locations (like "Udaipur", "India"), prioritize location-specific subreddits
4. For travel queries, detect the destination and include relevant location subreddits
5. For general news, use "daily news" or "everything"

Respond in JSON format only:
{{
    "detected_topic": "the topic key from the list",
    "reasoning": "brief explanation of why this topic matches",
    "additional_subreddits": ["any extra subreddits not in the default list that would be relevant"]
}}

Examples:
Query: "What's happening in AI today?"
Response: {{"detected_topic": "ai", "reasoning": "User wants AI news", "additional_subreddits": []}}

Query: "I want to travel to Udaipur, give me an itinerary"
Response: {{"detected_topic": "india travel", "reasoning": "User wants travel info for Udaipur in India", "additional_subreddits": ["udaipur", "rajasthan"]}}

Query: "What's the latest news in India?"
Response: {{"detected_topic": "india", "reasoning": "User wants news from India", "additional_subreddits": []}}

Now analyze the user's query."""

    try:
        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            messages=[
                {"role": "system", "content": "You are a helpful assistant that analyzes user queries and maps them to relevant Reddit topics and subreddits. Always respond in valid JSON format."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=300
        )

        result_text = response.choices[0].message.content.strip()

        # Parse JSON response
        import json
        result = json.loads(result_text)

        detected_topic = result.get("detected_topic", "technology")
        additional_subs = result.get("additional_subreddits", [])

        # Get subreddits from mapping
        base_subreddits = SUBREDDIT_MAPPINGS.get(detected_topic, ["news", "worldnews"])

        # Combine with additional subreddits (remove duplicates)
        all_subreddits = list(set(base_subreddits + additional_subs))

        # Limit to top 5 subreddits to avoid too many API calls
        final_subreddits = all_subreddits[:5]

        return {
            "detected_topic": detected_topic,
            "subreddits": final_subreddits,
            "reasoning": result.get("reasoning", ""),
            "confidence": "high"
        }

    except Exception as e:
        # Fallback: simple keyword matching with word boundaries
        import re
        query_lower = user_query.lower()

        # Special cases first (more specific matches)
        if any(word in query_lower for word in ["daily news", "everything", "complete", "all news", "news summary"]):
            return {
                "detected_topic": "daily news",
                "subreddits": ["news", "worldnews", "technology", "science", "business"][:5],
                "reasoning": "Daily/comprehensive news request",
                "confidence": "high"
            }

        # Check for keywords with word boundaries
        matches = []
        for topic, subs in SUBREDDIT_MAPPINGS.items():
            # Use word boundary matching to avoid partial matches like "ai" in "daily"
            if re.search(r'\b' + re.escape(topic) + r'\b', query_lower):
                matches.append((topic, subs, len(topic)))

        # Return the longest matching topic (more specific)
        if matches:
            matches.sort(key=lambda x: x[2], reverse=True)
            best_match = matches[0]
            return {
                "detected_topic": best_match[0],
                "subreddits": best_match[1][:5],
                "reasoning": f"Keyword match for '{best_match[0]}'",
                "confidence": "medium"
            }

        # Default fallback
        return {
            "detected_topic": "general news",
            "subreddits": ["news", "worldnews", "technology"],
            "reasoning": "No specific topic detected, using general news",
            "confidence": "low"
        }


def get_subreddits_for_query(user_query: str) -> List[str]:
    """
    Simplified function that returns just the subreddit list
    """
    result = detect_topic_and_subreddits(user_query)
    return result["subreddits"]
