"""Missions flown by simulated ArduPilot vehicles.

``plan`` reads the routes, ``simulators`` starts one ArduPilot simulator
per vehicle, ``vehicle`` makes a vehicle follow its route, and ``flight``
runs a whole mission and records it. Linux only: the brokers of missions
that run side by side listen on different loopback addresses.
"""

RECORD = "mission.mcap"
RESULT = "result.json"
READY = "ready"
GO = "go"
"""Files in the folder of a flight: see :mod:`mission_dt.sitl.flight`."""
