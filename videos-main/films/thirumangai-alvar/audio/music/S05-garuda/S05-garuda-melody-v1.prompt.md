# S05 Garuda vision: nadaswaram melody v1 (proposal, waiting for the director)

Director 2026-11-23 (chat, §5): "add some melodious nadaswaram music that reaches a high at 1:58 when lord appears on
garuda. should hit one more high at 2:23, tapers down at 2:48 (becomes 0). show me the melody first".

Source: ElevenLabs Music v2.5 via Higgsfield MCP, one job with batch_size 3 (job ids c59efab4 = -a, 89247d78 = -b,
13dbb1ea = -c), 30.54 credits (3 x 10.18), balance 417.60 -> 387.06. Prompt: see the job params (nadaswaram + thavil
+ sruti drone, raga feel Kalyani, timed build / two highs / descent, instrumental). The model ignored the 70 s length
(124 s each) and left long digital-silence gaps in -a and -b; -c is continuous from 1.5 to 81.6 s and is used.

Edit of -c (ffmpeg): keep 0-37.5 s and 44.5-90 s, joined with a 1.5 s qsin crossfade (8.5 s of the quiet dip between
the two highs removed), +8 dB, 2 s fade-in, qsin fade-out from 52.0 s to silence at 76.67 s.
Placement in §5 (cut time): starts 1:31.5; measured highs at 1:58.0 and 2:23.0; silent at 2:48.17 (section end).
In the preview the music is ducked under the narration (sidechain, ratio 6) and mixed with the S05-v004 sound.
Files: nadaswaram-v1-{a,b,c}.mp3 (raw), S05-garuda-melody-v1.wav/.mp3 (edited, aligned to 1:31.5),
S05-music-preview-1m25-2m48.mp4 (picture + mix, 1:25 to 2:48).
