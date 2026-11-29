# Verse recitation plan (V1–V3)

Goal (director, 2026-11-17): the three first verses recited **in full**, in Tamil, "done properly".

"Properly" means:
- Correct Tamil phonetics: ழ (zh), ள (L), ண (N), ற (R), ன/ந, and long vs short vowels.
- The **venba** metre: the natural pauses at each line end and the closing *thanichol* ("- செய்ய", "- நன்புருகி", "- செருக்கிளரும்").
- A devotional recitation register (Araiyar or Adhyapakam style), not a news-reader voice.
- A distinct voice per Alvar: Poigai calm and measured; Bhoothathalvar warm and full; Peyalvar rapt and breathless.

## Option A: human recitation (gold standard)

1. Someone who recites Divya Prabandham (the director, a family member or an adhyapakar) records each verse on a phone in a quiet room: about 15–25 s each, 2–3 takes.
2. Use the recordings directly as the verse audio, or give each Alvar his own timbre with Higgsfield voice cloning (`seed_audio` with the recording as an `audio_references` input) while keeping the reciter's pronunciation and rhythm.
3. Lip sync the character to the final audio (`sync_so`).

Cost: free to record; voice conversion is about 1 credit per verse.

## Option B: AI text-to-speech from Tamil script

Test V1 on two engines, using the Tamil script (more reliable than transliteration):
- ElevenLabs v4: 0.69 credits
- Seed Audio 1.0: 0.90 credits

The director judges pronunciation and metre. If either passes, generate V2 and V3 the same way, with a per-Alvar voice.

## Decision (director, 2026-11-17)

**Option A: a real person sings/recites the verses.** One singer will sing all three pasurams, in the **adhyapakam** style (the traditional chanting style of the Divya Prabandham). The Option B test (ElevenLabs v4, Seed Audio) was rejected. AI voices remain only for the English narration and dialogue, subject to their own test.

## Recording guide (Option A)

Record one file per verse, 2–3 takes each:

| File | Verse | Who sings it in the film |
|---|---|---|
| `v1-take1.wav`, `v1-take2.wav`, ... | V1 வையம் தகளியா (Mudhal Thiruvandhathi 1) | Poigai Alvar |
| `v2-take1.wav`, ... | V2 அன்பே தகளியா (Irandam Thiruvandhathi 1) | Bhoothathalvar |
| `v3-take1.wav`, ... | V3 திருக்கண்டேன் (Moonram Thiruvandhathi 1) | Peyalvar |

- **Where:** a quiet room with soft furnishings (curtains, bed or sofa), not a bathroom or an empty hall; fans and AC off.
- **How:** a phone's voice-memo app is fine. Hold the phone 20–30 cm from the mouth, slightly to the side, and keep the same distance for all takes.
- **Take:** 2 seconds of silence, then the full verse, then 2 seconds of silence. A clear restart is fine.
- **Format:** WAV if possible; m4a/mp3 from the phone is OK. Do not add effects or reverb.
- **Drop the files in:** `films/mudhal-alvars/audio/recordings/`

After recording:
1. The director picks the best take of each verse.
2. Clean-up (noise reduction, loudness), keeping the voice untouched.
3. Optional: give each Alvar his own timbre with Higgsfield voice conversion, keeping the singer's pronunciation and rhythm, if one singer records all three. The director approves it by ear, and the original is kept if the conversion harms the singing.
4. The verse audio drives the scene timing and the lip sync (`sync_so`) of the singing Alvar.

## Singer and style (director, 2026-11-17)

- **One singer** for all three pasurams.
- **Style: adhyapakam.** Measured, rhythmic chanting that follows the venba metre, rather than raga singing. The verse scenes (6, 7 and 8) are timed to the recordings, not the other way round.
- **One voice, three Alvars.** Default: keep the singer's voice untouched for authenticity. Optionally test voice conversion on one verse to give each Alvar a slightly different timbre; it is used only if the director approves it by ear and the chant's pronunciation and rhythm are intact.
