"""Rule 3: labels never enter Neo4j. Extended in M2 to scan mapping.py output and
schema.cypher; for now it guards the Event schema that feeds the graph."""
import re

from tkg.schema import ATTR_KEYS, Event

FORBIDDEN = re.compile(r"(label|attack|episode|malicious|benign|ground_?truth|is_anom|class)", re.I)


def test_event_schema_has_no_label_like_fields():
    names = list(Event.model_fields) + [k for keys in ATTR_KEYS.values() for k in keys]
    bad = [n for n in names if FORBIDDEN.search(n)]
    assert not bad, f"label-like fields in graph-bound schema: {bad}"
