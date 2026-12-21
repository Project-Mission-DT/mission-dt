# 0006. Link emulation and fault injection

- Status: Accepted
- Date: 2026-12-21
- Package: P1

## Context

Experiments X1, X4, X5 and X15 need a vehicle-to-ground link that delays,
loses and cuts messages in controlled ways, and vehicles that fall behind
or stop. The paired design of ADR 0004 asks for the same loss pattern for
every method compared on the same seed.

What the code of Paper 1 and package P0 already gives:

- Telemetry carries `seq` and `t_pub`; actuation carries `t_pub` only.
- Virtual agents can drop their own telemetry at random (seeded), the
  loss model of Paper 1's E3.
- `mission_dt/bench/traces.py` holds seeded random and Gilbert-Elliott
  loss masks and a `deliver` function, written for this package.
- The MAVLink-to-MQTT adapter runs on the vehicle's companion computer:
  the radio link carries MQTT, and MAVLink stays on the vehicle. The
  adapter sends one attitude target per frame and drops commands older
  than one frame (T_f = 125 ms).
- MQTT runs over TCP: loss on the network turns into retransmission
  delay, not into lost messages, until the connection breaks.

## Decision

- **Where:** the link is emulated at the message level, inside the MQTT
  clients of the vehicles (virtual agents and the MAVLink adapter), in
  both directions: up (telemetry, vehicle to ground) and down (actuation,
  ground to vehicle). Each vehicle has its own link. The core, the broker
  and the model see only what the link lets through.
- **Determinism:** each link draws the fate of message i (lost or
  delivered, and its delay) from a generator seeded by the trial seed, the
  vehicle and the direction (`derive_seed`). The fate depends on the
  message index, not on timing, so every method compared on a seed meets
  the same losses.
- **Profiles,** declared in the experiment specification, per direction:
  none; constant delay with optional jitter; random (Bernoulli) loss;
  Gilbert-Elliott burst loss; outages (time windows in which every message
  is lost); partitions (an outage shared by a group of vehicles); and a
  trace profile that replays a measured trace. Profiles combine: a message
  that survives the loss model then takes the delay of the profile;
  different delays can reorder messages.
- **Trace format** (for the radio traces of P15): one row per message in
  sending order, with the columns `delivered` (0 or 1) and `delay_ms`; row
  i gives the fate of message i of the link. A trace must be at least as
  long as the trial; a shorter one is an error, never repeated silently.
- **Vehicle faults:** a late vehicle (its telemetry is held back by a
  constant age), a frozen vehicle (from a given time it keeps sending its
  last state with new `seq` and `t_pub`) and a silent vehicle (from a
  given time it sends nothing). Lying vehicles belong to package P9.
- **Record:** every trial with an active profile writes, per link and
  direction, the fate of each message (`seq`, sent, delivered or lost,
  delay) into its raw data, for the oracle of package P4.
- **Actuation sequence number:** the core numbers the commands to each
  vehicle from 1, one by one (`seq`, AsyncAPI 1.1.0), so a gap at the
  receiver is a lost command and the record can name it.
- **MAVLink:** no MAVLink link emulation for now. In the Paper 1
  architecture MAVLink stays on the vehicle; X5 observes the autopilot's
  own reaction (the Guided timeout) when commands stop arriving.
- **Stale commands:** the adapter's maximum command age stays T_f by
  default and becomes a parameter, so X5 can vary it.

## Alternatives considered

- An MQTT relay process between the clients and the broker: no change in
  the clients, but one more process and more CPU in the measured path, and
  of no use for other buses.
- Network emulation with `tc netem` in network namespaces: realistic for
  protocols, but it needs root, is not repeatable message by message, and
  over TCP turns loss into delay. It is the right tool for comparing buses
  (X4), so it is left to package P2, with the same profile files.
- A UDP relay on the MAVLink link: it would emulate a ground-side adapter
  with a telemetry radio, which is not the architecture of Paper 1; kept
  as a later variant if the LSA deploys the adapter that way.

## Consequences

- X1, X5 and X15 use the same profiles and the same seeded fates; X4 adds
  the network-level backend in P2.
- The emulation lives in the clients, so the core's frame time is
  measured as before; X0 must still pass after P1 with every profile off.
- Receivers ignore the new actuation field if they do not use it; the
  Paper 1 core (`core_orig.py`) is unchanged.
- Delays longer than one frame make the adapter drop every command; X5
  reports this cliff and varies the maximum command age.
- The notes of the X0 specifications no longer say that runs are inside
  WSL2; the manifest names the machine (ADR 0005).
