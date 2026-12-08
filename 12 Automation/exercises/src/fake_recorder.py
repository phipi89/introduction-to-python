"""Simulate a lab recorder."""

import csv
import math
import random
import time
from datetime import UTC, datetime
from pathlib import Path
from threading import Event, Lock, Thread
from uuid import uuid4

from pydantic import BaseModel


def simulate_temperature(elapsed_seconds):
    warmup = 2 * (1 - math.exp(-elapsed_seconds / 30))
    return round(22 + warmup + random.gauss(0, 0.05), 2)


def _write_sample(writer, started_at):
    elapsed = time.monotonic() - started_at
    writer.writerow([time.time(), round(elapsed, 2), simulate_temperature(elapsed)])


def _record_samples(path, started_at, stop_event):
    with path.open('a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        while not stop_event.wait(1):
            _write_sample(writer, started_at)
            file.flush()


class RecordingStatus(BaseModel):
    recording: bool
    session_id: str | None
    elapsed_seconds: float
    started_at: datetime | None = None
    stopped_at: datetime | None = None

    def as_dict(self):
        return self.model_dump(mode='json', exclude_unset=True)


class FakeRecorder:
    """Save session metadata and simulated temperature samples."""

    def __init__(self, directory='recordings'):
        self.directory = Path(directory)
        self._lock = Lock()
        self._session = RecordingStatus(recording=False, session_id=None, elapsed_seconds=0)
        self._started_at = 0.0
        self._stop_event = Event()
        self._sampler = None

    def _status(self):
        status = self._session.model_copy()
        if status.recording:
            status.elapsed_seconds = round(time.monotonic() - self._started_at, 2)
        return status

    def status(self):
        with self._lock:
            return self._status().as_dict()

    def _save(self, session):
        path = self.directory / f'{session.session_id}.json'
        path.write_text(session.model_dump_json(indent=2) + '\n', encoding='utf-8')

    def start(self):
        """Start a session if idle."""
        with self._lock:
            if not self._session.recording:
                started_at = time.monotonic()
                session = RecordingStatus(
                    recording=True,
                    session_id=uuid4().hex,
                    elapsed_seconds=0,
                    started_at=datetime.now(UTC),
                    stopped_at=None,
                )
                self.directory.mkdir(parents=True, exist_ok=True)
                sample_path = self.directory / f'{session.session_id}.csv'
                with sample_path.open('x', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    writer.writerow(['unix_timestamp', 'elapsed_seconds', 'simulated_temperature_c'])
                    _write_sample(writer, started_at)
                self._save(session)
                self._session = session
                self._started_at = started_at
                self._stop_event.clear()
                self._sampler = Thread(
                    target=_record_samples,
                    args=(sample_path, started_at, self._stop_event),
                    daemon=True,
                )
                self._sampler.start()
            return self._status().as_dict()

    def stop(self):
        """Stop the active session."""
        with self._lock:
            session = self._status()
            if session.recording:
                self._stop_event.set()
                self._sampler.join()
                session.recording = False
                session.stopped_at = datetime.now(UTC)
                self._save(session)
                self._session = session
            return session.as_dict()


if __name__ == '__main__':
    recorder = FakeRecorder()
    session = recorder.start()
    try:
        print(f"Recording to {recorder.directory / session['session_id']}.csv. Press Ctrl+C to stop.")
        Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        print(recorder.stop())
