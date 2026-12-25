"""Record of a mission: messages, commands and true state (ADR 0009).

Writing and reading need the ``mcap`` package (``pip install -e
".[record]"``); import them from their modules, so that the vehicles and
the core run without it:

- :mod:`mission_dt.record.recorder` writes a record during the mission;
- :mod:`mission_dt.record.reader` reads it;
- :mod:`mission_dt.record.received` applies links and faults to it.
"""

from .format import RecordError, RecordHeader, TrueState

__all__ = ["RecordError", "RecordHeader", "TrueState"]
