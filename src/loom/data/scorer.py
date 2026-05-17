"""Importance scoring for raw events."""

import re

from loom.data.models.raw_event import RawEvent, SourceType

THRESHOLD_HIGH = 0.6
THRESHOLD_LOW = 0.3

SOURCE_TYPE_WEIGHTS: dict[SourceType, float] = {
    SourceType.ANNOUNCEMENT: 0.25,
    SourceType.POLICY: 0.20,
    SourceType.RESEARCH: 0.15,
    SourceType.OVERSEAS: 0.15,
    SourceType.NEWS: 0.10,
}

# Default weight for unknown source types
DEFAULT_TYPE_WEIGHT = 0.05


class ImportanceScorer:
    """Scores raw events by importance using a multi-factor formula.

    Scoring formula (from Project Brief §4.3.1):
        score = 0.0
        score += source_credibility * 0.3
        if 命中关注实体: score += 0.3
        score += type_weights.get(source_type, 0.05)
        score += min(numeric_density, 0.15)
        return min(score, 1.0)
    """

    def __init__(self, watchlist: list[str] | None = None) -> None:
        """Initialize the scorer.

        Args:
            watchlist: List of entity names to watch for (e.g. stock names, codes).
                      If an event's content matches any entity, it gets +0.3.
        """
        self._watchlist = watchlist or []

    def score(self, event: RawEvent) -> float:
        """Calculate the importance score for a raw event.

        Args:
            event: The raw event to score.

        Returns:
            Importance score between 0.0 and 1.0.
        """
        score = 0.0

        # Factor 1: Source credibility (weight 0.3)
        score += event.source_credibility * 0.3

        # Factor 2: Watchlist entity match (weight 0.3)
        if self._matches_watchlist(event):
            score += 0.3

        # Factor 3: Source type weight
        score += SOURCE_TYPE_WEIGHTS.get(event.source_type, DEFAULT_TYPE_WEIGHT)

        # Factor 4: Numeric density (up to 0.15)
        numeric_density = self._calculate_numeric_density(event.raw_content)
        score += min(numeric_density, 0.15)

        return min(score, 1.0)

    def _matches_watchlist(self, event: RawEvent) -> bool:
        """Check if the event content matches any watchlist entity.

        Args:
            event: The raw event to check.

        Returns:
            True if any watchlist entity is found in the event content or title.
        """
        if not self._watchlist:
            return False
        text = f"{event.raw_title} {event.raw_content}"
        return any(entity in text for entity in self._watchlist)

    @staticmethod
    def _calculate_numeric_density(text: str) -> float:
        """Calculate the density of numeric content in text.

        Measures the ratio of numeric characters and patterns to total length.
        Higher density indicates more factual/quantitative content.

        Args:
            text: The text to analyze.

        Returns:
            Numeric density score (0.0 to ~0.5).
        """
        if not text:
            return 0.0
        # Count numeric characters, percentages, and currency amounts
        numbers = re.findall(r"\d+\.?\d*[%亿万]?", text)
        numeric_chars = sum(len(n) for n in numbers)
        return numeric_chars / len(text) if text else 0.0
