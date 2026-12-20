"""Properties of the mission model under lossy, late and reordered telemetry.

Hypothesis generates telemetry traces for a few agents, passes them
through a channel with loss, delay, duplication and reordering
(``mission_dt.bench.traces.deliver``) and drives ``mission_transition``
frame by frame. The properties hold for every trace.

Package P5 adds the soundness and monotonicity properties of the verdicts
to this harness.
"""

from __future__ import annotations

from dataclasses import dataclass

from hypothesis import given
from hypothesis import strategies as st

from mission_dt import model as md
from mission_dt.bench.traces import deliver

coord = st.floats(-0.01, 0.01, allow_nan=False, allow_infinity=False)


@dataclass(frozen=True)
class AgentTrace:
    """Sent messages of one agent and what the channel did to them."""

    domain: str
    messages: tuple[md.Msg, ...]
    send_frame: tuple[int, ...]
    lost: tuple[bool, ...]
    delay: tuple[int, ...]
    duplicated: tuple[bool, ...]


@st.composite
def agent_traces(draw: st.DrawFn) -> AgentTrace:
    n = draw(st.integers(0, 25))
    domain = draw(st.sampled_from([md.AERIAL, md.SURFACE]))
    gaps = draw(st.lists(st.integers(0, 2), min_size=n, max_size=n))
    frames, f = [], 0
    for g in gaps:
        f += g
        frames.append(f)
        f += 1
    msgs = tuple(
        md.Msg(
            seq=i + 1,
            t_pub=float(frames[i]) * 0.125,
            p=(-30.0 + draw(coord), -51.0 + draw(coord), 10.0),
            att=(0.0, 0.0, draw(st.floats(-3.1, 3.1))),
            vel=(1.0, 0.0, 0.0),
            vb=12.0,
        )
        for i in range(n)
    )
    return AgentTrace(
        domain=domain,
        messages=msgs,
        send_frame=tuple(frames),
        lost=tuple(draw(st.lists(st.booleans(), min_size=n, max_size=n))),
        delay=tuple(draw(st.lists(st.integers(0, 4), min_size=n, max_size=n))),
        duplicated=tuple(
            draw(st.lists(st.booleans(), min_size=n, max_size=n))
        ),
    )


@st.composite
def missions(draw: st.DrawFn) -> dict[str, AgentTrace]:
    count = draw(st.integers(1, 4))
    return {f"a{i}": draw(agent_traces()) for i in range(count)}


def frames_of(
    traces: dict[str, AgentTrace], reverse_within_frame: bool
) -> list[dict[str, tuple[md.Msg, ...]]]:
    """Per-frame input z^t of every agent, after the channel."""
    arrivals = {
        k: deliver(t.messages, t.send_frame, t.lost, t.delay, t.duplicated)
        for k, t in traces.items()
    }
    last = max((max(a) for a in arrivals.values() if a), default=0)
    frames = []
    for f in range(last + 3):
        z = {}
        for k, a in arrivals.items():
            msgs = list(a.get(f, []))
            if reverse_within_frame:
                msgs.reverse()
            if msgs:
                z[k] = tuple(msgs)
        frames.append(z)
    return frames


def run(traces: dict[str, AgentTrace], reverse: bool):
    dom = {k: t.domain for k, t in traces.items()}
    goals = dict.fromkeys(traces, (-30.0, -51.0, 10.0))
    params = md.Params(separation=True)
    hm = md.MissionHistory()
    outputs = []
    for z in frames_of(traces, reverse):
        outputs.append((z, *md.mission_transition(hm, z, goals, dom, params)))
    return outputs, hm, params


@given(missions(), st.booleans())
def test_applied_sequence_never_decreases(traces, reverse) -> None:
    outputs, _, _ = run(traces, reverse)
    last: dict[str, int] = {}
    for _, mission, _, _ in outputs:
        for k, state in mission.B.items():
            assert state.seq >= last.get(k, -1)
            last[k] = state.seq


@given(missions(), st.booleans())
def test_newest_fresh_message_is_applied(traces, reverse) -> None:
    outputs, _, _ = run(traces, reverse)
    applied: dict[str, int] = {}
    for z, mission, _, _ in outputs:
        for k, state in mission.B.items():
            fresh = [m for m in z.get(k, ()) if m.seq > applied.get(k, -1)]
            if fresh:
                newest = max(fresh, key=lambda m: m.seq)
                assert state.seq == newest.seq
                assert state.p == newest.p
                assert not state.stale
            else:
                assert state.stale
                assert state.seq == applied[k]
            applied[k] = state.seq


@given(missions(), st.booleans())
def test_agent_enters_with_its_first_message_and_stays(
    traces, reverse
) -> None:
    outputs, _, _ = run(traces, reverse)
    present: set[str] = set()
    for z, mission, commands, _ in outputs:
        arrived = {k for k, msgs in z.items() if msgs}
        assert set(mission.B) == present | arrived
        present = set(mission.B)
        assert set(commands) <= set(mission.B)


@given(missions(), st.booleans())
def test_history_is_bounded(traces, reverse) -> None:
    _, hm, params = run(traces, reverse)
    assert all(len(h) <= params.L for h in hm.H.values())


@given(missions(), st.booleans())
def test_the_model_is_deterministic(traces, reverse) -> None:
    first, _, _ = run(traces, reverse)
    second, _, _ = run(traces, reverse)
    assert [o[1:] for o in first] == [o[1:] for o in second]


@given(missions())
def test_order_within_a_frame_does_not_matter(traces) -> None:
    forward, _, _ = run(traces, reverse=False)
    backward, _, _ = run(traces, reverse=True)
    assert [o[1].B for o in forward] == [o[1].B for o in backward]
