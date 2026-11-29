# sword-draw-v2

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 3 s
- job id: dbd7c183-6dd2-4c53-b33e-5992f6e966cf
- cost: 0.75 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)
- note: retry of sword-draw.mp3 (rejected in QA: near-silent, a click then -50..-60 dBFS)

## Prompt (sent verbatim)

Close sound of a long steel sword being drawn out of a leather scabbard: a clear, continuous metallic scrape lasting about one second, ending in a bright ringing shimmer of the blade that fades. Natural foley recording. No music, no voices.

## QA (2026-11-23, measured)

- duration 3.0 s, peak -2.0 dBFS, RMS -30.8 dBFS, clipped samples 0, spectral centroid 2208 Hz, flatness 0.018
- verdict: OK. Metallic scrape at 0.5 s (-20 dBFS) and small rings at 1.25/2.25 s.
