# Contributing to selfmail

## Set up

selfmail uses [uv](https://docs.astral.sh/uv/). Install the dependencies, including the development group:

```sh
uv sync
```

## Check your change

CI runs these four commands. Run them before you open a pull request.

```sh
uv run ruff check .
uv run ruff format --check .
uv run ty check
uv run pytest
```

The unit tests replace the Resend SDK, so they send no email. Run `uv run ruff format .` to fix formatting.

### The live test

One test sends a real email. It is skipped unless you give it real credentials:

```sh
SELFMAIL_LIVE_TEST=1 RESEND_API_KEY=re_xxx \
  SELFMAIL_LIVE_TO=you@example.com \
  SELFMAIL_FROM=you@yourdomain.com \
  uv run pytest -k live
```

## The documentation site

The site is at <https://selfmail.alltuner.com/>. It is built from the `docs/` folder with the All Tuner docs kit. You need [bun](https://bun.sh).

```sh
just site
just serve
```

`just site` builds the site into `site/`. `just serve` serves it with live reload. The site's name, tagline and description come from the All Tuner registry, not from this repo. Do not edit `CHANGELOG.md` by hand: release-please writes it.

## Pull requests

Give the pull request a conventional commit title, such as `fix: read the body from stdin`. release-please builds the changelog and the version from these titles, and a check enforces them.
