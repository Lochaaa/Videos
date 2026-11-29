# sword-draw

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 3 s
- job id: b846d981-136c-4f59-adbb-e98e83d7c551
- cost: 0.75 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)

## Prompt (sent verbatim)

A long steel sword slowly drawn and lifted: a soft metallic slide and a gentle ring of the blade. Close, natural recording. No music, no voices.

## QA (2026-11-23, measured)

- duration 3.0 s, peak -18.6 dBFS, RMS -51.6 dBFS, clipped samples 0, spectral centroid 6124 Hz, flatness 0.071
- verdict: REJECTED: near-silent (a click, then -50..-60 dBFS). Not used. Regenerated once as sword-draw-v2.
