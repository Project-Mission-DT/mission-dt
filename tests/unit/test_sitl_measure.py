"""Measures of how well a computer runs simulated missions."""

from __future__ import annotations

import os
import sys

import pytest

from mission_dt.sitl import measure
from mission_dt.sitl.measure import CpuTimes, MeasureError

SPAN = (100.0, 110.0)


def test_real_time_factor_of_a_slow_simulator() -> None:
    samples = [(100.0 + i, 5.0 + 0.8 * i) for i in range(-5, 20)]
    assert measure.real_time_factor(samples, SPAN) == pytest.approx(0.8)


def test_largest_gap_counts_the_ends_of_the_mission() -> None:
    times = [99.0, 100.5, 101.0, 103.0, 108.0]
    assert measure.largest_gap(times, SPAN) == pytest.approx(5.0)
    assert measure.largest_gap([101.0, 102.0], SPAN) == pytest.approx(8.0)


def test_lateness_is_the_excess_over_the_shortest_delay() -> None:
    samples = [(100.01, 1.0), (101.03, 2.0), (102.01, 3.0), (200.0, 4.0)]
    late = measure.lateness(samples, SPAN)
    assert late == pytest.approx([0.0, 0.02, 0.0])


def test_lateness_ignores_a_slow_drift() -> None:
    samples = [(100 + 0.02 * i, 0.019998 * i) for i in range(15_000)]
    late = measure.lateness(samples, (100.0, 400.0))
    assert max(late) < 0.0011  # the simulator lost 30 ms in all


def test_empty_data_is_an_error() -> None:
    with pytest.raises(MeasureError):
        measure.real_time_factor([(101.0, 1.0)], SPAN)
    with pytest.raises(MeasureError):
        measure.largest_gap([50.0], SPAN)
    with pytest.raises(MeasureError):
        measure.lateness([], SPAN)


def test_use_of_the_processors() -> None:
    before = measure.parse_cpu_times("cpu 10 0 10 70 10 0 0 0 0 0\ncpu0 1\n")
    after = measure.parse_cpu_times("cpu 40 0 20 120 20 0 0 0 0 0\n")
    assert before == CpuTimes(busy=20, total=100)
    assert measure.busy_fraction(before, after) == pytest.approx(0.4)
    with pytest.raises(MeasureError):
        measure.busy_fraction(before, before)
    with pytest.raises(MeasureError):
        measure.parse_cpu_times("cpu\n")


def test_free_memory() -> None:
    text = "MemTotal: 9 kB\nMemAvailable:    2048 kB\n"
    assert measure.parse_available_mib(text) == 2.0
    with pytest.raises(MeasureError):
        measure.parse_available_mib("MemTotal: 9 kB\n")


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="reads /proc")
def test_processor_time_of_processes() -> None:
    ticks = float(os.sysconf("SC_CLK_TCK"))
    used = measure.process_cpu_s([os.getpid(), 2**30], ticks)
    assert 0.0 < used < 1e6
