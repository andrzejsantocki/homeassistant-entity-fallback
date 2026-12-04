# Entities

For a text-to-speech chain named `TTS fallback`:

| Entity | What it shows |
| :--- | :--- |
| `tts.tts_fallback` | The chain. Use it wherever a text-to-speech entity is expected. |
| `binary_sensor.tts_fallback_problem` | On from the primary's first failure until the primary serves a request again. Attributes: the primary, its last error and when it happened. |
| `sensor.tts_fallback_served_by` | The entity id of the engine that served the last request. Attributes: each engine's last error and whether it is being skipped, and a count of requests served by a fallback. |

Chains of the other kinds have the same three, with `stt.` or `conversation.` for the chain itself.

The "served by" sensor has no value from a restart until the first request. The problem sensor only changes on a request: an engine that goes down while nobody uses the chain is noticed by the next request.

## Using the chain

```yaml
action: tts.speak
target:
  entity_id: tts.tts_fallback
data:
  media_player_entity_id: media_player.kitchen
  message: The washing machine has finished.
```

In an Assist pipeline, choose the chain as the pipeline's speech-to-text, conversation agent or text-to-speech.

[![Open your voice assistants.](https://my.home-assistant.io/badges/voice_assistants.svg)](https://my.home-assistant.io/redirect/voice_assistants/)

## Alerting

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
