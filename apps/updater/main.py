from dataclasses import dataclass
from typing import Literal


RecommendationCategory = Literal["content", "cadence", "engagement"]
UpdateTarget = Literal["profile", "content_calendar", "engagement_routine"]


@dataclass
class Recommendation:
    category: RecommendationCategory
    message: str


@dataclass
class PlannedUpdate:
    target: UpdateTarget
    action: str


def build_update_plan(items: list[Recommendation]) -> list[PlannedUpdate]:
    plan: list[PlannedUpdate] = []

    for item in items:
        if item.category == "content":
            plan.append(
                PlannedUpdate(
                    target="content_calendar", action="Add weekly expert-opinion posts."
                )
            )
        elif item.category == "cadence":
            plan.append(
                PlannedUpdate(
                    target="content_calendar", action="Schedule four posts each week."
                )
            )
        elif item.category == "engagement":
            plan.append(
                PlannedUpdate(
                    target="engagement_routine",
                    action="Create a daily engagement checklist.",
                )
            )
        else:
            raise ValueError(f"Unhandled recommendation category: {item.category}")

    return plan


def main() -> None:
    recommendations = [
        Recommendation(
            category="content",
            message="Publish more opinionated technical insights to boost engagement.",
        ),
        Recommendation(
            category="cadence",
            message="Increase posting cadence to at least 4 posts per week.",
        ),
    ]
    update_plan = build_update_plan(recommendations)
    print("Updater output:", update_plan)


if __name__ == "__main__":
    main()
