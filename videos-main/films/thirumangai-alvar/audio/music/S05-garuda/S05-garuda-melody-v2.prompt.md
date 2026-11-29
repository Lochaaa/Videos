# S05 Garuda vision: Carnatic ensemble melody v2 (proposal)

Director 2026-11-23 (chat) on v1: "The sound is from one instrument only. ideally we can do in south indian classic
style with mrundangam, violin with crescendos at specific moments."

Source: ElevenLabs Music v2.5 via Higgsfield MCP, one job batch_size 3 (f70a8c56 = carnatic-v2-a, 1dd6bc35 = -b,
0e15cc75 = -c), 80 s each, 34.89 credits; prompt in the job params (lead violin with gamakas, mridangam, nadaswaram
answering, veena/flute colours, tanpura; raga feel Kalyani; soft alapana -> first crescendo -> breath -> second,
grander crescendo -> long diminuendo to silence; no gaps; instrumental). No timestamps in the prompt (v1's timed prompt
made the model insert silences).
Chosen: -c (build to 38.5 s, second high 55.5 s, sustain, fade 72-78 s). -a: highs only 16 s apart; -b: one late climax.
Edit (ffmpeg): c 0-50.8 s + c 43.0-80 s joined with a 0.3 s qsin crossfade (the 7.5 s phrase 43.0-50.5 plays twice;
join point chosen by spectral match 0.82), start trimmed at 10.5 s, +2 dB, 3 s fade-in, qsin fade-out 55.5 s -> silent.
Placement in §5: enters 1:30.0; measured highs 1:58.0 and 2:22.5; silent by 2:48. Preview: ducked under narration
(sidechain ratio 6), mixed with S05-v004 sound.
