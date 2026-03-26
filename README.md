# Social Media Monorepo (Python)

This monorepo contains three Python projects:

- `apps/analyzer`: analyzes social media presence and generates recommendations.
- `apps/updater`: converts recommendations into concrete profile/content updates.
- `apps/publisher`: creates and publishes posts based on current tech events.

## Run each app

From the repository root:

```bash
python apps/analyzer/main.py
python apps/updater/main.py
python apps/publisher/main.py
```

- `apps/commenter`: Claude Agent SDK-powered agent that finds AI-related LinkedIn posts and generates engagement comments.

## Run each app

From the repository root:

```bash
python apps/analyzer/main.py
python apps/updater/main.py
python apps/publisher/main.py
python apps/commenter/main.py --dry-run          # preview comments without posting
python apps/commenter/main.py --topic "LLM agents" --max-posts 3
```

## Setup (commenter)

1. `pip install claude-agent-sdk requests anyio`
2. Set `ANTHROPIC_API_KEY` in your environment
3. Create a LinkedIn app at https://www.linkedin.com/developers/apps
4. Grant `w_member_social` + `r_member_social` scopes
5. Set `LINKEDIN_ACCESS_TOKEN` in `.env`

## Suggested next steps

1. Replace mock data with real analytics and social platform integrations.
2. Add a shared Python package for common types and API clients.
3. Add scheduling/queue support for reliable automated publishing.
