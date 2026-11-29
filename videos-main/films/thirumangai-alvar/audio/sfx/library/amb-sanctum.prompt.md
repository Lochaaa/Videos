# amb-sanctum

- kind: bed (ambience bed, looped/shuffled by tools/sfx_layer.py)
- model: mirelo_text_to_audio (Higgsfield MCP, generate_audio_batch)
- duration requested: 15 s
- job id: a05806a9-672d-48c1-ac4b-94a8d131f91b
- cost: 3.75 credits (0.25 credits/s, estimate_audio_cost)
- generated: 2026-11-23 (director request 2026-11-23: natural sounds / bells for the section cuts)

## Prompt (sent verbatim)

Ambience inside an ancient stone temple sanctum at night: deep, still, quiet air; the faint soft flutter of small oil lamp flames; very distant soft night insects outside; a warm, subtle stone room tone. Natural field recording, steady and even level, seamless loop. No bells, no chanting, no music, no voices, no modern sounds.

## QA (2026-11-23, measured)

- duration 15.0 s, peak -1.5 dBFS, RMS -23.9 dBFS, clipped samples 0, spectral centroid 2194 Hz, flatness 0.021
- verdict: OK. Steady stone room tone + faint lamp flutter (env std 1.9 dB); no hidden drone/music (no sustained partial 200-1500 Hz).
