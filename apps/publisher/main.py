from dataclasses import dataclass
from typing import Literal


Impact = Literal["low", "medium", "high"]


@dataclass
class TechEvent:
    headline: str
    impact: Impact


def get_current_tech_events() -> list[TechEvent]:
    return [
        TechEvent(
            headline="Major open-source AI tooling release announced", impact="high"
        ),
        TechEvent(
            headline="Cloud providers improve developer credits for startups",
            impact="medium",
        ),
    ]


def build_social_post(event: TechEvent) -> str:
    prefix = "Big news:" if event.impact == "high" else "Tech update:"
    return f"{prefix} {event.headline}. Here's what it means for builders."


def publish_post(post: str) -> None:
    # Replace this with real social platform APIs later.
    print("Publishing post:", post)


def main() -> None:
    for event in get_current_tech_events():
        publish_post(build_social_post(event))


if __name__ == "__main__":
    main()
