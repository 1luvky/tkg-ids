PY := .venv/bin/python
TOPIC := events.normalised

.PHONY: setup up down topics test test-services check-disk results report clean-graph

setup:
	python3.11 -m venv .venv
	.venv/bin/pip install -r requirements.txt
	.venv/bin/pip install -e .
	@test -f .env || cp .env.example .env

up:
	docker compose --env-file .env up -d --wait
	$(MAKE) topics

topics:
	docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 \
	  --create --if-not-exists --topic $(TOPIC) --partitions 3 --replication-factor 1
	docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 \
	  --describe --topic $(TOPIC)

down:
	docker compose down

test:
	$(PY) -m pytest -q -m "not services"

test-services:
	$(PY) -m pytest -q -m services

check-disk:
	$(PY) -m tkg.util.disk --need-gb 80 --path data

results:
	$(PY) -m tkg.export.latex

report:
	cd report && latexmk -pdf -interaction=nonstopmode main.tex
