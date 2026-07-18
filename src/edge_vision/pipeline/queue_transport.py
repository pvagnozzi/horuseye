# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Queue transport abstraction across thread/process/remote backends."""

from __future__ import annotations

import queue
from abc import ABC, abstractmethod
from multiprocessing import Queue as ProcessQueue
from typing import Generic, TypeVar

PayloadT = TypeVar("PayloadT")


class QueueTransport(ABC, Generic[PayloadT]):
    """Interface for pluggable transport backends."""

    @abstractmethod
    def put(self, payload: PayloadT) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, timeout_seconds: float | None = None) -> PayloadT:
        raise NotImplementedError


class ThreadQueueTransport(QueueTransport[PayloadT]):
    """Queue transport for intra-process multi-threading."""

    def __init__(self, maxsize: int) -> None:
        self._queue: queue.Queue[PayloadT] = queue.Queue(maxsize=maxsize)

    def put(self, payload: PayloadT) -> None:
        self._queue.put(payload)

    def get(self, timeout_seconds: float | None = None) -> PayloadT:
        return self._queue.get(timeout=timeout_seconds)


class ProcessQueueTransport(QueueTransport[PayloadT]):
    """Queue transport for inter-process communication."""

    def __init__(self, maxsize: int) -> None:
        self._queue: ProcessQueue[PayloadT] = ProcessQueue(maxsize=maxsize)

    def put(self, payload: PayloadT) -> None:
        self._queue.put(payload)

    def get(self, timeout_seconds: float | None = None) -> PayloadT:
        if timeout_seconds is None:
            return self._queue.get()
        return self._queue.get(timeout=timeout_seconds)


class RemoteQueueTransport(QueueTransport[PayloadT]):
    """Remote transport placeholder for distributed processing backends."""

    def __init__(self, endpoint: str) -> None:
        self._endpoint = endpoint

    def put(self, payload: PayloadT) -> None:
        raise NotImplementedError(
            f"Remote queue transport is not configured for endpoint {self._endpoint!r}."
        )

    def get(self, timeout_seconds: float | None = None) -> PayloadT:
        raise NotImplementedError(
            f"Remote queue transport consumer is not configured for endpoint {self._endpoint!r}."
        )
