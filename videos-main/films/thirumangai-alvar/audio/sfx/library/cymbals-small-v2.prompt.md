# cymbals-small-v2

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 4 s
- job id: cba1d97e-3c17-4ea7-9bc8-1eea6bd5881f
- cost: 1 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)
- note: retry of cymbals-small.mp3 (rejected in QA: near-silent until the last 0.25 s, no cymbal partials)

## Prompt (sent verbatim)

Two small brass hand cymbals (talam) clinked together softly four times at an even pace, each clink a bright, high metallic ting that rings for a moment. Close, natural recording in a quiet stone hall. No music, no voices, no singing, no drums.

## QA (2026-11-23, measured)

- duration 4.0 s, peak -2.8 dBFS, RMS -25.4 dBFS, clipped samples 0, spectral centroid 2489 Hz, flatness 0.013
- verdict: OK: one bright metallic ting (strong partial 1582 Hz), clean decay (one stroke, not four).
