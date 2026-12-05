# Entity Fallback

[![Validate](https://github.com/miguelangel-nubla/homeassistant-entity-fallback/actions/workflows/validate.yml/badge.svg)](https://github.com/miguelangel-nubla/homeassistant-entity-fallback/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/miguelangel-nubla/homeassistant-entity-fallback)](https://github.com/miguelangel-nubla/homeassistant-entity-fallback/releases)
[![License: MIT](https://img.shields.io/github/license/miguelangel-nubla/homeassistant-entity-fallback)](LICENSE)

A Home Assistant integration that puts several entities of the same kind behind one, and fails over between them. It supports text-to-speech, speech-to-text and conversation agents.

You build a **chain**: an ordered list of existing entities, called its engines. The chain appears as a normal `tts`, `stt` or `conversation` entity. Point your Assist pipeline, `tts.speak` calls and automations at it. Requests go to the first engine; if it fails or does not answer in time, the next one serves the same request.

## Why

Home Assistant has no failover for these engines, and a text-to-speech failure is silent: `tts.speak` returns as soon as the speaker has been handed a URL. If the engine fails after that, nothing plays and no error reaches your script, so `continue_on_error` and similar cannot help.

A chain makes that failure rare. For announcements that must not fail silently at all, the [speak action](docs/speak.md) waits for the audio and for the speakers to fetch it, and raises an error otherwise.

## Quick start

Requires Home Assistant 2026.11 or newer. The buttons open the right page in your own Home Assistant.

1. [Install](docs/installation.md) the integration and restart.

   [![Open this repository in the Home Assistant Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=miguelangel-nubla&repository=homeassistant-entity-fallback&category=integration)

2. [Add a chain](docs/configuration.md): choose its kind, and pick its engines in order of preference.

   [![Add a chain: start setting up Entity Fallback.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=entity_fallback)

3. Use the new entity wherever you used the first engine.
4. Alert on the chain's problem sensor, so that failover does not hide an outage from you. There is an example in [Entities](docs/entities.md).

## Documentation

| Page | What is in it |
| :--- | :--- |
| [Installation](docs/installation.md) | Installing, updating and removing. |
| [Configuration](docs/configuration.md) | Every field of a chain and of each engine, with defaults. |
| [How failover works](docs/how-it-works.md) | The rules every chain follows: when the next engine is tried, the circuit breaker, timeouts. |
| [Text-to-speech](docs/tts.md) | What is specific to speech output. |
| [Speech-to-text](docs/stt.md) | What is specific to speech input. |
| [Conversation agents](docs/conversation.md) | What is specific to agents, and when one is not replaced. |
| [The speak action](docs/speak.md) | `entity_fallback.speak`: an announcement that fails when it was not delivered. |
| [Entities](docs/entities.md) | The entities of a chain, and how to alert on them. |
| [Troubleshooting](docs/troubleshooting.md) | Common questions, repairs, and how to report a problem. |
| [Development](docs/development.md) | Running the checks, and adding a kind of entity. |

Changes between versions are in the [changelog](CHANGELOG.md).

## License

MIT
