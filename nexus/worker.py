"""Single-host worker loop over the durable workflow engine."""
import math
import threading
from .engine import Engine


class Worker:
    def __init__(self, store, registry, *, poll_interval=0.1, lease_ms=30_000,
                 heartbeat_interval_ms=None, execution_profile="trusted",
                 resource_limits=None):
        if not math.isfinite(poll_interval) or poll_interval <= 0:
            raise ValueError("poll_interval must be finite and positive")
        self.engine = Engine(store, registry, lease_ms=lease_ms,
                             heartbeat_interval_ms=heartbeat_interval_ms,
                             execution_profile=execution_profile,
                             resource_limits=resource_limits)
        self.poll_interval = poll_interval
        self.stop_event = threading.Event()

    def run_once(self):
        recovered = self.engine.reconcile_expired()
        return self.engine.execute_once() or recovered > 0

    def stop(self):
        self.stop_event.set()

    def run_forever(self):
        while not self.stop_event.is_set():
            if not self.run_once():
                self.stop_event.wait(self.poll_interval)
