"""Smoke test for `make up`: both services reachable. Run with `make test-services`."""
import os

import pytest
from dotenv import load_dotenv

pytestmark = pytest.mark.services
load_dotenv()


def test_neo4j_reachable():
    from neo4j import GraphDatabase
    with GraphDatabase.driver(os.getenv("NEO4J_URI", "bolt://localhost:7687"),
                              auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD"))) as drv:
        rec = drv.execute_query("CALL dbms.components() YIELD name, versions, edition "
                                "RETURN versions[0] AS v, edition AS e").records[0]
        assert rec["v"].startswith("5.") and rec["e"] == "community"


def test_kafka_topic_has_3_partitions():
    from confluent_kafka.admin import AdminClient
    md = AdminClient({"bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")}).list_topics(timeout=10)
    assert "events.normalised" in md.topics
    assert len(md.topics["events.normalised"].partitions) == 3
