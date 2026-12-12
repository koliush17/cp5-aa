import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from redis import Redis
from sqlalchemy import create_engine, text
from testcontainers.community.mssql import SqlServerContainer
from testcontainers.community.redis import RedisContainer

from payments.main import app


@pytest.fixture(scope="session")
def env():
    with SqlServerContainer("mcr.microsoft.com/mssql/server:2022-latest") as sql, RedisContainer("redis:7-alpine") as red:
        os.environ["PAYMENTS_DB_URL"] = sql.get_connection_url()
        os.environ["REDIS_URL"] = f"redis://{red.get_container_host_ip()}:{red.get_exposed_port(6379)}/0"
        with TestClient(app) as client:
            yield client, create_engine(os.environ["PAYMENTS_DB_URL"]), Redis.from_url(os.environ["REDIS_URL"])


def charge(client, key, amount="249.00"):
    body = {"orderId": str(uuid4()), "amount": amount, "currency": "PLN", "paymentMethodToken": "tok_success"}
    return body, client.post("/api/v1/payments", json=body, headers={"Idempotency-Key": key})


def test_charge_returns_contract_json_and_is_persisted_in_sql(env):
    client, _, _ = env
    _, response = charge(client, str(uuid4()))
    payment = response.json()
    assert response.status_code == 200
    assert payment["status"] == "Succeeded"  # string enum, not a number
    assert payment["amount"] == "249.00"
    assert client.get(f"/api/v1/payments/{payment['paymentId']}").json() == payment


def test_same_key_replays_and_different_body_is_rejected(env):
    client, engine, _ = env
    key = str(uuid4())
    body, first = charge(client, key)
    second = client.post("/api/v1/payments", json=body, headers={"Idempotency-Key": key})
    assert second.json() == first.json()
    assert second.headers["Idempotent-Replayed"] == "true"
    with engine.connect() as c:
        assert c.execute(text("SELECT COUNT(*) FROM payments WHERE idempotency_key = :k"), {"k": key}).scalar() == 1

    changed = client.post("/api/v1/payments", json={**body, "amount": "999.00"}, headers={"Idempotency-Key": key})
    assert changed.status_code == 422
    assert changed.headers["content-type"] == "application/problem+json"
    assert changed.json()["errorCode"] == "idempotency.payload_mismatch"


def test_payment_is_cached_in_redis_after_read(env):
    client, _, redis_client = env
    payment_id = charge(client, str(uuid4()))[1].json()["paymentId"]
    assert redis_client.get(f"payments:payment:{payment_id}") is None
    client.get(f"/api/v1/payments/{payment_id}")
    assert redis_client.get(f"payments:payment:{payment_id}") is not None
