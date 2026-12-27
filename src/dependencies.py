
"""Dependencies that the agent's tools need at runtime.

All shared connections are created once when the application starts
and closed when the application shuts down.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

from src.embeddings import GeminiEmbedder
from src.providers import get_genai_client
from src.settings import Settings, get_settings
from src.vector_store import PineconeStore
from src.database import DatabaseManager


@dataclass
class AgentDependencies:
    """Everything the agent's tools need at runtime."""

    settings: Settings
    embedder: GeminiEmbedder
    store: PineconeStore
    db: DatabaseManager


@asynccontextmanager
async def create_dependencies(
    settings: Settings | None = None,
) -> AsyncIterator[AgentDependencies]:
    """Open shared connections and clean them up after use."""

    settings = settings or get_settings()

    embedder = GeminiEmbedder(
        client=get_genai_client(settings),
        model=settings.embedding_model,
        dimension=settings.embedding_dimension,
        batch_size=settings.embedding_batch_size,
    )

    db = DatabaseManager(settings.database_url)

    try:
        async with PineconeStore(settings) as store:
            yield AgentDependencies(
                settings=settings,
                embedder=embedder,
                store=store,
                db=db,
            )
    finally:
        await db.close()

