import os
from contextlib import asynccontextmanager
from typing import (
    Any,
    AsyncIterator,
    Dict,
    Iterable,
    List,
    Mapping,
    Optional,
    Sequence,
    Tuple,
)

import sqlalchemy as sa
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.exc import SQLAlchemyError, IntegrityError, OperationalError

from src.utils.singleton import singleton
from src.config.config import Config


@singleton
class PostgresDataSource:

    def __init__(self, config: Config = Config()) -> None:
        """Initialize async engine and session factory from configuration."""
        self.config = config
        self._engine: AsyncEngine = create_async_engine(
            self.config.POSTGRES["DSN"],
            echo=False,
            pool_pre_ping=True,
        )
        self._session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            bind=self._engine,
            expire_on_commit=False,
        )

    @property
    def engine(self) -> AsyncEngine:
        """Return the underlying SQLAlchemy async engine."""
        return self._engine

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        """Return the async session factory bound to the engine."""
        return self._session_factory

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        """Yield an `AsyncSession`, ensuring it is properly closed afterwards."""
        session = self._session_factory()
        try:
            yield session
        finally:
            await session.close()

    async def execute(
        self, statement: sa.sql.Executable, params: Optional[Mapping[str, Any]] = None
    ) -> Any:
        """Execute any SQLAlchemy executable, commit on success, rollback on error."""
        async with self.session() as session:
            try:
                result = await session.execute(statement, params or {})
                await session.commit()
                return result
            except (OperationalError, IntegrityError, SQLAlchemyError) as exc:
                await session.rollback()
                raise RuntimeError(f"Postgres execute failed: {exc}")

    async def fetch_one(
        self, statement: sa.sql.Select, params: Optional[Mapping[str, Any]] = None
    ) -> Optional[Mapping[str, Any]]:
        """Execute a SELECT and return a single row as a mapping, or None."""
        async with self.session() as session:
            try:
                result = await session.execute(statement, params or {})
                row = result.fetchone()
                return dict(row._mapping) if row else None
            except (OperationalError, SQLAlchemyError) as exc:
                raise RuntimeError(f"Postgres fetch_one failed: {exc}")

    async def fetch_all(
        self, statement: sa.sql.Select, params: Optional[Mapping[str, Any]] = None
    ) -> List[Mapping[str, Any]]:
        """Execute a SELECT and return all rows as a list of mappings."""
        async with self.session() as session:
            try:
                result = await session.execute(statement, params or {})
                rows = result.fetchall()
                return [dict(r._mapping) for r in rows]
            except (OperationalError, SQLAlchemyError) as exc:
                raise RuntimeError(f"Postgres fetch_all failed: {exc}")

    # CRUD helpers
    async def insert_one(self, table: sa.Table, values: Mapping[str, Any]) -> None:
        """Insert a single row into a table using PostgreSQL `insert`."""
        stmt = sa.dialects.postgresql.insert(table).values(**values)
        await self.execute(stmt)

    async def insert_many(
        self, table: sa.Table, rows: Iterable[Mapping[str, Any]]
    ) -> None:
        """Insert multiple rows into a table in a single statement."""
        stmt = sa.dialects.postgresql.insert(table).values(list(rows))
        await self.execute(stmt)
