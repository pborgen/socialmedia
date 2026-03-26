import os
from dataclasses import dataclass
from urllib.parse import quote

import requests


@dataclass
class LinkedInPost:
    post_id: str
    author: str
    text: str
    url: str


class LinkedInClient:
    """Client for LinkedIn API interactions.

    Requires a LinkedIn access token with w_member_social and r_member_social scopes.
    Get one via: https://www.linkedin.com/developers/apps
    """

    BASE_URL = "https://api.linkedin.com/v2"
    COMMUNITY_BASE = "https://api.linkedin.com/rest"

    def __init__(self) -> None:
        self.access_token = os.environ.get("LINKEDIN_ACCESS_TOKEN", "")
        if not self.access_token:
            raise EnvironmentError(
                "LINKEDIN_ACCESS_TOKEN is not set. "
                "Create a LinkedIn app at https://www.linkedin.com/developers/apps "
                "and generate an access token with w_member_social scope."
            )
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "LinkedIn-Version": "202401",
            "X-Restli-Protocol-Version": "2.0.0",
        }

    def get_profile_urn(self) -> str:
        resp = requests.get(
            f"{self.BASE_URL}/userinfo",
            headers=self.headers,
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()["sub"]

    def search_posts(self, keywords: str, count: int = 10) -> list[LinkedInPost]:
        """Search for recent posts by keyword using LinkedIn's feed API.

        Note: LinkedIn's search API has limited access. This uses the feed endpoint
        as a practical alternative. For production use, consider LinkedIn's
        Marketing API or Community Management API with appropriate permissions.
        """
        encoded = quote(keywords)
        resp = requests.get(
            f"{self.COMMUNITY_BASE}/posts?q=search&keywords={encoded}&count={count}",
            headers=self.headers,
            timeout=15,
        )
        if resp.status_code == 403:
            return self._fallback_search(keywords, count)

        resp.raise_for_status()
        posts: list[LinkedInPost] = []
        for item in resp.json().get("elements", []):
            posts.append(
                LinkedInPost(
                    post_id=item.get("id", ""),
                    author=item.get("author", "unknown"),
                    text=item.get("commentary", ""),
                    url=f"https://www.linkedin.com/feed/update/{item.get('id', '')}",
                )
            )
        return posts

    def _fallback_search(self, keywords: str, count: int) -> list[LinkedInPost]:
        """Fallback using the feed endpoint when search isn't available."""
        resp = requests.get(
            f"{self.COMMUNITY_BASE}/posts?q=feed&count={count}",
            headers=self.headers,
            timeout=15,
        )
        if resp.status_code != 200:
            return []

        keyword_lower = keywords.lower()
        posts: list[LinkedInPost] = []
        for item in resp.json().get("elements", []):
            text = item.get("commentary", "")
            if keyword_lower in text.lower():
                posts.append(
                    LinkedInPost(
                        post_id=item.get("id", ""),
                        author=item.get("author", "unknown"),
                        text=text,
                        url=f"https://www.linkedin.com/feed/update/{item.get('id', '')}",
                    )
                )
        return posts

    def post_comment(self, post_urn: str, comment_text: str) -> dict:
        """Post a comment on a LinkedIn post."""
        actor = f"urn:li:person:{self.get_profile_urn()}"
        payload = {
            "actor": actor,
            "object": post_urn,
            "message": {"text": comment_text},
        }
        resp = requests.post(
            f"{self.COMMUNITY_BASE}/socialActions/{post_urn}/comments",
            headers=self.headers,
            json=payload,
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()
