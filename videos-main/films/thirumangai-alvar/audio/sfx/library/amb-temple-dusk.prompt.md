# amb-temple-dusk

- kind: bed (ambience bed, looped/shuffled by tools/sfx_layer.py)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 15 s
- job id: ffab8dac-bf6b-4978-8569-6a7909cda8fb
- cost: 3.75 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)

## Prompt (sent verbatim)

Ambience outside a South Indian village temple at dusk: many birds settling in the trees for the night (mynas, parakeets, a few distant crows), a soft warm evening breeze, faint far-off village stillness. Natural field recording, steady level, seamless loop. No bells, no music, no voices, no vehicles, no modern sounds.

## QA (2026-11-23, measured)

- duration 15.0 s, peak -1.6 dBFS, RMS -16.5 dBFS, clipped samples 0, spectral centroid 3809 Hz, flatness 0.056
- verdict: OK with range 0-9.8 s: level drops 7 dB at 10 s and a transient at 13.5 s (kept out of the loop).
