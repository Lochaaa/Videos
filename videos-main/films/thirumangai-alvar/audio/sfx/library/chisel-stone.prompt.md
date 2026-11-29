# chisel-stone

- kind: spot (spot effect)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 6 s
- job id: f59d36da-872d-4f19-b53e-5bca404054eb
- cost: 1.5 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)

## Prompt (sent verbatim)

A stone carver's iron chisel struck with a wooden mallet into granite: slow, steady taps, small stone chips falling. Natural recording outdoors. No music, no voices.

## QA (2026-11-23, measured)

- duration 6.0 s, peak -12.1 dBFS, RMS -46.7 dBFS, clipped samples 0, spectral centroid 4554 Hz, flatness 0.05
- verdict: OK: taps from 2.9 s (used from in: 2.9); also chisel-distant (low-pass + echo).
