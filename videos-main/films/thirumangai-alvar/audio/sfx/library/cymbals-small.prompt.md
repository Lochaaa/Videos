# cymbals-small

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 4 s
- job id: 78d1db7e-0f05-4610-abe8-8ab1bd68d2a0
- cost: 1 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)

## Prompt (sent verbatim)

Small brass hand cymbals struck softly together a few times, keeping time, a bright clear ring, then fading. Natural recording in a stone hall. No music, no voices, no singing.

## QA (2026-11-23, measured)

- duration 4.0 s, peak -22.0 dBFS, RMS -47.6 dBFS, clipped samples 0, spectral centroid 2084 Hz, flatness 0.029
- verdict: REJECTED: silent until the last 0.25 s. Regenerated once as cymbals-small-v2.
