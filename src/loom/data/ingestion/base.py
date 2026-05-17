"""Abstract base class for data collectors."""

from abc import ABC, abstractmethod

from loom.data.models.raw_event import RawEvent


class BaseCollector(ABC):
    """Abstract base class for all data collectors.

    Collectors are responsible for fetching data from external sources
    and converting it into RawEvent objects.
    """

    @abstractmethod
    async def collect(self) -> list[RawEvent]:
        """Collect raw events from the data source.

        Returns:
            List of RawEvent objects collected from the source.
        """
        ...
