# Speech-to-text chains

The shared rules are in [How failover works](how-it-works.md). This page is what is specific to speech-to-text.

## Timeout

The clock starts with the first audio the engine receives and restarts with every further piece. The engine fails if that long passes after the audio has stopped without a transcription.

## The same audio for every engine

The audio is kept while it streams to the first engine. If that engine fails, the next one is given the audio from its start and then follows the live stream.

## Results

- An empty transcription is a result (nobody spoke), not a failure.
- Only the final transcription is returned. Partial transcripts from an engine are not passed on.

## Audio formats

The chain accepts the formats that every one of its engines accepts. If the engines have none in common, it accepts what the first one does, and an engine that cannot take the audio of a request is passed over.

## Not supported

Legacy providers, set up under `stt:` in YAML and without an entity.
