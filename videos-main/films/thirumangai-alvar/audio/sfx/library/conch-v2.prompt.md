# conch-v2

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 6 s
- job id: e118cddb-7246-4f47-94c5-792508363494
- cost: 1.5 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)
- note: retry of conch.mp3 (rejected in QA: two 50 ms clicks on a -46 dBFS noise floor, no sustained note)

## Prompt (sent verbatim)

A conch shell (shankha) blown in a temple: one long, continuous, deep horn-like note held steadily for about four seconds, swelling and then fading away, heard from across an open temple courtyard at dawn with soft natural echo. Natural recording. No music, no voices, no clicks.

## QA (2026-11-23, measured)

- duration 6.0 s, peak -11.5 dBFS, RMS -28.1 dBFS, clipped samples 0, spectral centroid 2332 Hz, flatness 0.021
- verdict: REJECTED: a breathy swelling noise with no pitched note (no harmonic peaks). No conch in the plan (retry budget used).
