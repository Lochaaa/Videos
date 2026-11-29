# Cut v031-te5: re-voiced Telugu narration (2026-11-23)

Director (terminal): "update this audio for mudal alvar video" (`~/Downloads/Mudhal Alwar.mp3`, kept as
`audio/voice/te-narration/incoming/20261123-Mudhal_Alwar.mp3`). No credits spent; nothing sped up or moved.

- The file is the te4 narration stem re-voiced: 4:00.83 (= the cut), mono 44.1 kHz. Envelope match with
  `voice-stem-v031-te4` r = 0.99 at 0 ms offset; different voice (median pitch ~148 Hz vs ~167 Hz). Placed at t = 0.
- Built with the new `tools/swap_voice_stem.py mudhal-alvars v031-te4 v031-te5 <file>`: each of the 9 narration
  spans gain-matched to its te4 loudness (+0.2 .. +1.7 dB, the new voice was quieter), 70 Hz high-pass, peak limit
  -2 dBFS on the voice (like te4's loudnorm TP=-2), then onto te4's ambience/music bed with the same ducking
  (`bed-me-v031-te4.wav`); 6 samples of voice+bed over the 0.89 ceiling limited instead of turning the film down.
  Verses (v3), master +1 dB, 1.5 s fade: as te4.
- Picture = te4 (identical EDL: 64 shots, 5,780 frames, 1920x1080; S04-030 2-frame hold as before).
- Subtitles: `subs-v031-te5.srt` = te4's (same words, same timing).
- Outputs: `v031-te5-1080.mp4` (Telugu subtitles), `v031-te5-clean-1080.mp4` (no text); both -14.7 LUFS / -0.4 dBTP,
  same as te4. Narration pitch checked in the final files at 0:05-0:35, 0:45-1:05, 3:30-3:55: new voice throughout.
