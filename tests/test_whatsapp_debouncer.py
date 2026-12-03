import pytest

import app.ingestion.whatsapp_debouncer as debouncer


class FakeRedis:
    def __init__(self):
        self.values = {}
        self.expiry = {}

    async def rpush(self, key, value):
        self.values.setdefault(key, []).append(value)

    async def expire(self, key, seconds):
        self.expiry[key] = seconds

    async def set(self, key, value, ex=None, nx=False):
        if nx and key in self.values:
            return False
        self.values[key] = value
        self.expiry[key] = ex
        return True


class FakePool:
    def __init__(self):
        self.jobs = []

    async def enqueue_job(self, name, **kwargs):
        self.jobs.append((name, kwargs))


@pytest.mark.asyncio
async def test_same_sender_messages_group_into_one_buffer(monkeypatch):
    redis = FakeRedis()
    pool = FakePool()
    async def fake_pool():
        return pool
    monkeypatch.setattr(debouncer, "create_pool", fake_pool)
    await debouncer.buffer_inbound_whatsapp_event(redis, "org-1", "+911", {"text": "first"})
    await debouncer.buffer_inbound_whatsapp_event(redis, "org-1", "+911", {"text": "second"})
    assert len(redis.values["wa_buffer:org-1:+911"]) == 2
    assert len(pool.jobs) == 1


@pytest.mark.asyncio
async def test_different_senders_do_not_share_buffers(monkeypatch):
    redis = FakeRedis()
    async def fake_pool():
        return FakePool()
    monkeypatch.setattr(debouncer, "create_pool", fake_pool)
    await debouncer.buffer_inbound_whatsapp_event(redis, "org-1", "+911", {"text": "first"})
    await debouncer.buffer_inbound_whatsapp_event(redis, "org-1", "+912", {"text": "second"})
    assert "wa_buffer:org-1:+911" in redis.values
    assert "wa_buffer:org-1:+912" in redis.values


@pytest.mark.asyncio
async def test_timer_uses_eight_second_window(monkeypatch):
    redis = FakeRedis()
    pool = FakePool()
    async def fake_pool():
        return pool
    monkeypatch.setattr(debouncer, "create_pool", fake_pool)
    await debouncer.buffer_inbound_whatsapp_event(redis, "org-1", "+911", {"text": "first"})
    assert redis.expiry["wa_timer:org-1:+911"] == 8
    assert pool.jobs[0][1]["_defer_by"] == 8
