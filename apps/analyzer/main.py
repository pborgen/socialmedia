from dataclasses import dataclass


@dataclass
class SocialSnapshot:
    followers: int
    engagement_rate: float
    posting_frequency_per_week: int


def analyze_presence(data: SocialSnapshot) -> list[str]:
    recommendations: list[str] = []

    if data.engagement_rate < 3:
        recommendations.append(
            "Publish more opinionated technical insights to boost engagement."
        )

    if data.posting_frequency_per_week < 4:
        recommendations.append("Increase posting cadence to at least 4 posts per week.")

    if data.followers < 5000:
        recommendations.append("Engage with peers daily through comments and reposts.")

    return recommendations


def main() -> None:
    snapshot = SocialSnapshot(
        followers=1200, engagement_rate=2.1, posting_frequency_per_week=2
    )
    recommendations = analyze_presence(snapshot)
    print("Analyzer output:", recommendations)


if __name__ == "__main__":
    main()
