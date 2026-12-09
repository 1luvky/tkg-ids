import pytest
from pydantic import ValidationError

from tkg.schema import Event, make_event_id


def conn(**kw):
    base = dict(event_id=make_event_id("conn", "C1", 0), event_type="CONN", event_time=100.0,
                end_time=102.5, src_entity="host:192.168.10.5", dst_entity="host:192.168.10.50",
                protocol="tcp", service="ssh", src_port=50000, dst_port=22, duration=2.5,
                orig_bytes=10, resp_bytes=20, conn_state="SF", uid="C1")
    base.update(kw)
    return Event(**base)


def test_event_id_deterministic():
    assert make_event_id("dns", "Cabc", 7) == "dns:Cabc:7"


def test_valid_conn():
    assert conn().end_time == 102.5


def test_end_before_start_rejected():
    with pytest.raises(ValidationError):
        conn(end_time=99.0)


def test_non_conn_rules():
    ok = Event(event_id="dns:C2:1", event_type="DNS", event_time=5.0, end_time=5.0,
               src_entity="host:10.0.0.1", dst_entity="domain:example.lab", uid="C2",
               attrs={"query": "example.lab", "answers": ["10.0.0.9"], "rcode": 0})
    assert ok.attrs["query"] == "example.lab"
    with pytest.raises(ValidationError):  # conn-only field on DNS
        Event(event_id="dns:C2:1", event_type="DNS", event_time=5.0, end_time=5.0,
              src_entity="host:10.0.0.1", dst_entity="domain:x", uid="C2", duration=1.0)
    with pytest.raises(ValidationError):  # attr from another log type
        Event(event_id="dns:C2:1", event_type="DNS", event_time=5.0, end_time=5.0,
              src_entity="host:10.0.0.1", dst_entity="domain:x", uid="C2", attrs={"method": "GET"})


def test_entity_prefix_and_extra_fields():
    with pytest.raises(ValidationError):
        conn(src_entity="192.168.10.5")
    with pytest.raises(ValidationError):
        conn(label="attack")  # extra fields forbidden
