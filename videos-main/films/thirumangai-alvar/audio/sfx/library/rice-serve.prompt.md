# rice-serve

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 3 s
- job id: 96b1c3dc-03e0-4646-8ccb-ded103e993bb
- cost: 0.75 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)

## Prompt (sent verbatim)

A brass ladle serving a mound of soft cooked rice onto a fresh banana leaf: a soft wet pat and the leaf rustling. Close, natural recording. No music, no voices.

## QA (2026-11-23, measured)

- duration 3.0 s, peak -30.1 dBFS, RMS -55.2 dBFS, clipped samples 0, spectral centroid 7159 Hz, flatness 0.072
- verdict: REJECTED: near-silent (mean -55 dBFS). Not used, not regenerated (its shots are all under narration).
