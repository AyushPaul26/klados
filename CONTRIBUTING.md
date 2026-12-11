# Contributing to Klados

Install Git, Python 3.11+ and [uv](https://docs.astral.sh/uv/). Run these checks from the checkout.

```sh
uv sync --locked
uv run klados --help
uv run ruff check .
uv run ruff format --check .
uv run pytest -q
uv audit --locked
uv build --no-sources
uvx twine check --strict dist/*
```

The test suite creates disposable Git repositories and linked worktrees under pytest's temporary directory. Use synthetic data. Never point removal tests at a developer checkout. Add regression tests for new candidate rules and verify that failed inspections cannot enable removal.

The [demo renderer](scripts/render_demo.py) runs the terminal display against fictional data. Regenerate the PNG and GIF on macOS with `uv run --with pillow==13.0.0 python scripts/render_demo.py`.

Follow the [security policy](SECURITY.md) for sensitive reports.
## Publishing a release

After the tagged revision passes CI, build with `uv build --no-sources` from a clean checkout. Run `uvx twine check --strict dist/*`. In the distribution directory, run `shasum -a 256 *.whl *.tar.gz > SHA256SUMS`. Attach both archives and the checksum file to the GitHub release.

The maintainer can then run `gh workflow run publish.yml --ref v0.1.0` with the release tag. The tag-only `pypi-release` environment uses PyPI Trusted Publishing. The workflow checks the release files against the manifest and publishes them without rebuilding or storing a PyPI API token.
