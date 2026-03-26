"""LinkedIn AI Post Commenter Agent.

Uses the Claude Agent SDK to find AI-related LinkedIn posts and generate
thoughtful comments to increase online presence.

Setup:
    1. pip install claude-agent-sdk requests
    2. Set ANTHROPIC_API_KEY in your environment
    3. Set LINKEDIN_ACCESS_TOKEN in your .env (see src/linkedin.py for details)

Usage:
    python apps/commenter/main.py
    python apps/commenter/main.py --dry-run          # generate comments without posting
    python apps/commenter/main.py --topic "LLM agents"  # custom topic
"""

import argparse
import json
import sys
from pathlib import Path

import anyio
from claude_agent_sdk import (
    ClaudeAgentOptions,
    ClaudeSDKClient,
    AssistantMessage,
    ResultMessage,
    TextBlock,
    tool,
    create_sdk_mcp_server,
)

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.linkedin import LinkedInClient, LinkedInPost

# ── Module-level state shared by tool functions ──────────────────────────────

_client: LinkedInClient | None = None
_dry_run: bool = False
_pending_comments: list[dict] = []


def _get_linkedin_client() -> LinkedInClient:
    global _client
    if _client is None:
        _client = LinkedInClient()
    return _client


# ── Custom tools exposed to the agent via MCP ────────────────────────────────


@tool(
    "search_linkedin_posts",
    "Search LinkedIn for posts matching keywords. Returns post ID, author, text snippet, and URL.",
    {"keywords": str, "count": int},
)
async def search_linkedin_posts(args: dict) -> dict:
    keywords = args["keywords"]
    count = args.get("count", 10)
    try:
        client = _get_linkedin_client()
        posts = client.search_posts(keywords, count)
        return {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        [
                            {
                                "post_id": p.post_id,
                                "author": p.author,
                                "text": p.text[:500],
                                "url": p.url,
                            }
                            for p in posts
                        ],
                        indent=2,
                    ),
                }
            ]
        }
    except Exception as e:
        return {"content": [{"type": "text", "text": f"Error searching posts: {e}"}]}


@tool(
    "post_linkedin_comment",
    "Post a comment on a LinkedIn post. Provide the post URN and comment text.",
    {"post_urn": str, "comment_text": str},
)
async def post_linkedin_comment(args: dict) -> dict:
    post_urn = args["post_urn"]
    comment_text = args["comment_text"]

    if _dry_run:
        entry = {"post_urn": post_urn, "comment": comment_text, "status": "dry_run"}
        _pending_comments.append(entry)
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"[DRY RUN] Would post comment on {post_urn}:\n\n{comment_text}",
                }
            ]
        }

    try:
        client = _get_linkedin_client()
        result = client.post_comment(post_urn, comment_text)
        entry = {
            "post_urn": post_urn,
            "comment": comment_text,
            "status": "posted",
            "response": result,
        }
        _pending_comments.append(entry)
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Comment posted successfully on {post_urn}.",
                }
            ]
        }
    except Exception as e:
        return {
            "content": [{"type": "text", "text": f"Error posting comment: {e}"}]
        }


@tool(
    "get_pending_comments",
    "Get a summary of all comments generated or posted in this session.",
    {},
)
async def get_pending_comments(args: dict) -> dict:
    return {
        "content": [
            {"type": "text", "text": json.dumps(_pending_comments, indent=2)}
        ]
    }


# ── Agent setup ──────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """\
You are a LinkedIn engagement agent for Paul Borgen, a software engineer.

Your job:
1. Search for recent AI-related LinkedIn posts using the search_linkedin_posts tool.
2. For each relevant post, craft a thoughtful, authentic comment that:
   - Adds genuine value to the conversation (insight, related experience, or a question)
   - Is concise (2-4 sentences)
   - Sounds like a real person, NOT a bot — no generic praise or buzzword soup
   - Avoids self-promotion unless it's naturally relevant
   - Shows expertise without being condescending
3. Post each comment using post_linkedin_comment.
4. At the end, summarize what you did using get_pending_comments.

Guidelines for good engagement comments:
- Reference a specific point the author made
- Share a complementary perspective or brief anecdote
- Ask a thoughtful follow-up question when appropriate
- Keep tone professional but conversational
- Vary your comment style — don't start every comment the same way

Paul's background for context:
- Software engineer focused on AI/ML and web technologies
- GitHub: https://github.com/pborgen
- LinkedIn: https://www.linkedin.com/in/paulborgen/
- Website: https://www.paulborgen.com
"""


async def run_agent(topic: str, dry_run: bool, max_posts: int) -> None:
    global _dry_run
    _dry_run = dry_run

    mode_label = "DRY RUN" if dry_run else "LIVE"
    print(f"\n{'='*60}")
    print(f"  LinkedIn AI Commenter Agent ({mode_label})")
    print(f"  Topic: {topic}")
    print(f"  Max posts: {max_posts}")
    print(f"{'='*60}\n")

    server = create_sdk_mcp_server(
        "linkedin-tools",
        tools=[search_linkedin_posts, post_linkedin_comment, get_pending_comments],
    )

    prompt = (
        f"Find up to {max_posts} recent LinkedIn posts about '{topic}' and "
        f"leave a thoughtful comment on each one. "
        f"{'This is a dry run — comments will NOT actually be posted.' if dry_run else 'Post each comment for real.'}"
    )

    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        mcp_servers={"linkedin": server},
        allowed_tools=["WebSearch", "WebFetch"],
        max_turns=20,
        permission_mode="bypassPermissions",
    )

    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text)
            elif isinstance(message, ResultMessage):
                print(f"\n{'='*60}")
                print(f"  Agent finished — {len(_pending_comments)} comment(s)")
                print(f"{'='*60}")

    if _pending_comments:
        print("\n--- Session Summary ---")
        for i, c in enumerate(_pending_comments, 1):
            status = c["status"].upper()
            print(f"\n[{i}] ({status}) Post: {c['post_urn']}")
            print(f"    Comment: {c['comment'][:120]}...")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="LinkedIn AI Post Commenter Agent"
    )
    parser.add_argument(
        "--topic",
        default="artificial intelligence",
        help="Topic to search for (default: 'artificial intelligence')",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate comments without posting them",
    )
    parser.add_argument(
        "--max-posts",
        type=int,
        default=5,
        help="Maximum number of posts to comment on (default: 5)",
    )
    args = parser.parse_args()

    anyio.run(run_agent, args.topic, args.dry_run, args.max_posts)


if __name__ == "__main__":
    main()
