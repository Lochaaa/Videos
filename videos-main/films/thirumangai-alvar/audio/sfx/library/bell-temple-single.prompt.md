# bell-temple-single

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 6 s
- job id: efc63b88-2c93-416c-9977-c5f213a10d98
- cost: 1.5 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)

## Prompt (sent verbatim)

One single strike of a large bronze temple bell inside a stone temple: a deep, warm, pure tone that rings and slowly decays into silence. Only one strike, nothing else. Natural recording. No music, no voices, no chanting.

## QA (2026-11-23, measured)

- duration 6.0 s, peak -10.7 dBFS, RMS -28.8 dBFS, clipped samples 0, spectral centroid 560 Hz, flatness 0.006
- verdict: OK. One strike, clean decay -19 -> -47 dBFS over 6 s; real bell partials (247, 621, 810, 1485 Hz). Also used as bell-temple-distant (low-pass + echo).
