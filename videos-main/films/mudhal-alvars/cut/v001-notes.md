# Cut v001: notes (editor-sound, 2026-11-17)

Built by `tools/assemble_cut.py mudhal-alvars v001`. Verse stems built by `tools/clean_verse.py` (commands in each `audio/stems/*-clean.json`). No credits spent; files on disk only.

## What is in it
- **Picture:** all 63 shots (all `motion_ok`), each the `motion.approved` take, in shots.yaml order, 1280x720, 24 fps, hard cuts only. **6146 frames = 4:16.083** (= sum of round(duration_s x 24); shots.yaml says 256.1 s before rounding). One H.264 encode straight from the approved takes (one filtergraph, no intermediate generations). Each shot's frame count was checked before the encode, and every frame of the master was matched back to its intended source frame.
- **Conform:** head trims everywhere except:
  - S03-030 uses `trim` 0.9-3.9 s.
  - S04-030 uses `trim` 0-2.9 s. That gives 70 frames for a 72-frame shot, so the **last frame is held 2 frames**.
  - S05-022/024/026: the 4 s takes are sped up 3.2x into 31 frames, from the take's first frame to its last (eyes fully open).
  - **S07-070: the take is 143 frames for 144, so the last frame is held 1 frame.**
- **Sound:** the singer's three verses only, placed so each recording's 0.0 s sits on the first frame of its first verse shot. V1 starts at S06-010 (2:04.875), V2 at S07-010 (2:37.042), V3 at S08-050 (3:22.958). Each plays continuously; placement verified sample-exact in the final file. Silence everywhere else.
- **Verse clean-up** (the voice itself untouched):
  - 60 Hz 2-pole high-pass on all three.
  - V1: head click 0-0.37 s muted, plus light FFT noise reduction (-6 dB, profile from the room tone at 0.45-0.9 s). It lowers the room tone by 5.6 dB and changes the voice spectrum by 0.5 dB or less from 100 Hz to 8 kHz.
  - No NR on V2: it would gain only 2.5 dB and dull 10 kHz by 2 dB. No NR on V3: it is already clean.
  - 20-30 ms fades at each end, one static gain to **-16.0 LUFS** each (true peak -2.7 / -3.5 / -5.8 dBTP; no compression or limiting).
- **Captions:**
  - Placeholders (yellow monospace in a box) for the 11 narration lines and 8 dialogue lines, each over its shot. Where the action says "narration continues", the caption spans both shots: S01-030+040, S06-070+080, S07-060+070, S09-010+020. The two longest of those (S06-070, S07-060) are split in two at their colon.
  - Placeholder title card in S09-040.
  - Verse English subtitles (see flag 1).
  - Also in `v001.srt`.

## Missing (not made yet)
Narration voice, the 8 dialogue voices and lip sync, music, storm/rain/ambience and effects, the designed title card, the final subtitle style, credits. Overall mix loudness target (-14 LUFS) still to set once those exist; v001 reads -15.9 LUFS (verses only).

## For the director
1. **Verse subtitles: please confirm they are approved.**
   - The script.md section header says "verse text and English subtitles approved by the director (2026-11-17)". The paragraph under it still calls the SUBTITLE lines "draft translations [that] also need the director's check".
   - I used the script.md SUBTITLE text word for word, split only at its own commas/semicolons and timed to the sung phrases (`audio/verse-subtitles.yaml`). Nothing was reworded or translated.
   - V2's last clause follows English word order, not the Tamil line order.
2. **Three verse cuts land mid-phrase.** The timing block flagged these splits as "inferred, not checked by ear". There is a short breath close by in each case:
   - S06-040/050 is at V1 13.08 s; there is a breath at about 13.4-13.6 s (about 8-12 frames later).
   - S07-040/050 is at V2 17.00 s; there is a pause at 16.46-16.60 s (about 10 frames earlier), or a syllable gap at about 17.05-17.12 s (1-3 frames later).
   - S08-060/070 is at V3 7.00 s; there is a breath at 7.32-7.56 s (about 8-13 frames later).
   - Moving those cuts means changing shot durations (yours to approve).
   - All other verse cuts sit in sung pauses. The largest drift is +1.0 frame, at S08-100 (in the 17.80-18.29 s pause).
3. In the Scene 8 darshan close-ups the bottom-centre subtitle sits over Perumal's figure (lower hand / waist). Consider placement for the final.
4. V3 has a soft ~0.1 s breath/rustle in its tail silence at 23.8 s (S08-110, frame 5442). It is left in.
