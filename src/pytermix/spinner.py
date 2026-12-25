"""Context-managed terminal spinner."""
from __future__ import annotations
import itertools
import sys
import threading
from typing import TextIO

class Spinner:
    """Display a small animated spinner while a context is running."""
    def __init__(self, message: str = "Working", *,
                 frames: str = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏",
                 interval: float = 0.1, file: TextIO | None = None) -> None:
        if not frames: raise ValueError("frames cannot be empty")
        if interval <= 0: raise ValueError("interval must be greater than zero")
        self.message = message
        self.frames = frames
        self.interval = interval
        self.file = file or sys.stdout
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
    def _run(self) -> None:
        for frame in itertools.cycle(self.frames):
            if self._stop.is_set(): break
            self.file.write(f"\r{frame} {self.message}")
            self.file.flush()
            self._stop.wait(self.interval)
    def start(self) -> "Spinner":
        if self._thread is not None and self._thread.is_alive(): return self
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self
    def stop(self, final_message: str | None = None) -> None:
        self._stop.set()
        if self._thread is not None: self._thread.join(timeout=max(self.interval * 3, 0.5))
        self.file.write("\r" + (" " * (len(self.message) + 4)) + "\r")
        if final_message: self.file.write(final_message + "\n")
        self.file.flush()
    def __enter__(self) -> "Spinner": return self.start()
    def __exit__(self, exc_type, exc, tb) -> bool:
        self.stop("Done" if exc_type is None else "Failed")
        return False
