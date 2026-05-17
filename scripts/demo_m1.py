"""M1 End-to-End Demo: akshare → DB → Scout → Facts.

Demonstrates the full M1 pipeline:
1. Initialize SQLite database
2. Collect a raw event via akshare
3. Store in database
4. Score importance
5. Extract facts with Scout (if above threshold)
6. Output results
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from loom.config import get_settings
from loom.data.db.connection import Database
from loom.data.db.repositories import ExtractedFactRepository, RawEventRepository
from loom.data.ingestion.akshare_collector import AkshareCollector
from loom.data.models.raw_event import RawEvent
from loom.data.scorer import THRESHOLD_HIGH, ImportanceScorer
from loom.log import logger, new_trace_id, setup_logger


async def main() -> None:
    """Run the M1 end-to-end demo."""
    setup_logger(level="INFO", trace_enabled=True)
    trace_id = new_trace_id()
    settings = get_settings()

    # ── Step 1: Initialize database ───────────────────────────────────────
    print("=" * 60)
    print("M1 End-to-End Demo")
    print("=" * 60)

    db_path = Path(settings.db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db = Database(f"sqlite+aiosqlite:///{db_path.as_posix()}")
    await db.init_db()
    print(f"\n[1/5] Database initialized at {db_path.resolve()}")

    # ── Step 2: Collect raw events via akshare ────────────────────────────
    print("\n[2/5] Collecting data via akshare...")
    collector = AkshareCollector(stock_code="600519", source_credibility=0.7)
    events = await collector.collect()

    if not events:
        print("  No events collected. Exiting.")
        await db.close()
        return

    print(f"  Collected {len(events)} events")

    # ── Step 3: Store in database ─────────────────────────────────────────
    print("\n[3/5] Storing events in database...")
    async for session in db.get_session():
        repo = RawEventRepository(session)
        stored_events: list[RawEvent] = []
        for event in events[:3]:  # Store first 3 for demo
            saved = await repo.add(event)
            stored_events.append(saved)
    print(f"  Stored {len(stored_events)} events")

    # ── Step 4: Score importance ──────────────────────────────────────────
    print("\n[4/5] Scoring importance...")
    scorer = ImportanceScorer(watchlist=["茅台", "600519", "贵州茅台"])

    for event in stored_events:
        score = scorer.score(event)
        status = "PASS" if score >= THRESHOLD_HIGH else "SKIP"
        print(f"  [{status}] {event.raw_title[:40]}... score={score:.2f}")

    # ── Step 5: Extract facts with Scout (if API key available) ───────────
    high_priority = [e for e in stored_events if scorer.score(e) >= THRESHOLD_HIGH]

    if high_priority:
        print(f"\n[5/5] Extracting facts from {len(high_priority)} high-priority events...")
        try:
            from loom.agents.scout import ScoutAgent, ScoutInput

            scout = ScoutAgent(settings)
            fact_repo = ExtractedFactRepository

            for event in high_priority[:1]:  # Demo: just first event
                async for session in db.get_session():
                    result = await scout.process(
                        ScoutInput(
                            event=event,
                            relevant_entities=["贵州茅台", "600519"],
                        )
                    )

                    if result.facts:
                        print(f"\n  Event: {event.raw_title}")
                        print(f"  Extracted {len(result.facts)} facts:")
                        for fact in result.facts:
                            print(f"    - [{fact.subject}] {fact.predicate}: {fact.object}")
                            print(f"      confidence={fact.confidence:.2f}")
                            print(f"      quote: {fact.raw_quote[:60]}...")

                        # Store facts
                        repo = fact_repo(session)
                        for fact in result.facts:
                            await repo.add(fact)
                        print(f"  Stored {len(result.facts)} facts in database")
                    else:
                        print("  No facts extracted (model returned empty result)")
        except Exception as e:
            print(f"  Scout extraction skipped: {e}")
            print("  (Set ANTHROPIC_API_KEY in .env to enable)")
    else:
        print("\n[5/5] No high-priority events. Skipping Scout extraction.")

    await db.close()
    print("\n" + "=" * 60)
    print("Demo complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
