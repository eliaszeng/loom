"""Initialize the Loom SQLite database with all tables."""

import asyncio
import sys
from pathlib import Path

# Add project root to path so imports work when run directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from loom.config import get_settings
from loom.data.db.connection import Database


async def main() -> None:
    """Create the database and all tables."""
    settings = get_settings()
    db_path = Path(settings.db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    db_url = f"sqlite+aiosqlite:///{db_path.as_posix()}"
    db = Database(db_url)

    try:
        await db.init_db()
        print(f"Database created at: {db_path.resolve()}")
        print("Tables created:")
        print("  - raw_events")
        print("  - extracted_facts")
        print("  - hypotheses")
        print("  - hypothesis_signals")
        print("  - audit_records")
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
