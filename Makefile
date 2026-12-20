# Common tasks. Every target runs locally; none of them publishes anything.
#
#   make try         build, validate, export and score the example corpus (no credentials)
#   make test        run the test suite
#   make lint        ruff check and format check
#   make wheelhouse  download every wheel needed for an offline install (needs network once)
#   make sbom        write a CycloneDX SBOM from uv.lock, offline
#   make image       build the container image locally (tag: regllm:local)
#   make clean       remove the output of the targets above

TRY_DIR ?= out/try
WHEELHOUSE ?= wheelhouse
IMAGE ?= regllm:local

.PHONY: try test lint wheelhouse sbom image clean

try:
	uv run regllm build examples/corpus -o $(TRY_DIR)/records
	uv run regllm validate $(TRY_DIR)/records
	uv run regllm export $(TRY_DIR)/records --to trl-sft -o $(TRY_DIR)/trl-sft
	uv run regllm eval examples/try/predictions.jsonl --records $(TRY_DIR)/records

test:
	uv run pytest -q

lint:
	uv run ruff check .
	uv run ruff format --check .

wheelhouse:
	scripts/build-wheelhouse.sh $(WHEELHOUSE)

sbom:
	mkdir -p out
	uv export --frozen --no-dev --format cyclonedx1.5 --preview-features sbom-export -o out/sbom.cdx.json > /dev/null
	@echo "wrote out/sbom.cdx.json"

image:
	docker build -t $(IMAGE) .

clean:
	rm -rf out $(WHEELHOUSE) dist build
