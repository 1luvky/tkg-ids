"""Common event schema (report section 5.2; mid-semester Table 5.3 + ``end_time``).

One ``Event`` is one Zeek record. ``event_id`` is deterministic:
``f"{log_type}:{uid}:{offset}"`` where ``offset`` is the record's line offset in
its log file, so re-running the normaliser yields identical identifiers.
Labels are deliberately NOT part of this schema (report D1, label isolation).
"""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

EventType = Literal["CONN", "DNS", "HTTP", "TLS", "SSH"]

# Zeek log name -> event type. Zeek calls the TLS log "ssl".
LOG_TO_TYPE: dict[str, EventType] = {
    "conn": "CONN", "dns": "DNS", "http": "HTTP", "ssl": "TLS", "ssh": "SSH",
}

ATTR_KEYS: dict[EventType, tuple[str, ...]] = {
    "CONN": (),
    "DNS": ("query", "answers", "rcode"),
    "HTTP": ("method", "host", "uri", "status_code", "request_body_len", "response_body_len"),
    "TLS": ("server_name", "version", "established"),
    "SSH": ("auth_success", "auth_attempts", "client", "server"),
}

CONN_ONLY = ("duration", "orig_bytes", "resp_bytes", "conn_state")


def make_event_id(log_type: str, uid: str, offset: int) -> str:
    """Deterministic event identifier (prompt section 3)."""
    return f"{log_type}:{uid}:{offset}"


class Event(BaseModel):
    """A normalised network event; see prompt section 3 for field semantics."""

    model_config = ConfigDict(extra="forbid")

    event_id: str
    event_type: EventType
    event_time: float = Field(description="Zeek ts, UTC epoch seconds")
    end_time: float = Field(description="ts + duration for conn; ts otherwise")
    ingestion_time: float | None = None
    processing_time: float | None = None
    graph_write_time: float | None = None
    detect_time: float | None = None
    src_entity: str
    dst_entity: str
    protocol: str | None = None
    service: str | None = None
    src_port: int | None = None
    dst_port: int | None = None
    duration: float | None = None
    orig_bytes: int | None = None
    resp_bytes: int | None = None
    conn_state: str | None = None
    uid: str
    attrs: dict[str, Any] = Field(default_factory=dict)

    @field_validator("src_entity", "dst_entity")
    @classmethod
    def _entity_prefix(cls, v: str) -> str:
        if not (v.startswith("host:") or v.startswith("domain:")):
            raise ValueError(f"entity must start with host: or domain:, got {v!r}")
        return v

    @model_validator(mode="after")
    def _consistency(self) -> "Event":
        if self.end_time < self.event_time:
            raise ValueError("end_time must be >= event_time")
        if self.event_type != "CONN":
            bad = [k for k in CONN_ONLY if getattr(self, k) is not None]
            if bad:
                raise ValueError(f"conn-only fields set on {self.event_type}: {bad}")
            if self.end_time != self.event_time:
                raise ValueError("non-conn events must have end_time == event_time")
        unknown = set(self.attrs) - set(ATTR_KEYS[self.event_type])
        if unknown:
            raise ValueError(f"unexpected attrs for {self.event_type}: {sorted(unknown)}")
        if not self.src_entity.startswith("host:"):
            raise ValueError("src_entity must be a host")
        return self
