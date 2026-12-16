import threading
import time

from app.schemas.contracts import JobStatus
from app.workers import pipeline


def test_heavy_pipeline_is_fifo_and_next_runs_after_failure(monkeypatch):
    first_started = threading.Event()
    release_first = threading.Event()
    second_started = threading.Event()
    waiting_seen = threading.Event()
    state_lock = threading.Lock()
    active = 0
    max_active = 0
    updates = []
    first_errors = []

    def fake_update(job_id, status, step, progress, **kwargs):
        updates.append((job_id, status, step, progress))
        if job_id == 'second' and status == JobStatus.QUEUED:
            waiting_seen.set()

    def fake_heavy(job_id, username, force_refresh):
        nonlocal active, max_active
        with state_lock:
            active += 1
            max_active = max(max_active, active)
        try:
            if job_id == 'first':
                first_started.set()
                assert release_first.wait(5)
                raise RuntimeError('simulated failure')
            second_started.set()
            return {'ok': True}
        finally:
            with state_lock:
                active -= 1

    monkeypatch.setattr(pipeline, '_update_job', fake_update)
    monkeypatch.setattr(pipeline, 'run_live_analysis_pipeline', fake_heavy)
    first_ticket = pipeline.reserve_heavy_pipeline_ticket('first')
    second_ticket = pipeline.reserve_heavy_pipeline_ticket('second')
    def run_first():
        try:
            pipeline.run_queued_analysis_pipeline('first', 'a', False, first_ticket)
        except RuntimeError as exc:
            first_errors.append(str(exc))

    first = threading.Thread(target=run_first)
    second = threading.Thread(target=pipeline.run_queued_analysis_pipeline, args=('second','b',False,second_ticket))
    first.start()
    assert first_started.wait(5)
    second.start()
    assert waiting_seen.wait(5)
    time.sleep(0.05)
    assert not second_started.is_set()
    release_first.set()
    first.join(5)
    second.join(5)
    assert not first.is_alive() and not second.is_alive()
    assert second_started.is_set()
    assert first_errors == ['simulated failure']
    assert max_active == 1
    assert any(row[0] == 'second' and row[2].startswith('\u0110ang ch') and row[3] == 0 for row in updates)
