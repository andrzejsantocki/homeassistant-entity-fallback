# Changelog

## Unreleased

- **Conversation chains.** Failover between conversation agents. An agent is only replaced while it has called no tool and produced no text, so nothing is done or said twice.
- **Per-engine forms.** The raw overrides box is gone. Tick "Review each engine's settings" to get one form per engine with its language, voice and timeout, offered from what the engine reports. Existing settings are kept and need no migration.
- **Reorder by dragging.** The engine list can be reordered in place.
- **Repair when an engine no longer exists.** A chain that points at a deleted entity raises a repair naming it. An engine that is only off is not reported; that is what the problem sensor is for.
- **Follows renamed engines.** Changing an engine's entity id updates the chains that use it.
- **Cache clean-up fails soft.** If Home Assistant changes how its TTS cache works, the integration reports it once as a repair and stops trying, and failover carries on.
- **Diagnostics.** Download a chain's settings and the state of each engine from its entry.
- **Spanish translation.**
- **Icon.**
- Development: lint and strict type checks in CI; the tests also run weekly against the newest stable and beta Home Assistant. Tested with 2026.11 and 2026.12.

## 0.1.0

First release: failover chains for text-to-speech and speech-to-text, with a circuit breaker, a problem sensor and a "served by" sensor per chain.
