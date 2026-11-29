# conch

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 6 s
- job id: 83002601-c978-4762-be40-11c6a63af316
- cost: 1.5 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)

## Prompt (sent verbatim)

A conch shell blown once in a long, steady, sacred note, heard from a temple across the water in the early morning, natural reverberation fading out. Natural recording. No music, no voices.

## QA (2026-11-23, measured)

- duration 6.0 s, peak -1.0 dBFS, RMS -32.1 dBFS, clipped samples 0, spectral centroid 2036 Hz, flatness 0.026
- verdict: REJECTED: two 50 ms clicks on a -46 dBFS floor, no sustained note. Regenerated once as conch-v2.
