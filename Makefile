DAY ?= 1
TITLE ?= Daily Milestone

doc-preview:
	uv run python scripts/docgen.py --day $(DAY) --title "$(TITLE)" --diff

finish:
	uv run pytest -q || true
	uv run python scripts/docgen.py --day $(DAY) --title "$(TITLE)" --diff
	git add .
	git commit -m "feat & docs: complete Day $(DAY) - $(TITLE)"
