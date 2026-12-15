# ABOUTME: Task runner for the documentation site and tests. `just site` builds the site into site/,
# ABOUTME: `just serve` serves it with live reload (both run the All Tuner docs kit), `just test` runs pytest.

kit := "https://brand.alltuner.com/docs-kit/alltuner-docs-0.5.3.tgz"

# The kit reads each page's last commit date from git, which needs the full history.
site:
    if [ "$(git rev-parse --is-shallow-repository)" = true ]; then git fetch --unshallow; fi
    bunx --package {{kit}} alltuner-docs build docs

serve:
    bunx --package {{kit}} alltuner-docs dev docs

test:
    uv run pytest
