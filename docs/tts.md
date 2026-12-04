# Text-to-speech chains

The shared rules are in [How failover works](how-it-works.md). This page is what is specific to text-to-speech.

## Timeout

The clock starts when the engine has received text and restarts with every further piece of text. The engine fails if that long passes without its first audio.

## Until the first audio

Failover happens up to the first chunk of audio. After that the listener has heard part of the answer, so a failure in the middle of the audio is passed on. It still trips the [circuit breaker](how-it-works.md#circuit-breaker), so the next request goes to the next engine.

An engine that stalls after its first audio is not cut off. A limit there would also cut slow engines that are working.

## Streamed text

Text that arrives as a stream, such as an Assist answer from a language model, is kept as it arrives. If the first engine fails, the next one is given the text from its start and then follows the live stream.

## Cache

Home Assistant caches speech by the entity that was asked, which is the chain. Audio produced by a fallback is therefore removed from the cache after it is served. Otherwise the phrase would keep the fallback's voice after the primary is back.

## Voices and options

A request's voice and options go to the primary only. See [The chain looks like its primary](configuration.md#the-chain-looks-like-its-primary).

## Not supported

Legacy providers, set up under `tts:` in YAML and without an entity.
