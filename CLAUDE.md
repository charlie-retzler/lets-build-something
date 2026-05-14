# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

```bash
uv sync                  # Install all dependencies
uv run app --help        # Run the CLI
```

## Common Commands

```bash
uv run pytest            # Run all tests
uv run pytest tests/test_main.py::test_hello_default  # Run a single test
uv run app --name Alice  # Run the app with arguments
```

## Architecture

- `src/app/main.py` — CLI entry point; all commands are registered on the `app` Typer instance
- `tests/` — mirrors `src/app/` structure; uses Typer's `CliRunner` for command testing
- Entry point: `app` script defined in `pyproject.toml` → `app.main:app`

## Patterns

- Add new CLI commands as `@app.command()` functions in `main.py` (or split into submodules and register with `app.add_typer()`)
- Use `rich.console.Console` for all output — avoid bare `print()`
- Use `typer.Option` / `typer.Argument` for all CLI parameters with `help=` strings
