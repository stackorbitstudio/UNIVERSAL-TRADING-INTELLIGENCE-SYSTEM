"""Async scheduler for periodic market-data collection."""

import asyncio
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ScheduledJob:
    """Configuration for a recurring market-data job."""

    name: str
    interval_seconds: float
    callback: Callable[[], Awaitable[Any]]

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Job name cannot be empty.")

        if self.interval_seconds <= 0:
            raise ValueError(
                "Job interval must be greater than zero."
            )


class MarketDataScheduler:
    """Run registered async collection jobs periodically."""

    def __init__(self) -> None:
        self._jobs: dict[str, ScheduledJob] = {}
        self._tasks: dict[str, asyncio.Task[None]] = {}
        self._running = False

    @property
    def is_running(self) -> bool:
        return self._running

    def register(self, job: ScheduledJob) -> None:
        """Register a recurring job."""

        if self._running:
            raise RuntimeError(
                "Cannot register jobs while scheduler is running."
            )

        if job.name in self._jobs:
            raise ValueError(
                f"Job already registered: {job.name}"
            )

        self._jobs[job.name] = job

    async def _run_job(self, job: ScheduledJob) -> None:
        """Execute one job repeatedly."""

        while self._running:
            started_at = datetime.now(timezone.utc)

            try:
                await job.callback()

                logger.info(
                    "Market-data job completed: %s",
                    job.name,
                )

            except asyncio.CancelledError:
                raise

            except Exception:
                logger.exception(
                    "Market-data job failed: %s",
                    job.name,
                )

            elapsed = (
                datetime.now(timezone.utc) - started_at
            ).total_seconds()

            remaining = max(
                0.0,
                job.interval_seconds - elapsed,
            )

            if remaining:
                await asyncio.sleep(remaining)

    async def start(self) -> None:
        """Start all registered recurring jobs."""

        if self._running:
            return

        if not self._jobs:
            raise RuntimeError(
                "No market-data jobs have been registered."
            )

        self._running = True

        try:
            for name, job in self._jobs.items():
                self._tasks[name] = asyncio.create_task(
                    self._run_job(job),
                    name=f"market-data-{name}",
                )

        except Exception:
            await self.stop()
            raise

    async def stop(self) -> None:
        """Stop all running jobs gracefully."""

        self._running = False

        tasks = list(self._tasks.values())
        self._tasks.clear()

        for task in tasks:
            task.cancel()

        if tasks:
            await asyncio.gather(
                *tasks,
                return_exceptions=True,
            )

    def list_jobs(self) -> list[str]:
        """Return registered job names."""

        return sorted(self._jobs.keys())
