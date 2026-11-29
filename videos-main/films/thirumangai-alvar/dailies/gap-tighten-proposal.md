# Gap tightening proposal, §1-§9 (2026-11-23)

Director 2026-11-23: "tighten the video to suit the audios and remove any narrative gaps."

**Proposal only. Nothing in shots.yaml, tools, cuts or the inbox was changed.** The machine-readable list is `dailies/gap-tighten-proposal.json` (one entry per shot: old/new `duration_s` and `breath_s`, reason, gap before and the gap after estimated by the dry-run).

## How it was measured and checked

- Gaps come from the plain section cuts' EDLs: `S01-v005`, `S02-v005`, `S03-v003`, `S04-v003`, `S05-v002`, `S06-v003`, `S07-v003`, `S08-v001`, `S09-v002`. For each narration line, gap = next line's cut time (or the section end) minus the end of this line's speech (`at + end - a0`). The silences measured in those cuts' audio (ffmpeg silencedetect, -38 dB) agree with this arithmetic to within 0.05 s (S09-130: 0.12 s, the last word ends a little before its timing-file end).
- Target: the next line follows after the narrator's own pause, the same pause section_cut keeps (capped at 1.0 s; floored here at 0.6 s). A line counts as a gap when it runs on more than 1.1 s and at least 0.15 s past that pause. Planned silent shots become short beats; montage plates keep >= 1.5 s, other shots >= 2.0 s, wide shots >= 2.5 s.
- Every trim that removes more than about 0.25 s of a take was checked against the take's frames (contact strips every 0.5 s, the post file the cut uses); where the action completes later, the shot is kept longer (marked below). Breath (`breath_s`) is removed first, then `duration_s`.
- Verified with `tools/section_cut.py --dry-run` (the current version, 23:35, with `verse_audio` support) on scratch copies: the baseline is the current shots.yaml (23:32, which already has the other agent's verse-slot durations), and the proposal is that file with only the duration_s/breath_s below changed. The tool cannot be pointed at another shots.yaml, so it was run from a scratch root (copied tool, symlinked film folder, the shots.yaml copy). Before the verse refits, the same baseline reproduced the nine EDLs above exactly.

## Summary

| § | cut used | gaps > 1.1 s before | after | shots changed | section length now | after | saved |
|---|---|---|---|---|---|---|---|
| 1 | S01-v005 | 10 | 1 | 11 | 114.25 s | 107.04 s | **7.21 s** |
| 2 | S02-v005 | 19 | 8 | 18 | 192.29 s | 167.75 s | **24.54 s** |
| 3 | S03-v003 | 8 | 1 | 9 | 88.29 s | 82.50 s | **5.79 s** |
| 4 | S04-v003 | 27 | 2 | 28 | 215.50 s | 205.83 s | **9.67 s** |
| 5 | S05-v002 | 20 | 5 | 15 | 168.17 s | 158.04 s | **10.13 s** |
| 6 | S06-v003 | 13 | 4 | 16 | 164.46 s | 153.79 s | **10.67 s** |
| 7 | S07-v003 | 21 | 9 | 16 | 291.17 s | 270.83 s | **20.34 s** |
| 8 | S08-v001 | 19 | 4 | 24 | 173.25 s | 149.21 s | **24.04 s** |
| 9 | S09-v002 | 9 | 5 | 7 | 87.00 s | 78.96 s | **8.04 s** |
| **film** | | 146 | 39 | 144 | 1494.38 s | 1373.95 s | **120.43 s** |

"Section length now" is the dry-run of the current shots.yaml (so §6, §7 and §9 already include the verse-slot refits); "gaps after" still counts the planned silences that stay (verse slots, the Garuda vision, the kept beats listed below).

## §1 (S01-v005): 11 shots, saves 7.21 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S01-010 | N01-001 | 5.7 → 3.5 | 2.0 → 0.0 | 7.71 → 3.50 | 5.21 | 1.00 | opening title line; picture ran on 5.2 s before N01-002. Re-render the still move at 3.50 s so the push from the pair ends on the Alvar's face. (see notes) |
| S01-030 | N01-003 | 2.13 → 2.0 | - | 2.12 → 2.00 | 1.21 | 1.01 | name plate 1 ends in the pause after "Parakaludu ani" (1.79-2.18 s into the line). |
| S01-034 | N01-003 | 2.13 → 2.0 | - | 2.12 → 2.00 | 1.21 | 1.01 | name plate 2; with S01-030 and S01-037 the three names fit the line plus its 1.0 s pause. |
| S01-037 | N01-003 | 2.14 → 2.17 | - | 2.12 → 2.17 | 1.21 | 1.01 | last name plate of N01-003. Re-render the still move at 2.17 s so the tilt up the vel's shaft completes. |
| S01-040 | N01-004 | 4.6 → 4.46 | - | 4.58 → 4.46 | 1.16 | 1.04 | tail after N01-004. |
| S01-060 | N01-006 | 8.0 → 7.79 | - | 8.00 → 7.79 | 1.21 | 1.00 | tail after N01-006. |
| S01-130 | N01-014 | 4.3 → 4.17 | - | 4.29 → 4.17 | 1.16 | 1.04 | tail after N01-014. |
| S01-170 | N01-019, N01-020, N01-021 | 4.4 → 3.92 | - | 4.42 → 3.92 | 1.30 | 0.80 | tail after N01-019..021 (director 2026-11-23 trimmed it to line + 0.5 s; now line + its own 0.77 s pause). |
| S01-190 | N01-023 | 3.4 → 3.0 | - | 3.42 → 3.00 | 1.46 | 1.04 | tail after N01-023. |
| S01-210 | N01-025 | 6.2 → 6.0 | - | 6.21 → 6.00 | 1.23 | 1.02 | tail after N01-025. |
| S01-220 | N01-026 | 4.5 → 3.29 | - | 4.50 → 3.29 | 2.22 | 1.01 | section end: the kumuda is fully open by 2.3 s of the take. (see notes) |

Still over 1.1 s after the proposal: S01-080 1.13 s.

## §2 (S02-v005): 18 shots, saves 24.54 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S02-040 | N02-005 | 6.0 → 5.38 | - | 6.00 → 5.38 | 1.64 | 1.01 | tail after N02-005; she has picked the flower by 2.5 s. |
| S02-050 | N02-006 | 5.7 → 4.96 | - | 5.71 → 4.96 | 1.76 | 1.01 | tail after N02-006. |
| S02-090 | N02-010 | 5.6 → 2.5 | - | 5.58 → 2.50 | 4.10 | 1.02 | N02-010 is a 1.5 s line; the two-shot plays no further action (no push-in in the take). |
| S02-110 | N02-012 | 3.6 → 2.6 | - | 3.58 → 2.58 | 3.80 | 1.21 | the laugh and the hand at her mouth land by 2.25 s; N02-012 continues onto S02-120. |
| S02-120 | N02-012 | 3.6 → 2.0 | - | 3.58 → 2.00 | 3.80 | 1.21 | the reaction close-up: calm look and kind smile read from the first frame. |
| S02-140 | N02-014 | 5.8 → 4.54 | - | 5.79 → 4.54 | 2.27 | 1.02 | tail after N02-014; prostration complete by 2.5 s, scarf settled by 3.3 s. |
| S02-150 | N02-015 | 4.8 → 3.33 | - | 4.79 → 3.33 | 2.32 | 0.86 | tail after N02-015; the warm glow is back by 3.3 s. |
| S02-170 | N02-017 | 6.2 → 4.17 | - | 6.21 → 4.17 | 2.85 | 0.81 | tail after N02-017; the smile through tears comes at 2.5-3.0 s. |
| S02-200 | N02-020 | 6.3 → 4.6 | - | 6.29 → 4.58 | 3.45 | 1.74 | tail after N02-020, kept to 4.6 s so the pat on the plait (3.5-4.5 s) completes. (see notes) |
| S02-210 | N02-021 | 4.1 → 3.5 | - | 4.08 → 3.50 | 2.47 | 1.89 | tail after N02-021, kept to 3.5 s so the plait is laid down her back (3.0-3.5 s). (see notes) |
| S02-230 | N02-023 | 4.2 → 3.58 | - | 4.21 → 3.58 | 1.64 | 1.01 | tail after N02-023; the slow smile is there by 2.0 s. |
| S02-260 | N02-026 | 7.0 → 3.0 | - | 7.00 → 3.00 | 5.28 | 1.28 | tail after N02-026; 3.0 s for the new interior master shot (talking only). |
| S02-270 | N02-027 | 7.2 → 5.5 | - | 7.21 → 5.50 | 3.49 | 1.78 | tail after N02-027, kept to 5.5 s: his eyes reach the doorway at 3.0-5.0 s. (see notes) |
| S02-290 (silent) | N02-028 | 3.0 → 3.0 | 3.0 → 1.0 | 6.00 → 4.00 | 6.70 | 4.70 | planned silent CU (no narration): the full 4.0 s take at natural speed (eyes lift and lower by 3.0 s); was retimed x1.25 + 1 s hold. (see notes) |
| S02-300 | N02-029 | 3.0 → 2.62 | - | 3.00 → 2.62 | 1.40 | 1.02 | tail after N02-029. |
| S02-330 | N02-033, N02-034 | 4.5 → 4.25 | - | 4.50 → 4.25 | 1.29 | 1.04 | tail after N02-033..034. |
| S02-340 | N02-035, N02-036, N02-037 | 7.3 → 6.92 | - | 7.29 → 6.92 | 1.40 | 1.03 | tail after N02-035..037. |
| S02-350 | N02-038, N02-039, N02-040 | 8.0 → 6.88 | - | 8.00 → 6.88 | 2.14 | 1.02 | section end. |

Still over 1.1 s after the proposal: S02-060 2.47 s (tear and ripple, kept); S02-110 1.21 s (reaction shot floor); S02-200 1.74 s (kept for the pat); S02-210 1.89 s (kept for the plait); S02-260 1.28 s (interior master 3.0 s); S02-270 1.78 s (kept for the look to the doorway); S02-280 4.70 s (S02-290 silent CU, 4.0 s); S02-320 1.11 s.

## §3 (S03-v003): 9 shots, saves 5.79 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S03-020 | N03-003, N03-004 | 8.7 → 8.5 | - | 8.71 → 8.50 | 1.22 | 1.01 | tail after N03-003..004. |
| S03-030 | N03-005, N03-006 | 5.6 → 5.46 | - | 5.58 → 5.46 | 1.15 | 1.03 | tail after N03-005..006. |
| S03-040 | N03-007 | 6.1 → 5.92 | - | 6.08 → 5.92 | 1.17 | 1.01 | tail after N03-007. |
| S03-050 | N03-008, N03-009 | 6.1 → 5.75 | - | 6.08 → 5.75 | 1.33 | 1.00 | tail after N03-008..009; he is standing by 5.2 s. |
| S03-080 | N03-012 | 3.2 → 2.96 | - | 3.21 → 2.96 | 1.28 | 1.03 | tail after N03-012 (still move). |
| S03-110 | N03-015 | 5.7 → 5.46 | - | 5.71 → 5.46 | 1.27 | 1.02 | tail after N03-015. |
| S03-130 | N03-017 | 5.1 → 4.58 | - | 5.08 → 4.58 | 8.50 | 5.00 | tail after N03-017 before the silent kanyadanam insert. |
| S03-140 (silent) | N03-017 | 3.5 → 3.5 | 3.5 → 0.5 | 7.00 → 4.00 | 8.50 | 5.00 | planned silent ECU (kanyadanam): the full 4.0 s pour at natural speed; was retimed x1.25 + 2 s hold. (see notes) |
| S03-160 | N03-018 | 5.6 → 4.62 | - | 5.58 → 4.62 | 1.99 | 1.03 | section end (N03-018). |

Still over 1.1 s after the proposal: S03-130 5.00 s (S03-140 silent kanyadanam, 4.0 s).

## §4 (S04-v003): 28 shots, saves 9.67 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S04-030 | N04-004 | 5.93 → 5.21 | - | 5.92 → 5.21 | 1.74 | 1.03 | tail after N04-004; seal cracked and gold glinting by 4.3 s. |
| S04-040 | N04-005 | 5.13 → 4.67 | - | 5.12 → 4.67 | 1.46 | 1.01 | tail after N04-005 (still move). |
| S04-050 | N04-006 | 4.31 → 4.12 | - | 4.29 → 4.12 | 1.17 | 1.00 | tail after N04-006. |
| S04-070 | N04-008 | 2.6 → 2.33 | - | 2.58 → 2.33 | 1.25 | 1.00 | tail after N04-008. |
| S04-080 | N04-009 | 4.35 → 4.04 | - | 4.33 → 4.04 | 1.30 | 1.01 | tail after N04-009. |
| S04-090 | N04-010 | 5.83 → 5.5 | - | 5.83 → 5.50 | 1.35 | 1.02 | tail after N04-010. |
| S04-100 | N04-011 | 4.82 → 4.71 | - | 4.83 → 4.71 | 1.16 | 1.04 | tail after N04-011 (still move). |
| S04-120 | N04-013 | 4.52 → 4.25 | - | 4.50 → 4.25 | 1.29 | 1.04 | tail after N04-013. |
| S04-140 | N04-015, N04-016 | 5.86 → 5.62 | - | 5.88 → 5.62 | 1.28 | 1.03 | tail after N04-015..016. |
| S04-170 | N04-018 | 4.26 → 3.88 | - | 4.25 → 3.88 | 1.41 | 1.03 | tail after N04-018; the figures are at the doorway from 2.5 s. |
| S04-200 | N04-022 | 6.76 → 6.5 | - | 6.75 → 6.50 | 1.25 | 1.00 | tail after N04-022. |
| S04-210 | N04-023 | 5.83 → 5.46 | - | 5.83 → 5.46 | 1.40 | 1.03 | tail after N04-023. |
| S04-220 | N04-024, N04-025 | 5.38 → 5.12 | - | 5.38 → 5.12 | 1.25 | 1.01 | tail after N04-024..025 (still move). |
| S04-230 | N04-026 | 4.52 → 4.38 | - | 4.50 → 4.38 | 1.16 | 1.04 | tail after N04-026. |
| S04-260 | N04-029 | 2.93 → 2.75 | - | 2.92 → 2.75 | 1.19 | 1.02 | tail after N04-029; pot empty by 2.3 s. |
| S04-280 | N04-031 | 4.46 → 4.08 | - | 4.46 → 4.08 | 1.38 | 1.00 | tail after N04-031; measure heaped by 3.8 s. |
| S04-300 | N04-033 | 5.49 → 5.08 | - | 5.50 → 5.08 | 1.45 | 1.03 | tail after N04-033. |
| S04-320 | N04-035 | 2.85 → 2.71 | - | 2.83 → 2.71 | 1.16 | 1.04 | tail after N04-035. |
| S04-330 | N04-036, N04-037 | 5.33 → 5.12 | - | 5.33 → 5.12 | 5.22 | 4.02 | tail after N04-036..037; eyes fixed off right by 4.8 s. |
| S04-340 (silent) | N04-036, N04-037 | 2.0 → 2.0 | 2.0 → 1.0 | 4.00 → 3.00 | 5.22 | 4.02 | planned silent insert (sword taken down): the 2.0 s take retimed x1.25 (2.5 s) + 0.5 s on the empty pegs; was 1.5 s of hold. |
| S04-370 | N04-039 | 3.22 → 3.0 | - | 3.21 → 3.00 | 1.23 | 1.02 | tail after N04-039. |
| S04-380 | N04-040 | 4.5 → 4.33 | - | 4.50 → 4.33 | 1.20 | 1.03 | tail after N04-040. |
| S04-410 | N04-044, N04-045 | 6.0 → 5.79 | - | 6.00 → 5.79 | 1.23 | 1.02 | tail after N04-044..045. |
| S04-420 | N04-046, N04-047 | 5.77 → 5.58 | - | 5.75 → 5.58 | 1.17 | 1.00 | tail after N04-046..047; the grin starts at 5.0 s and is kept. |
| S04-430 | N04-048, N04-049 | 5.11 → 4.79 | - | 5.12 → 4.79 | 1.36 | 1.02 | tail after N04-048..049. |
| S04-440 | N04-050 | 4.09 → 3.92 | - | 4.08 → 3.92 | 1.19 | 1.03 | tail after N04-050. |
| S04-460 | N04-052 | 2.6 → 2.5 | - | 2.58 → 2.50 | 1.22 | 1.14 | tail after N04-052 (2.5 s floor for the MWS truck). |
| S04-480 | N04-055 | 6.23 → 4.42 | - | 6.25 → 4.42 | 2.84 | 1.01 | section end / half-act pause shot (see notes). (see notes) |

Still over 1.1 s after the proposal: S04-330 4.02 s (S04-340 silent sword insert, 3.0 s); S04-460 1.14 s (wide floor 2.5 s).

## §5 (S05-v002): 15 shots, saves 10.13 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S05-010 | N05-001 | 5.61 → 4.12 | 1.5 → 0.0 | 7.12 → 4.12 | 3.82 | 0.82 | section opener tail after N05-001 (still move: re-render the tilt at the new length). Re-render the still move at 4.12 s so the tilt down from the moon reaches the track and the far torches. |
| S05-020 | N05-002 | 7.22 → 7.04 | - | 7.21 → 7.04 | 1.19 | 1.02 | tail after N05-002. |
| S05-030 | N05-003 | 3.97 → 3.71 | - | 3.96 → 3.71 | 1.27 | 1.02 | tail after N05-003. |
| S05-040 | N05-004 | 7.11 → 6.96 | - | 7.12 → 6.96 | 1.20 | 1.03 | tail after N05-004. |
| S05-050 | N05-005 | 5.46 → 5.25 | - | 5.46 → 5.25 | 1.22 | 1.01 | tail after N05-005. |
| S05-070 | N05-006 | 3.42 → 3.21 | - | 3.42 → 3.21 | 1.22 | 1.01 | tail after N05-006. |
| S05-080 | N05-007 | 4.79 → 4.62 | - | 4.79 → 4.62 | 1.20 | 1.04 | tail after N05-007. |
| S05-100 | N05-009 | 3.12 → 2.83 | - | 3.12 → 2.83 | 1.29 | 1.00 | tail after N05-009. |
| S05-110 | N05-010 | 5.61 → 4.33 | 1.0 → 0.0 | 6.62 → 4.33 | 3.30 | 1.01 | tail after N05-010; the ring is in his fingers by 4.3 s (take now at natural speed, was retimed + held). |
| S05-130 | N05-013 | 3.12 → 2.96 | - | 3.12 → 2.96 | 1.19 | 1.02 | tail after N05-013. |
| S05-150 | N05-015 | 3.79 → 3.54 | - | 3.79 → 3.54 | 1.27 | 1.02 | tail after N05-015. |
| S05-170 | N05-017 | 5.04 → 3.92 | 1.0 → 0.0 | 6.04 → 3.92 | 3.16 | 1.04 | tail after N05-017 (continuous straining, no end beat). |
| S05-180 | N05-018 | 4.2 → 3.92 | - | 4.21 → 3.92 | 1.31 | 1.02 | tail after N05-018. |
| S05-200 | N05-021, N05-022 | 5.77 → 5.5 | - | 5.75 → 5.50 | 1.25 | 1.00 | tail after N05-021..022. |
| S05-210 | N05-023 | 3.17 → 2.88 | - | 3.17 → 2.88 | 1.32 | 1.02 | tail after N05-023. |

Still over 1.1 s after the proposal: S05-190 1.11 s; S05-220 7.22 s (Garuda block); S05-240 1.34 s (Garuda block); S05-250 33.74 s (Garuda block); S05-300 8.35 s (Garuda block, section end).

## §6 (S06-v003): 16 shots, saves 10.67 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S06-010 (silent) | (opening silence) | 5 → 3.0 | - | 5.00 → 3.00 | 5.00 | 3.00 | planned silent opener (dawn, breathing beat) right after S05's 8.4 s Garuda ending: a 3 s visual beat. (see notes) |
| S06-090 | N06-003, N06-004 | 5.5 → 5.29 | - | 5.50 → 5.29 | 1.21 | 1.00 | tail after N06-003..004 (still move). |
| S06-120 | N06-008 | 7.9 → 7.67 | - | 7.92 → 7.67 | 1.27 | 1.02 | tail after N06-008. |
| S06-130 | N06-009 | 4.8 → 4.54 | - | 4.79 → 4.54 | 1.26 | 1.01 | tail after N06-009. |
| S06-140 | N06-010 | 3 → 2.5 | - | 3.00 → 2.50 | 4.12 | 1.04 | montage plate cut in the pause after "...modalupetti," (2.56-3.04 s into N06-010). |
| S06-150 | N06-010 | 2.5 → 1.5 | - | 2.50 → 1.50 | 4.12 | 1.04 | montage plate: "Badarikashramam" (3.04-4.01 s) on its own plate. |
| S06-160 | N06-010 | 2.5 → 1.5 | - | 2.50 → 1.50 | 4.12 | 1.04 | montage plate: "Salagramam" (4.22-5.12 s) on its own plate. |
| S06-170 | N06-010 | 3 → 2.42 | - | 3.00 → 2.42 | 4.12 | 1.04 | last plate of N06-010: "Naimisaranyam darsincharu" + the 1.0 s pause. Re-render the still move at 2.42 s so the tilt reaches the pool. |
| S06-180 | N06-011 | 2.0 → 1.75 | - | 2.00 → 1.75 | 1.68 | 1.18 | montage plate: cut at the end of "Ahobilam" (1.80 s into N06-011). |
| S06-240 | N06-011 | 1.75 → 1.5 | - | 1.75 → 1.50 | 1.68 | 1.18 | last montage plate at the 1.5 s floor. |
| S06-250 | N06-012 | 5.6 → 5.42 | - | 5.58 → 5.42 | 1.19 | 1.03 | tail after N06-012. |
| S06-280 | N06-015 | 10.4 → 9.92 | - | 10.42 → 9.92 | 1.51 | 1.01 | tail after N06-015 (still move). |
| S06-300 | N06-018 | 7.7 → 7.5 | - | 7.71 → 7.50 | 1.22 | 1.01 | tail after N06-018 (still move). |
| S06-310 | N06-019 | 4.3 → 3.6 | 1.0 → 0.0 | 5.29 → 3.58 | 3.24 | 1.04 | phrase 1 of N06-019 ends 2.9 s in; phrase 2 starts 3.53 s in: cut there (only the lamps move). |
| S06-320 | N06-019 | 9.3 → 8.79 | - | 9.29 → 8.79 | 3.24 | 1.04 | carries phrase 2 of N06-019 + its pause. |
| S06-330 | N06-020 | 7.9 → 6.62 | - | 7.92 → 6.62 | 2.30 | 1.00 | section end (still move). |

Still over 1.1 s after the proposal: (open) 3.00 s (S06-010, planned 3 s opener); S06-020 30.33 s (Vaadinen vaadi sung verse); S06-180 1.18 s (montage 1.5 s floor); S06-260 1.14 s.

## §7 (S07-v003): 16 shots, saves 20.34 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S07-050 | N07-004 | 6.3 → 5.71 | - | 6.29 → 5.71 | 1.60 | 1.02 | tail after N07-004. |
| S07-070 | N07-006 | 4.1 → 2.88 | 1.5 → 0.0 | 5.58 → 2.88 | 3.74 | 1.03 | tail after N07-006 (still move). |
| S07-080 | N07-007 | 4.5 → 3.92 | - | 4.50 → 3.92 | 1.47 | 0.89 | tail after N07-007. |
| S07-090 | N07-008 | 5.5 → 5.0 | - | 5.50 → 5.00 | 1.52 | 1.02 | tail after N07-008. |
| S07-170 | N07-011 | 5.5 → 5.25 | - | 5.50 → 5.25 | 1.29 | 1.04 | tail after N07-011; he bows over the vel by 4.5 s. |
| S07-210 | N07-015 | 3.9 → 2.5 | 1.5 → 0.0 | 5.42 → 2.50 | 4.34 | 1.42 | tail after the 1.1 s N07-015 (WS floor 2.5 s; still move). (see notes) |
| S07-220 | N07-016 | 3.8 → 3.33 | - | 3.79 → 3.33 | 1.46 | 1.00 | tail after N07-016. |
| S07-240 | N07-018 | 4.1 → 3.0 | 1.5 → 0.0 | 5.58 → 3.00 | 3.74 | 1.16 | tail after N07-018; 3.0 s for the darshan of Thayar (frontal, still). (see notes) |
| S07-260 | N07-021 | 4.1 → 3.0 | 1.5 → 0.0 | 5.58 → 3.00 | 3.78 | 1.20 | tail after N07-021; 3.0 s for the Lord's darshan (the head inclination is slight and early). (see notes) |
| S07-280 | N07-022 | 4.9 → 3.0 | 2.5 → 0.0 | 7.42 → 3.00 | 23.57 | 19.16 | N07-022 ends 1.0 s into it; he has stopped and turned back by 2.5 s of the take (was retimed + 1.1 s hold before the verse slot). (see notes) |
| S07-360 | N07-025 | 4.2 → 3.79 | - | 4.21 → 3.79 | 1.45 | 1.03 | tail after N07-025. |
| S07-370 | N07-026 | 5.1 → 4.83 | - | 5.08 → 4.83 | 1.28 | 1.03 | tail after N07-026. |
| S07-390 | N07-028 | 3.2 → 3.04 | - | 3.21 → 3.04 | 1.20 | 1.03 | tail after N07-028. |
| S07-450 | N07-030 | 5.9 → 5.62 | - | 5.92 → 5.62 | 1.30 | 1.00 | tail after N07-030. |
| S07-510 | N07-033 | 5.0 → 4.62 | - | 5.00 → 4.62 | 1.40 | 1.02 | tail after N07-033 (still move). |
| S07-540 | N07-036 | 8.0 → 6.75 | - | 8.00 → 6.75 | 2.29 | 1.04 | section end (still move). Re-render the still move at 6.75 s so the truck ends on the open leaf. |

Still over 1.1 s after the proposal: S07-020 1.11 s; S07-100 29.91 s (Oru kuralai sung verse); S07-190 1.11 s; S07-210 1.42 s (wide floor 2.5 s); S07-240 1.16 s (darshan 3.0 s); S07-260 1.20 s (darshan 3.0 s); S07-270 19.16 s (Kadalmallai sung verse; lead-in 6.53 -> 2.11 s); S07-400 24.13 s (Thiruvindalur sung verse); S07-460 27.10 s (Kannamangai sung verse).

## §8 (S08-v001): 24 shots, saves 24.04 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S08-030 | N08-002 | 6.5 → 6.29 | - | 6.50 → 6.29 | 1.21 | 1.01 | tail after N08-002. |
| S08-040 | N08-003 | 3.5 → 3.25 | - | 3.50 → 3.25 | 1.25 | 1.00 | tail after N08-003 (still move). |
| S08-050 | N08-004 | 7.7 → 7.12 | - | 7.71 → 7.12 | 1.61 | 1.03 | tail after N08-004. |
| S08-070 | N08-006 | 4.7 → 4.42 | - | 4.71 → 4.42 | 1.32 | 1.03 | tail after N08-006. |
| S08-080 | N08-007 | 6.6 → 6.33 | - | 6.58 → 6.33 | 1.27 | 1.02 | tail after N08-007. |
| S08-110 | N08-009 | 4.1 → 3.79 | - | 4.08 → 3.79 | 1.29 | 1.00 | tail after N08-009 (still move). |
| S08-120 | N08-010 | 3.5 → 3.5 | 2.0 → 0.0 | 5.50 → 3.50 | 4.66 | 1.87 | N08-010 ended inside it with 1.4 s to spare plus a 2.0 s breath: breath dropped; the gold glow spills from 2.75 s. (see notes) |
| S08-130 | N08-010 | 3.3 → 2.5 | - | 3.29 → 2.50 | 4.66 | 1.87 | overhead carry-away, WS floor 2.5 s (figures cross the courtyard throughout). |
| S08-150 | N08-012 | 3.2 → 2.4 | 1.0 → 0.0 | 4.21 → 2.42 | 3.57 | 1.03 | cut at phrase 2 of N08-012 ("aa ratre...", 2.42 s in); palms already raised from the first frame. |
| S08-160 | N08-012 | 3.3 → 2.54 | - | 3.29 → 2.54 | 3.57 | 1.03 | carries "aa ratre munduku saagipoyaru" + pause; the silhouettes are on the bund from 0.5 s. |
| S08-170 | N08-013 | 6.0 → 5.79 | - | 6.00 → 5.79 | 1.24 | 1.03 | tail after N08-013. |
| S08-190 | N08-014 | 3.2 → 2.92 | - | 3.21 → 2.92 | 1.32 | 1.03 | tail after N08-014; he takes the leaf by 2.5 s. |
| S08-200 | N08-015 | 3 → 1.5 | - | 3.00 → 1.50 | 13.52 | 4.60 | montage plate (gold): "aa bangaramtho," 0-1.10 s. |
| S08-210 | N08-015 | 3 → 1.6 | - | 3.00 → 1.58 | 13.52 | 4.60 | montage plate (vimana): "srirangamlo gopuralu," to the pause at 2.95-3.16 s. |
| S08-220 | N08-015 | 4 → 1.5 | - | 4.00 → 1.50 | 13.52 | 4.60 | montage plate (walls): "prakaralu," 3.16-4.01 s. |
| S08-230 (silent) | N08-015 | 5 → 3.0 | - | 5.00 → 3.00 | 13.52 | 4.60 | planned silent music beat inside the montage (elephant hauls granite): a 3 s visual beat. (see notes) |
| S08-240 | N08-015 | 4 → 2.5 | - | 4.00 → 2.50 | 13.52 | 4.60 | last montage plate (pointing visible from the first frame). |
| S08-250 | N08-016 | 3.4 → 2.5 | 1.5 → 0.0 | 4.92 → 2.50 | 3.72 | 0.76 | phrase 2 of N08-016 starts 2.54 s in; the monks stand before the gateway from the first frame. |
| S08-260 | N08-016 | 4.6 → 4.04 | - | 4.58 → 4.04 | 3.72 | 0.76 | carries "Alvar...icchaaru" + pause; the gold finger is in the monk's palms by 1.5-3.0 s. |
| S08-270 | N08-017 | 3.7 → 3.46 | - | 3.71 → 3.46 | 1.26 | 1.01 | tail after N08-017. |
| S08-280 | N08-018 | 3.7 → 2.67 | 1.0 → 0.0 | 4.71 → 2.67 | 2.74 | 0.70 | tail after N08-018 (still move). |
| S08-310 | N08-021 | 7.4 → 6.92 | - | 7.42 → 6.92 | 1.52 | 1.02 | tail after N08-021. |
| S08-320 | N08-022, N08-023 | 8.0 → 7.5 | - | 8.00 → 7.50 | 1.51 | 1.01 | tail after N08-022..023 (still move). |
| S08-340 | N08-026, N08-027 | 10.2 → 9.04 | - | 10.21 → 9.04 | 2.17 | 1.00 | section end. |

Still over 1.1 s after the proposal: S08-090 1.12 s; S08-120 1.87 s (door action 3.5 s + carry-away floor); S08-200 4.60 s (S08-230 music beat 3.0 s + last plate); S08-290 1.11 s.

## §9 (S09-v002): 7 shots, saves 8.04 s

| shot | line (ids) | duration_s | breath_s | slot in the cut (s) | gap now (s) | gap after (s) | why |
|---|---|---|---|---|---|---|---|
| S09-020 | N09-002 | 6.4 → 6.21 | - | 6.42 → 6.21 | 7.24 | 7.03 | tail after N09-002 before the silent paramapadam shot. |
| S09-040 | N09-003 | 6.8 → 6.5 | - | 6.79 → 6.50 | 1.30 | 1.01 | tail after N09-003 (still move). |
| S09-050 | N09-004 | 6.4 → 5.96 | - | 6.42 → 5.96 | 1.47 | 1.01 | tail after N09-004 (still move). |
| S09-060 | N09-005 | 4.7 → 4.7 | 1.5 → 0.0 | 6.21 → 4.71 | 1.38 | 1.00 | breath dropped: phrase 2 of N09-005 ("okasari choosinavari...") starts 3.62 s in, so S09-070 now starts 1.1 s after it instead of 2.6 s; section_cut lengthens S09-070 to fit the rest of the line. (see notes) |
| S09-080 | N09-006 | 3.9 → 2.5 | 1.0 → 0.0 | 4.92 → 2.50 | 3.61 | 1.19 | N09-006 is a 1.3 s line; the cloth flutters throughout. |
| S09-090 | N09-007 | 3.8 → 3.8 | 2.0 → 0.49 | 5.79 → 4.29 | 2.53 | 1.03 | tail after N09-007 (the 4.0 s take now runs x1.07 instead of x1.25 + 0.8 s hold). |
| S09-110 | N09-009 | 3.8 → 3.0 | 2.0 → 0.0 | 5.79 → 3.00 | 4.09 | 1.30 | N09-009 is a 1.7 s line; 3.0 s (not the 2.3 s minimum) so the tilt to the moon reads before the mangalam slot. Re-render the still move at 3.00 s so the tilt reaches the moon. (see notes) |

Still over 1.1 s after the proposal: S09-020 7.03 s (S09-030 paramapadam, kept); S09-080 1.19 s (2.5 s); S09-110 1.30 s (3.0 s for the tilt); S09-120 6.79 s (mangalam slokam, sung verse); S09-130 5.98 s (film end, hold and fade).

## Left as they are

- **S02-060**: N02-007 ends 2.7 s in, but the tear falls at 4.0 s and its ripple runs to the end of the take: no trim (gap stays 2.47 s).
- **S09-030**: Paramapadam (planned silent): the doorway light swells and takes him from 3.75 s to the end of the 6.0 s take: kept at 6.0 s.
- **S09-130**: Last shot of the film: hold and fade after the last word (planned "ends 6 s after the last word"); not a narrative gap. Kept.
- **S05-220..S05-300**: Garuda vision with music: excluded (S05-220, S05-230 gap 7.2 s; S05-250..S05-280 gap 33.7 s; S05-300 section end 8.4 s).
- **verse slots**: Shots with `pasuram:` and S09-120: excluded (another agent is fitting them to the sung recordings; their durations changed in shots.yaml at 23:32 and are included in the baseline).
- **small gaps**: Lines that run on 1.11-1.14 s, less than 0.15 s past the narrator's 1.0 s pause, are left (it would be a trim of 2-3 frames): S01-080 (1.13), S02-320 (1.11), S05-190 (1.11), S06-260 (1.14), S07-020 (1.11), S07-190 (1.11), S08-090 (1.12), S08-290 (1.11).

## Unsure, or the director's call

- **S01-010**: Opening title shot: 3.5 s gives a 1.0 s pause after the title line. The push from the pair to the Alvar's face (8.2 s move) would stop at 43 %: re-render the still move at 3.5 s, or keep about 4.5 s if the director wants a longer first breath.
- **S01-220**: Section end; its action says "holds through the section pause". With 1.0 s the next section follows quickly; 1.5-2.0 s is the alternative.
- **S02-200**: Kept at 4.6 s (not 3.84) so the pat on the plait completes; gap stays 1.76 s.
- **S02-210**: Kept at 3.5 s (not 2.28) so the plait is laid down her back; gap stays 1.89 s.
- **S02-270**: Kept at 5.5 s (not 4.72): his eyes slide to the doorway between 3.0 and 5.0 s; gap stays 1.78 s.
- **S02-290**: Planned silent CU: 4.0 s (full take at natural speed) rather than a 2.5-3.5 s beat; the look is the moment he loses his heart. 3.5 s also works (the eyes are lowered by 3.0 s).
- **S03-140**: Planned silent kanyadanam ECU: 4.0 s (the full pour at natural speed); a sacred moment, so not cut to 3 s.
- **S04-480**: Planned "pause shot" that ends the first half of the act in stillness. 1.0 s after the line follows the rule; the director may prefer about 2 s here.
- **S06-010**: Follows the 8.4 s silent ending of §5 (S05-300, excluded); 3.0 s keeps a short breath into §6.
- **S07-210**: 2.5 s (the wide-shot floor) for the shut-door image after a 1.1 s line; 3.0 s if it needs more weight.
- **S07-240**: Darshan of Thayar: 3.0 s rather than the 2.6 s minimum, out of respect for the deity shot.
- **S07-260**: The Lord's assent: 3.0 s; His head inclination is slight and comes early in the take.
- **S07-280**: Lead-in to the Kadalmallai verse (S07-290..320): the Alvar stops and turns by 2.5 s. With the sung verse now on S07-290 (verse_audio), the silence between N07-022 and the singing drops from 6.53 s to 2.11 s (the other verses have 1.12-1.15 s).
- **S08-120**: The door opens and the gold glow spills from 2.75 s, so 3.5 s is kept; N08-010's second phrase ("Alvar aa vigrahanni...") still falls mostly on this shot (see suggestions).
- **S08-230**: Planned silent music beat inside the N08-015 montage (elephant); kept as a 3.0 s beat, so the montage still ends with about 4 s without narration (see suggestions).
- **S09-060**: Breath removed; section_cut then lengthens S09-070 (retime from its raw, about x1.2, no hold) so N09-005 fits. Net saving 0.4 s, and the second phrase now lands nearer its picture.
- **S09-110**: 3.0 s (not the 2.5 s floor) so the tilt to the moon reads before the mangalam (S09-120). With the sung slokam now on S09-120 (verse_audio), the silence between N09-009 and the singing drops from 4.21 s to 1.42 s. Re-render the still move at 3.0 s so the tilt completes.

## Still moves to re-render at the new length (free, no generation)

A still move that is cut short stops its camera move early (section_cut plays sources from their start). Re-rendering it with tools/still_move.py at the new length (same move) lets the move finish:

- **S01-010**: S01-010-still-move-v1.mp4 (8.17 s) is cut at 3.50 s (43 % of the move); re-render at 3.50 s so the push from the pair ends on the Alvar's face.
- **S01-037**: S01-037-still-move-v1.mp4 (3.17 s) is cut at 2.17 s (68 % of the move); re-render at 2.17 s so the tilt up the vel's shaft completes.
- **S05-010**: S05-010-still-move-v1.mp4 (7.17 s) is cut at 4.12 s (58 % of the move); re-render at 4.12 s so the tilt down from the moon reaches the track and the far torches.
- **S06-170**: S06-170-still-move-v1.mp4 (3.29 s) is cut at 2.42 s (73 % of the move); re-render at 2.42 s so the tilt reaches the pool.
- **S07-540**: S07-540-still-move-v1.mp4 (8.29 s) is cut at 6.75 s (81 % of the move); re-render at 6.75 s so the truck ends on the open leaf.
- **S09-110**: S09-110-still-move-v1.mp4 (6.08 s) is cut at 3.00 s (49 % of the move); re-render at 3.00 s so the tilt reaches the moon.

The other shortened still moves are slow pushes, drifts or locked frames (S01-030, S01-034, S01-210, S03-080, S03-160, S04-480, S06-010, S06-140, S06-150, S06-160, S06-180, S06-240, S06-310, S06-330, S07-070, S07-210, S08-210, S08-220, S08-280, S09-060); stopping them earlier changes nothing that reads.

## Suggestions that need narration placement, not trims (ids unchanged here)

- **S08-200..S08-240 (N08-015 montage)**: With the plates tightened, the line ("aa bangaramtho, srirangamlo gopuralu, prakaralu, mandapalu nirmincharu", 5.5 s) runs over S08-200..S08-220 and ends 0.9 s into the silent elephant plate S08-230, so "mandapalu nirmincharu" falls on the walls and the elephant (it already did not reach S08-240 before). Moving S08-230 after S08-240 (order only, ids unchanged) puts "mandapalu" on the Alvar-and-builder plate and keeps the elephant as a 3 s music beat before S08-250. Alternatively give S08-210/220/240 `audio_in` at the phrase pauses (1.10-1.34, 2.95-3.16, 4.01-4.15 s into N08-015) so section_cut splits the line at its commas.
- **S06-180..S06-240 (N06-011 montage)**: With the 1.5 s floor the plates cannot follow the place names: from "Tondai nadu" on, each name lands about one plate early (Nadunadu on the Tondai plate, Chola desam on the Nadunadu plate ...). Splitting the line at its commas (shot `audio_in` at the pauses 1.80, 3.17, 5.13, 6.26, 7.18 s into N06-011) would put each name on its plate; that adds short pauses between names. Proposed trims alone take the gap after the line from 1.68 to about 1.2 s.
- **S08-120 / S08-130 (N08-010)**: The second phrase ("Alvar aa vigrahanni Srirangaaniki techcharu") starts 1.55 s into the line, but the carry-away shot starts at 3.5 s (the door action needs 3.5 s). If the director wants the phrase on the carry-away, the line would need splitting at 1.25-1.55 s (an `audio_in` on S08-130), which brings back a short silence on the door shot.
- **S02-060 (N02-007)**: The 2.5 s after the line carry the tear and the ripple. If the director wants no silence there, the next line (N02-008, S02-070) could start over the ripple, i.e. S02-070's narration placed earlier: a narration move, not a trim.
- **S09-030 (paramapadam)**: The 7.2 s without narration around the walk into the light (S09-020 tail + S09-030) is planned. If it should not feel like a gap, the next line (N09-003) could start over the light swell (narration moved onto S09-030); not done here.

## Applying it

Set the listed `duration_s`/`breath_s` in shots.yaml (no other field changes), then rebuild each section as a new version with tools/section_cut.py (the plain cut; --sfx for the natural-sound version). section_cut will still lengthen any last shot whose line needs more (e.g. S09-070). No paid generation is involved.
