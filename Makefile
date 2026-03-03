.PHONY: run
run:
	python -m app.main

.PHONY: migration
migration:
	bash scripts/migrate.sh

.PHONY: docker-up
docker-up:
	docker-compose up -d

.PHONY: docker-down
docker-down:
	docker-compose down

.PHONY: docker-logs
docker-logs:
	docker-compose logs -f