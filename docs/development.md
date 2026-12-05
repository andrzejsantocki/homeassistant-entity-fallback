# Development

## Checks

```sh
uv run pytest -q
uv run ruff check . && uv run ruff format --check . && uv run mypy
```

The tests run a real Home Assistant core with simulated engines. `uv.lock` pins the Home Assistant version they run against; `hacs.json` holds the minimum version the integration supports.

CI runs the same checks, hassfest and the HACS check on every push. Every week it also runs the tests against the newest stable and the newest pre-release Home Assistant, because of [what the integration relies on](how-it-works.md#what-it-relies-on).

## Layout

| File | What it holds |
| :--- | :--- |
| `const.py` | `KINDS`: the supported entity domains and their default timeouts. |
| `chain.py` | What every kind shares: the engine order, the circuit breaker, the replayable input stream, the idle timeout. |
| `tts.py`, `stt.py`, `conversation.py` | One module per kind: the entity that wraps the engines. |
| `sensor.py`, `binary_sensor.py` | The "served by" and problem sensors, the same for every kind. |
| `speak.py`, `media_source.py` | The speak action: waiting for the audio, the per-speaker address and what fetched it. |
| `config_flow.py` | The chain form and the per-engine form. |
| `__init__.py` | Set-up, following renamed engines, the repair for a missing engine. |
| `diagnostics.py` | The diagnostics download. |

## Adding a kind

1. Add its module next to `tts.py`, named after the entity domain.
2. Add an entry to `KINDS` in `const.py`.
3. Add its `config.step.<kind>` and `config.step.user.menu_options.<kind>` strings to every file in `translations/`.
4. If its engines take more than a language and a timeout, extend the per-engine form in `config_flow.py`.
5. Add its page under `docs/` and link it from the README, and give it a row where [Configuration](configuration.md) lists defaults.

A test checks that each kind has its module, its flow step and its translations, and another that every translation has the same strings.

## Releasing

1. Set `version` in `manifest.json` and move the changelog's entries under that version.
2. Tag `vX.Y.Z` on `main` and publish a GitHub release from the tag.
