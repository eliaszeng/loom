"""Abstract base class for Loom agents."""

from abc import ABC, abstractmethod

from pydantic import BaseModel

from loom.api.claude_client import ClaudeClient
from loom.config import Settings
from loom.log import get_trace_id, logger


class BaseAgent(ABC):
    """Abstract base class for all Loom agents.

    Provides shared infrastructure: ClaudeClient, logging, trace_id.
    """

    def __init__(self, settings: Settings) -> None:
        """Initialize the agent.

        Args:
            settings: Application settings.
        """
        self._settings = settings
        self._client = ClaudeClient(settings)

    @abstractmethod
    async def process(self, input_data: BaseModel) -> BaseModel:
        """Process input and return output.

        Args:
            input_data: Typed input for the agent.

        Returns:
            Typed output from the agent.
        """
        ...

    def _log_start(self, agent_name: str) -> None:
        """Log agent processing start.

        Args:
            agent_name: Name of the agent.
        """
        logger.info(
            "{agent} processing started | trace_id={trace_id}",
            agent=agent_name,
            trace_id=get_trace_id(),
        )

    def _log_end(self, agent_name: str) -> None:
        """Log agent processing end.

        Args:
            agent_name: Name of the agent.
        """
        logger.info(
            "{agent} processing completed | trace_id={trace_id}",
            agent=agent_name,
            trace_id=get_trace_id(),
        )
