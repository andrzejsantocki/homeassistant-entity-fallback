# Entity Fallback

A Home Assistant integration that puts several entities of the same kind behind one, and fails over between them. Today it supports text-to-speech (TTS) and speech-to-text (STT).

You build a **chain**: an ordered list of existing engines. The chain appears as a normal `tts` or `stt` entity. Point your Assist pipeline, `tts.speak` calls and automations at it. Requests go to the first engine; if it fails or does not answer in time, the next one serves the same request.

## Why

Home Assistant has no failover for speech engines, and a TTS failure is silent. `tts.speak` returns as soon as the speaker has been handed a URL. If the engine fails when the speaker fetches that URL, nothing plays and no error reaches your script, so `continue_on_error` and similar cannot help.

## What it does

- **No cost when healthy.** The request goes straight to the first engine. Nothing is checked beforehand.
- **Fails over on error, timeout or an empty result.**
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

## Installation

Requires Home Assistant 2026.11 or newer.

1. In HACS, open the menu, choose **Custom repositories**, add `https://github.com/miguelangel-nubla/homeassistant-entity-fallback` with type **Integration**.
2. Install **Entity Fallback** and restart Home Assistant.

## Configuration

**Settings → Devices & services → Add integration → Entity Fallback**, then choose the kind of chain.

| Field | Meaning |
| :--- | :--- |
| Name | Becomes the entity id: a text-to-speech chain named `TTS fallback` is `tts.tts_fallback`. |
| Engines | The entities of the chain, in order of preference. The first is the primary. |
| Timeout | Seconds an engine may stay silent once it has its input before the next one is tried. Default 5 for TTS, 8 for STT. |
| Cooldown | Seconds a failed engine is skipped. Default 300. |
| Per-engine overrides | Optional. See below. |

All of it can be changed later with **Configure** on the chain.

### The chain looks like its primary

The chain offers the languages, voices and options of its first engine, so it can replace that engine wherever it was used. A request's options (such as the voice) go to the primary only, because a voice name means nothing to another engine.

A fallback engine is asked for the requested language, or the closest one it supports (`es_ES` becomes `es`). To set its language, voice or timeout yourself, add an override keyed by its entity id:

```yaml
tts.piper:
  language: es_ES
  options:
    voice: es_ES-davefx-medium
tts.google_translate_en_com:
  language: es
  timeout: 8
```

The chain remembers its primary's languages and options across restarts. If the primary's integration fails to load (its server is off when Home Assistant starts), requests in the primary's language codes are still accepted and served by the next engine.

## Entities

For a chain named `TTS fallback`:

| Entity | What it shows |
| :--- | :--- |
| `tts.tts_fallback` | The chain. Use it wherever a TTS entity is expected. |
| `binary_sensor.tts_fallback_problem` | On from the primary's first failure until the primary serves a request again. |
| `sensor.tts_fallback_served_by` | The engine that served the last request. Attributes: each engine's last error, whether it is being skipped, and a count of requests served by a fallback. |

The "served by" sensor has no value from a restart until the first request.

## Limits

- A chain cannot contain another Entity Fallback entity.
- Text-to-speech failover stops at the first chunk of audio.
- The handling of the TTS cache and the calls into the wrapped engines rely on parts of Home Assistant that are not a public API. A Home Assistant release can break them; the tests in this repository run weekly to catch that.
- Legacy TTS and STT providers (set up under `tts:` or `stt:` in YAML, without an entity) are not supported.

## Planned

- Conversation agents, retrying only when no tool has been called and nothing has been spoken yet.
- AI Task.
- Per-engine forms instead of the overrides box.

## Development

```sh
uv run pytest -q
```

The tests run a real Home Assistant core with fake engines. To add a kind of entity: add its module next to `tts.py` and `stt.py`, an entry in `KINDS` in `const.py`, and its translations. A test checks that each kind is complete.

## License

MIT
