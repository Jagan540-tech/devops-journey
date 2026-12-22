import json

import redis

import main


class FakeRedis:
    def __init__(self):
        self.store = {}

    def incr(self, key):
        self.store[key] = self.store.get(key, 0) + 1
        return self.store[key]


class BrokenRedis:
    def incr(self, key):
        raise redis.exceptions.ConnectionError("redis unreachable")


def client():
    return main.create_app().test_client()


def test_root_returns_welcome_message():
    resp = client().get("/")
    assert resp.status_code == 200
    assert b"Welcome" in resp.data


def test_health_returns_up():
    resp = client().get("/health")
    assert resp.status_code == 200
    assert json.loads(resp.data) == {"status": "UP"}


def test_version_endpoint():
    resp = client().get("/version")
    assert resp.status_code == 200
    assert "version" in resp.get_json()


def test_visits_increments_counter(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(main, "get_redis", lambda: fake)
    c = client()
    assert c.get("/visits").get_json() == {"visits": 1}
    assert c.get("/visits").get_json() == {"visits": 2}


def test_visits_returns_503_when_redis_down(monkeypatch):
    monkeypatch.setattr(main, "get_redis", lambda: BrokenRedis())
    resp = client().get("/visits")
    assert resp.status_code == 503


def test_metrics_exposed():
    resp = client().get("/metrics")
    assert resp.status_code == 200
    assert b"devops_app_requests_total" in resp.data
