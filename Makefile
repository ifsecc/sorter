up: ## start stack
\tdocker compose up -d --build
down: ## stop
\tdocker compose down -v
seed: ## put demo csv to s3
\tSEED_S3_BUCKET=$(S3_BUCKET) python scripts/seed_s3.py
dbt: ## run dbt build in container
\tdocker compose run --rm dbt dbt build --project-dir /usr/app/dbt
