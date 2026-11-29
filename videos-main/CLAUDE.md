# Video AI Studio

Turn the director's ideas into AI-generated animated films. Highest quality, tight character control, heavy feedback.
Claude is the **showrunner**: it plans, delegates to department sub-agents, and keeps the director in the loop.
The user is the **director**: they approve every lock and own every creative call.

## Setup (new machine or collaborator)

Git holds the **text** of the project: gitas, scripts, prompts (`*.prompt.md`), `shots.yaml`, EDLs, subtitles, timing
JSON, the review inbox, `tools/`, and the Claude agents and skills in `.claude/`, plus the **character images every
prompt attaches**: the approved model sheets (`library/characters/<id>/sheet/`) and each film's cast line-ups
(`films/<slug>/characters/_lineups/`), about 560 MB. **All other media is ignored** (video, images, audio, models; see
`.gitignore`), about 31 GB. It is shared separately and copied into the clone at the same paths.

1. **Clone** the repository. The character folders in each film are relative symlinks into `library/characters/`;
   on Windows clone with `git clone -c core.symlinks=true` (needs Developer Mode), otherwise use macOS or Linux.
   The tested platform is macOS on Apple Silicon with Homebrew.
2. **System tools** (Homebrew):
   `brew install python@3.11 ffmpeg-full whisper-cpp`. The tools call `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` when it
   exists, else `ffmpeg` on PATH; it needs the `rubberband`, `subtitles`/`ass` and `loudnorm` filters
   (check: `ffmpeg -hide_banner -filters | grep -E "rubberband|subtitles|loudnorm"`). `whisper-cli` is optional (voice-track
   alignment); put a model such as `ggml-large-v3-turbo.bin` in `tools/models/` or `~/.cache/whisper-cpp/`, or set
   `WHISPER_MODEL`. Telugu subtitles use the macOS font "Kohinoor Telugu".
3. **Python packages**: `python3 -m pip install -r requirements.txt` (numpy, opencv-python, Pillow, scipy, PyYAML).
4. **Media**: get the shared copy of the project (ask the director) and copy only the media into your clone, keeping
   paths, for example:
   ```
   rsync -av --prune-empty-dirs --include='*/' \
     --include='*.mp4' --include='*.mov' --include='*.png' --include='*.jpg' --include='*.jpeg' --include='*.webp' \
     --include='*.gif' --include='*.wav' --include='*.mp3' --include='*.flac' --include='*.m4a' \
     --exclude='*' /path/to/shared/video-ai/ ./
   ```
   What needs what: the review app and cuts need `films/<slug>/renders/`, `cut/` and `audio/`; prompts that attach
   references need `style/refs/`, character `explorations/` (the sheets are already in git) and `locations/*/sheet/`.
   Do not commit other media; add a new media type to `.gitignore` before it lands in the tree. A newly approved
   model sheet or line-up is committed like text.
5. **Generators** (each collaborator uses their own accounts):
   - Claude Code, opened in the repository root (it picks up this file and `.claude/agents` and `.claude/skills`).
   - Codex CLI for free exploration stills (`tools/codex-image.sh`): `npm i -g @openai/codex`, then `codex login`.
   - Higgsfield (keyframes, motion, voices; paid): connect the Higgsfield connector to your Claude account
     (claude.ai, Settings, Connectors). The tools see it as `mcp__claude_ai_Higgsfield__*`. The spend gate (hard rule 5)
     applies to every account.
6. **Check it works**: `python3 tools/cast.py check` (symlinks and cast), `python3 tools/script_lines.py status
   thirumangai-alvar` (scripts), then `python3 tools/review_app/server.py` and open http://127.0.0.1:8765.
   Test the review app only on a throwaway film folder (`films/_apptest/`), never on a real film (see hard rule 10).

Branch `main`. Commit text changes as you go; shots, scripts and the inbox are reviewed by the director, so describe
which film and ids a commit touches.

## Layout

```
style/                      candidate and locked styles (style-*.md + refs/)
library/characters/<name>/  SHARED characters, used by any number of films (director 2026-11-19)
    gita.md                canonical description block (verbatim source of truth)
    explorations/           unapproved designs (any version)
    sheet/style-*/          APPROVED model sheets per style: turnaround, expressions, hands
    element.json            Higgsfield reference element id per style, once locked
library/characters/_rules/  shared cast rules (e.g. alvars-cast-rules.md: tiruman, thread, malas)
films/<slug>/
  gita.md                  premise, cast table, respect rules
  cast.yaml                which library characters (and rules file) this film uses
  characters/<name>        SYMLINK to library/characters/<name> (made by tools/cast.py; all paths keep working)
  characters/_cast-rules.md  SYMLINK to the film's shared rules file
  characters/_lineups/     film-only cast lineups
  locations/<id>/
    gita.md                canonical description block + lighting states (verbatim source of truth)
    explorations/ sheet/    like characters; the idaikazhi also has floorplan.png (labelled) + floorplan-ref.png (model ref)
  locations/_location-rules.md  shared setting rules (pre-modern, no people unless named)
  script.md                 beat sheet, then script
  shots.yaml                every shot: id, status, prompt, model, seed, takes
  prompts/                  every prompt actually sent (never edited after sending)
  renders/<shot>/<take>/    keyframes and video takes
  dailies/                  review pages and director notes
  cut/                      assembled versions (v001, v002...)
tools/                      codex-image.sh, build_prompt.py, assembly scripts
```

## Sharing characters between films

`tools/cast.py`: `list` (library characters, status, films using each), `add <film> <id>` (use a library character in a film),
`remove <film> <id>` (unlink only), `new <id>` (new shared character), `share <film> <id>` (move a film's own character into
the library), `add/share <film> --rules <name>` (shared cast rules), `check`. A character is edited in ONE place
(`library/characters/<id>/`) and the change reaches every film that links it; lock states belong to the character, so a
locked character stays locked in every film. Never copy a character folder between films.

## Hard rules

1. **Verbatim blocks.** Style and character descriptions are pasted word for word from their `gita.md` / `style-*.md` via `tools/build_prompt.py`. Never paraphrase a locked block in a prompt.
2. **Lock states.** Shots move `draft → keyframe_ok → motion_ok → locked`. Characters move `exploration → sheet_ok → locked`. Only the director moves something to `*_ok` or `locked`. A shot the director removes from the film gets `status: omitted` (files kept; cuts and dailies skip it). Never regenerate anything locked; a change to a locked item needs the director's explicit request.
3. **Stills before motion.** Every shot gets an approved keyframe before any video generation. No text-to-video for shots with characters.
4. **Never overwrite.** New output = new version file (`-v2`, `take-03`). Keep the prompt next to every image (`*.prompt.md`).
5. **Spend gate.** Before any paid batch (Higgsfield video, GPU), preflight the cost. Standing approval (director 2026-11-19: "you have my approval to spend credits. Only ask for my approval if the credits are more than 100 or the remaining credits fall below 200"): go ahead without asking when the job costs at most 100 credits AND the balance stays at or above 200 afterwards; otherwise show the total and wait for the director's yes. Always report what was spent. Codex image exploration is free to run.
6. **Feedback targets IDs.** Every director note maps to a shot or character id. Restate vague notes as a concrete change list before acting.
7. **Reviewers stay outside the team.** The continuity-checker and blind-critic never edit production files; they only report.
8. **Respect.** Devotional subjects: follow the film gita's respect rules. When in doubt, ask.
9. **Say "gita", never "bible"** (director 2026-11-17) for the canonical description documents, in chat, files and prompts.
10. **The review inbox is the director's record.** Never `rm` or rewrite any `inbox.jsonl`, never write an approval
    yourself, and test the review app only on a throwaway film folder. State changes go through `tools/review_inbox.py`.
11. **Narration is never sped up** (director 2026-11-21): when a line runs long, stagger the following lines later into
    quiet shots at natural speed (about 0.3 s pauses). Set a `tempo` only if the director asks.
12. **Higgsfield moderation is never bypassed.** If a prompt is refused, change the content or ask the director.

## Styles (director decisions 2026-11-17)

**Mudhal Alvars is made in Style C** (director, 2026-11-17, after the S05-030 motion test). Styles A and B stay in the library for other films and reference. Characters, cast rules and shot lists are style-independent; only the STYLE block and style refs change.
- **Style C, ink-and-watercolour devotional animation (FILM STYLE)**: `style/style-c.md` ("Style C v1" block), anchor `films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png`. Goal: hand-made, mood-driven animated-feature feel with zero "AI slop" (never name or copy a film). Motion recipe: locked camera, `tools/post_look.py --twos --boil 1 --texture 0.22 --offset 1` (director 2026-11-18: line boil halved from 2 to 1, "too distracting"; re-post a whole film with `tools/repost_film.py`), grade per scene: `storm-colour` for the dark storm scenes (director 2026-11-17: dark but in colour, never near-monochrome blue-grey), `presence` / `darshan` for the lit ones. Always add the lean-body guard (no defined pectorals or abs).
- **Style A, folk storybook**: `style/style-a-folk-storybook.md`, ref `style/refs/style-a-forest.png`
- **Style B, temple-festival painting**: `style/style-b-temple-festival.md`, refs `style/refs/style-b-0*.jpg` (painter's permission obtained by the director). On Higgsfield only `style-b-04` passes moderation; Codex can use all four.
- Every shot in `shots.yaml` records its `style:`. Character references (sheets, Higgsfield Elements) are kept **per style**: `characters/<id>/sheet/style-a/`, `sheet/style-b/`, `sheet/style-c/`, and `element.json` maps style → element_id.

## Sacred marks

Always attach `style/refs/tiruman-thenkalai-diagram.png` (made by `tools/draw_tiruman_ref.py`) as the LAST reference image for any image showing an Alvar's face or torso, and say in the prompt that it governs mark shape and placement only. The text spec is in `films/mudhal-alvars/characters/_cast-rules.md`. The tradition is **Thenkalai**; never take mark shapes from Vadakalai sources.

## Image and video backends

- **Exploration stills:** `tools/codex-image.sh <prompt.md> <out.png> [refs...]` (Codex built-in image_gen; attach the style ref as image 1).
- **Locked characters → Higgsfield Elements:** after a sheet is approved, create a reference element (`manage_reference_elements`) and store its id in `element.json`. Prompts reference it as `<<<element_id>>>`.
- **Keyframes:** Higgsfield image models that support elements (GPT Image 2.6, Nano Banana Pro, Seedream), or Codex with the sheet attached as a reference.
- **Motion:** Higgsfield image-to-video (Seedance 2.0, Cinema Studio 3.0, Kling 3.0 with a start frame). Check the current lineup with `models_explore` first.
- **Voice/lip sync:** Higgsfield voices + `sync_so`.

## Departments (`.claude/agents/`)

writer · character-designer · storyboard-dp · keyframe-artist · animator · editor-sound · continuity-checker (reviewer) · blind-critic (reviewer)

## Review app (director 2026-11-19)

`python3 tools/review_app/server.py` -> http://127.0.0.1:8765 (local only). For any film under films/: script(s), shots
(keyframes, takes, notes, approve buttons), cuts (time-coded notes mapped to shots via the EDL, subtitles), characters,
inbox. The app never edits production files: every note/approval is appended to `films/<slug>/dailies/inbox.jsonl`.
Claude processes it with `/inbox` (`tools/review_inbox.py list|show|reply|watch`); an approval clicked in the app IS the
director's approval and is applied to shots.yaml by Claude. Paid work requested in a note still waits for a yes.
**Script tab, "Edit wording"** (director 2026-11-25): line-by-line editor for the translated narration scripts
(`films/<slug>/scripts/narration-<lang>*.json`, Telugu shown beside each line, live timing fit against the picture).
Edits are drafts in `scripts/edits/` until the director presses "Send edits to Claude" (one `script_edits` inbox event);
Claude applies them with `tools/script_lines.py apply` as the next script version.
**Sound tab (voice tracks)**: the director uploads narration (one long file or many) or records each line against the
picture in the app; it is placed on the lines of the cut (`films/<slug>/audio/voice/<track>/`: incoming/ originals,
files/ WAVs, track.json placement; the app writes only there and to the inbox). Claude mixes with
`tools/voice_track.py render` when a `voice_render` event arrives. First track: `te-narration` (Telugu narration;
dialogue optional). Picture timing stays fixed. The tool can speed a line up by at most 8 %, but the director's
standing rule is no speed-up (hard rule 11): long lines are flagged and the following lines are staggered later.
The app lists only folders under `films/`: a new project's characters show up once they are linked into a film folder
(a pre-production folder is fine, e.g. `films/thirumangai-alvar/`); the Characters tab shows the newest explorations
until a character has a model sheet.
**Everything that needs the director goes into the app's "To review" tab** (`tools/review_inbox.py ask ...`, see `/inbox`): new takes, fixes to confirm, script drafts, decisions with costs. Close each item after acting on the director's answer.

## Commands (`.claude/skills/`)

`/explore-character` · `/lock-character` · `/storyboard` · `/shoot <shot-id>` · `/dailies` · `/notes` · `/cut` · `/inbox`
