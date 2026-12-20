"""Seeded virtual agents, tested without a broker (state only)."""

from __future__ import annotations

from mission_dt.agents import VirtualAgent, derive_seed


def fresh_agent(seed: int | None, loss: float = 0.0) -> VirtualAgent:
    # VirtualAgent.__init__ connects to MQTT; _init_state holds the state.
    agent = VirtualAgent.__new__(VirtualAgent)
    agent._init_state("ag000", "surface", 6, 10.0, True, loss, seed)
    return agent


def test_derive_seed() -> None:
    assert derive_seed(None, 3) is None
    assert derive_seed(2, 3) == 200_003
    seeds = {derive_seed(7, i) for i in range(100)}
    assert len(seeds) == 100


def test_same_seed_same_start_and_noise() -> None:
    a, b = fresh_agent(42), fresh_agent(42)
    assert (a.lat, a.lon, a.yaw) == (b.lat, b.lon, b.yaw)
    ta, tb = a._telemetry(), b._telemetry()
    for key in ("gps", "att", "vel", "imu", "mag", "baro"):
        assert ta[key] == tb[key]


def test_different_seeds_differ() -> None:
    a, b = fresh_agent(1), fresh_agent(2)
    assert (a.lat, a.lon, a.yaw) != (b.lat, b.lon, b.yaw)


def test_loss_draws_follow_the_seed() -> None:
    a, b = fresh_agent(5, loss=0.3), fresh_agent(5, loss=0.3)
    draws_a = [a.rng.random() < a.loss for _ in range(200)]
    draws_b = [b.rng.random() < b.loss for _ in range(200)]
    assert draws_a == draws_b
    assert 20 < sum(draws_a) < 100


def test_unseeded_agents_still_work() -> None:
    a = fresh_agent(None)
    assert a.seed is None
    assert -31.0 < a.lat < -29.0
