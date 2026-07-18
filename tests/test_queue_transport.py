# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for thread queue transport."""

from edge_vision.pipeline.queue_transport import ThreadQueueTransport


def test_thread_queue_transport_put_get() -> None:
    queue_transport = ThreadQueueTransport[str](maxsize=5)
    queue_transport.put("hello")
    assert queue_transport.get(timeout_seconds=1.0) == "hello"
