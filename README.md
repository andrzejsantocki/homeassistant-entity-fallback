# Entity Fallback

[![Validate](https://github.com/miguelangel-nubla/homeassistant-entity-fallback/actions/workflows/validate.yml/badge.svg)](https://github.com/miguelangel-nubla/homeassistant-entity-fallback/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/miguelangel-nubla/homeassistant-entity-fallback)](https://github.com/miguelangel-nubla/homeassistant-entity-fallback/releases)
[![License: MIT](https://img.shields.io/github/license/miguelangel-nubla/homeassistant-entity-fallback)](LICENSE)

A Home Assistant integration that puts several entities of the same kind behind one, and fails over between them. It supports text-to-speech (TTS), speech-to-text (STT) and conversation agents.

You build a **chain**: an ordered list of existing engines. The chain appears as a normal `tts`, `stt` or `conversation` entity. Point your Assist pipeline, `tts.speak` calls and automations at it. Requests go to the first engine; if it fails or does not answer in time, the next one serves the same request.

## Why

Home Assistant has no failover for speech engines, and a TTS failure is silent. `tts.speak` returns as soon as the speaker has been handed a URL. If the engine fails when the speaker fetches that URL, nothing plays and no error reaches your script, so `continue_on_error` and similar cannot help.

## What it does

- **No cost when healthy.** The request goes straight to the first engine. Nothing is checked beforehand.
- **Fails over on error, timeout or an empty result.** A request whose own text or audio breaks off is not a failure of the engine: it fails without tripping a breaker.
- **Circuit breaker.** A failed engine is skipped for a cooldown (5 minutes by default), so a hung engine costs one timeout and not one per request. After the cooldown the next request tries it again. A skipped engine is still used as a last resort when every other engine has failed.
- **Idle timeout, not total timeout.** The clock starts when the engine receives its first input and restarts with every later piece. A language model that is slow to answer, or a person who speaks for a long time, is not held against the engine.
- **Tells you when it is covering for something.** Each chain has a problem binary sensor and a "served by" sensor (see [Entities](#entities)). Failover hides an outage from whoever is listening; alert on the problem sensor so it does not hide it from you.

### Text-to-speech

- Failover happens up to the first chunk of audio. After that the listener has heard part of the answer, so a failure mid-stream is passed on and only trips the breaker.
- Text that arrives as a stream (an Assist answer from a language model) is kept as it arrives, so it can be replayed to the next engine.
- Audio produced by a fallback engine is removed from Home Assistant's TTS cache after it is served. Otherwise the phrase would keep the fallback's voice after the first engine is back.

### Speech-to-text

- The audio is kept while it streams to the first engine. If that engine fails, the next one gets the same audio from the start and then follows the live stream.
- An empty transcription is a result (nobody spoke), not a failure.
- Only the final transcription is returned. Partial transcripts from an engine are not passed through.

### Conversation agents

- The next agent is tried when one raises an error, reports that it could not work at all, or shows no sign of life within the timeout.
- **An agent is only replaced while it has done nothing.** Once it has called a tool or produced any text, a second agent would repeat an action or talk over the first, so the failure is passed on as it is. It still trips the breaker, so the next request goes to the next agent.
- The timeout is for the first sign of life: the start of a streamed answer, or the whole answer from an agent that does not stream. After that the agent may take as long as its tools and its answer need. Give an agent that does not stream a timeout long enough for a whole answer.
- An answer that is an error is still an answer. "I did not understand" or "there is no such device" does not trigger failover, so a chain is not a way to send what the built-in agent does not understand to a language model; the Assist pipeline's "prefer handling commands locally" does that.
- The conversation continues with whichever agent answers: each one reads the same history, including turns answered by another.
- Each agent keeps its own prompt, model and tools. They are not copied from the primary.

## Installation

Requires Home Assistant 2026.11 or newer.

1. Open the Marketplace (HACS on installations that still have it), choose **Custom repositories** in its menu, and add `https://github.com/miguelangel-nubla/homeassistant-entity-fallback` with type **Integration**.
2. Install **Entity Fallback** and restart Home Assistant.

To remove it, delete its chains under **Settings → Devices & services**, then uninstall it from the Marketplace and restart. Point your pipelines and automations back at a real engine first.

## Configuration

**Settings → Devices & services → Add integration → Entity Fallback**, then choose the kind of chain.

| Field | Meaning |
| :--- | :--- |
| Name | Becomes the entity id: a text-to-speech chain named `TTS fallback` is `tts.tts_fallback`. |
| Engines | The entities of the chain, in order of preference. The first is the primary. Drag to reorder. |
| Timeout | Seconds an engine may stay silent once it has its input before the next one is tried. Default 5 for TTS, 8 for STT, 10 for conversation (see above for what it measures there). |
| Cooldown | Seconds a failed engine is skipped. Default 300. |
| Review each engine's settings | Continue to one form per engine (below). When off, each engine keeps the settings it has. |

All of it can be changed later with **Configure** on the chain. Renaming the chain renames its entities and keeps their entity ids. If you change an engine's entity id, the chains that use it follow.

### Per-engine settings

Each engine has a form with:

| Field | Meaning |
| :--- | :--- |
| Language | The language to ask this engine for. Empty: the requested language, or the closest one the engine supports (`es_ES` becomes `es`). |
| Voice | Text-to-speech only. Empty: the engine's default voice. |
| Timeout | Empty: the chain's timeout. |
| Other options | Text-to-speech only. Any other options the engine accepts, as YAML. |

Languages and voices are listed from what the engine reports, and both accept typed values: an engine that is off reports nothing. The voice list is for the language set when the form opened, so after changing the language, save and open the form again to pick from that language's voices.

### The chain looks like its primary

The chain presents the **languages, voices and options of its first engine**, so it can replace that engine wherever it was used. In practice:

- Callers use the primary's language codes. If the primary calls Spanish `es-ES` and a fallback calls it `es_ES`, send `es-ES`; the chain translates for the fallback.
- A request's options (such as the voice) go to the primary only, because a voice name means nothing to another engine. A fallback speaks with the voice set in its own form.
- Changing which engine is first changes what the chain accepts. Check the pipelines and `tts.speak` calls that name a language or voice.

The chain remembers its primary's languages and options across restarts. If the primary's integration fails to load (its server is off when Home Assistant starts), requests in the primary's language codes are still accepted and served by the next engine.

### Example

Announcements that must not fail silently, with a local engine first and a cloud one behind it:

```yaml
action: tts.speak
target:
  entity_id: tts.tts_fallback
data:
  media_player_entity_id: media_player.kitchen
  message: The washing machine has finished.
```

And an alert so the outage is not hidden from you:

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.tts_fallback_problem
    to: "on"
    for: "00:10:00"
actions:
  - action: notify.notify
    data:
      message: >-
        The primary speech engine is failing:
        {{ state_attr('binary_sensor.tts_fallback_problem', 'error') }}
```

## Entities

For a chain named `TTS fallback`:

| Entity | What it shows |
| :--- | :--- |
| `tts.tts_fallback` | The chain. Use it wherever a TTS entity is expected. |
| `binary_sensor.tts_fallback_problem` | On from the primary's first failure until the primary serves a request again. |
| `sensor.tts_fallback_served_by` | The engine that served the last request. Attributes: each engine's last error, whether it is being skipped, and a count of requests served by a fallback. |

The "served by" sensor has no value from a restart until the first request.

## Troubleshooting

- **Which engine answered, and why not the first?** Look at the "served by" sensor's attributes: each engine has its last error and whether it is being skipped.
- **A repair says an engine no longer exists.** The entity was deleted. Open the chain's settings and remove or replace it.
- **A repair says fallback speech stays cached.** Home Assistant changed how its TTS cache works. Failover still works; update the integration or report it.
- **A request in some language is refused.** The chain accepts its primary's language codes only; see above.
- **Reporting a problem.** Download the diagnostics from the chain's entry (three-dot menu) and attach them. They hold the chain's settings and each engine's state, and no credentials.

## Limits

- A chain cannot contain another Entity Fallback entity.
- Text-to-speech failover stops at the first chunk of audio.
- The handling of the TTS cache and the calls into the wrapped engines rely on parts of Home Assistant that are not a public API. A Home Assistant release can break them; the tests in this repository run weekly against the newest stable and beta releases to catch that.
- Legacy TTS and STT providers (set up under `tts:` or `stt:` in YAML, without an entity) and conversation agents that are not entities are not supported.
- Conversation failover has been tested with simulated agents only, not yet against a real language-model outage.

## Planned

- AI Task.

## Development

```sh
uv run pytest -q
uv run ruff check . && uv run ruff format --check . && uv run mypy
```

The tests run a real Home Assistant core with fake engines. To add a kind of entity: add its module next to `tts.py` and `stt.py`, an entry in `KINDS` in `const.py`, and its translations. A test checks that each kind is complete.

## License

MIT
