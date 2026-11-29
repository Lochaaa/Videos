# S04-030 take-01-markfix (no generation)
Paint-fix of take-01 (tools/mark_fix_video.py bands, then the film look): the wrong tiruman stripes the video model
painted on Neelan's wrists are painted out frame by frame. Director note 20261123-151920-2855 ("remove marks on hands").
Source: renders/S04-030/S04-030-take-01.mp4 (raw, 30 fps, 180 frames). Everything outside the mark area is untouched;
no Higgsfield/MCP generation, no credits spent.

## What was wrong
- Approved keyframe key-v1b.png (and its prompt: "NO tiruman marks on his hands, wrists or forearms") has bare hands
  and forearms; frames 1-17 of the raw take are clean.
- From raw frame 18 of 180 (frames counted from 1; t = 0.57 s) the model "paints on" THREE broad pale pink-white stripes across EACH wrist / lower forearm
  (left arm first, right arm from frame 20), complete by frame ~28, and they stay to the last frame (180), sliding with
  the arms as the hands move down the chest lid. A semi-transparent ghost of the right arm's third stripe
  shows in frames 26-27. Nothing on the fingers, knuckles or backs of the hands; the fingernails stay as painted.

## Commands (run from renders/S04-030/)
    python3 ../../../../tools/mark_fix_video.py S04-030-take-01.mp4 S04-030-take-01-markfix.mp4 bands \
        --box 640,700,1010,1065 --box 1610,700,1918,1080 --t0 0.5
    python3 ../../../../tools/post_look.py S04-030-take-01-markfix.mp4 S04-030-take-01-markfix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1
(preview used while tuning: same first command with `--preview <png>`; `--maskdump <mp4>` writes the per-frame mask.)

- `bands` is a new mode added to mark_fix_video.py for this shot (remove/women unchanged): no tracking; in each box
  (left wrist, right wrist) the strokes are found by their blue channel on the very dark skin, the static deckled paper
  border and pale paint already present in frames before --t0 are excluded, and the stripes are filled by
  interpolating along the forearm from the skin beyond both edges (bent toward the outline / lit rim / shadow edges),
  with the neighbouring skin's watercolour texture copied back in. Ink outlines are kept.
- Worked on the RAW take, then the film look re-applied with the same post_look args as the original -post
  (pre-mark frames of the old and new -post match at 42-43 dB PSNR): fixing the raw means the twos, line boil,
  paper texture and 1 px colour offset all fall on the repaired skin exactly as on the rest of the frame.
- Frames edited: raw 18-180 (163 frames; nothing to do in 1-17).

## Files
- S04-030-take-01-markfix.mp4       raw-rate fix (30 fps)
- S04-030-take-01-markfix-post.mp4  FINAL, with the film look (24 fps on twos)
- dailies/sheets/2026-11-23/S04-030-markfix.png  8 frames before/after with both wrists enlarged

## QA notes
- No stripe or ghost remains in any frame; outlines, fingers, nails, the seal, coins and paper edge are untouched.
- Where a stripe crossed the bright lit-rim wedge along the forearm outline (left wrist low edge; right wrist outer
  edge, 3 spots), the rim is rebuilt as a soft orange blend rather than a crisp hard-edged shape (about 20-30 px each).
- Right forearm, frames ~100-180: where the third stripe ran into the deckled paper edge, the refilled patch is a
  little smoother and lighter than the mottled skin around it.
