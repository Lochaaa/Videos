---
name: inbox
description: Read and act on the director's notes and approvals from the Studio Review app (tools/review_app), answer them in the app, and watch for new ones. Use for "/inbox", "check my notes", "I left notes in the app", or when a watched inbox reports a NEW event.
---

# Inbox (Studio Review app)

Args: `<film-slug>` (default: the film in progress).

The director reviews in the local app (`python3 tools/review_app/server.py`, http://127.0.0.1:8765): script, shots,
takes, cuts (time-coded notes are mapped to the shot by the cut's EDL), characters. Every note/approval is appended to
`films/<slug>/dailies/inbox.jsonl`; you answer through `tools/review_inbox.py reply`, which the app shows in its Inbox tab.

1. `tools/review_inbox.py list <film>`: the open events. Mark each one you pick up `--state seen`.
2. For each event, follow `/notes`: restate it as a concrete change list on shot/character ids (hard rule 6), then act.
   - `approve_keyframe` / `approve_motion`: these ARE the director's approvals. A keyframe approval from a Shots card
     carries the chosen frame in `target.take` (draft shots show their `key-*.png` candidates); record it with
     `tools/approve_keyframe.py <film> <shot> <target.take> <event-id> [--card <queue_id>]`. Motion: `tools/approve_motion.py <film> <shot> <target.take or motion.select> <event-id> [--card <queue_id>]`
     (the Shots tab's bulk approve sends approve_motion for keyframe_ok shots with a take). Apply them in shots.yaml (status
     keyframe_ok / motion_ok; for motion set `motion.approved` to the event's `target.take`) with a dated note quoting the
     event id, then reply `--state done`.
   - Free work (Codex stills, post fixes, cuts): do it, reply `--state done --text "<what changed, file/cut to check>"`.
   - Paid work: never start it from a note alone. Preflight the cost, reply `--state question --text "<plan, credits>"`
     and wait for the director's `reply` event (kind `reply`, `re: <id>`) saying yes.
   - Unclear or a creative call that is theirs: `--state question` with the options and your recommendation.
   - `script_edits` (Script tab, "Edit wording"; target `{type: script, file, lang}`, the event carries `edits: [{id, old, new}]`):
     the director's own wording for narration lines. Apply it as the next script version with
     `python3 tools/script_lines.py apply <film> <lang> <event-id>` (writes narration-<lang>-vN.json, the read-through
     .txt and script-final-vN-<lang>.md; never overwrites; clears the applied drafts). Do not reword the director's text.
     Report every line it marks `over` (too long for the picture) with a shorter option, then raise a `script` item
     for the new version and close the event.
     A wording change the director gives in chat (e.g. "replace X with Y everywhere") goes into the same next version:
     `apply <film> <lang> [<event-id> ...] --replace "X=>Y" --note "director in chat <date>: '<their words>'"` (whole word,
     case-sensitive; check the lines it touched and any exception they named).
   - `voice_render` (Sound tab, "Send to Claude: mix into a cut"; target `{type: voice, track}`): check the placement
     (`tools/voice_track.py status <film> --track <track>`), listen-check nothing is missing, then render:
     `tools/voice_track.py render <film> --track <track> --version <latest cut>-te<N>` (cleans each take, speeds up
     lines that need <= 8 %, moves the music duck to the Telugu lines, builds the cut with Telugu subtitles). Report
     lines flagged too long, then raise a `look` item with the new cut's review copy and close the event.
   - `reply` events answer an earlier question: read the `re` event, continue it, then close both.
3. Keep replies short and concrete (what changed, where to look: shot id, take, cut version + time).
   **Batches**: the director usually collects notes in the app and sends them together (events share a `batch` id;
   `list` groups them, `watch` prints `NEW BATCH`). Read the WHOLE batch first, restate it as one change list (notes
   can affect each other), mark every event `seen`, then work through it and reply per event; group paid work into one
   quoted question.
4. While working in a session, watch for new notes: run `tools/review_inbox.py watch <film>` under the Monitor tool
   (persistent); each `NEW ...` line is a fresh event: acknowledge it with `--state seen` right away, then work it.

## Call out what needs the director (the app's "To review" tab)

Whenever you produce something the director must look at or decide, raise it right away, one item per thing:
`tools/review_inbox.py ask <film> --kind motion|keyframe|look|script|decision --title "<shot/topic + time>" --look "<exactly what changed and what to check>" --target shot:<id> | cut:<v>@<sec> | script:<file> | character:<id> | general --media <takes, clips, before/after sheets>`.
- motion/keyframe: a new take or keyframe waiting for approval (shots in keyframe_ok with a new take also appear automatically).
- look: a fix or sequence to confirm (darkening, paint fixes, a re-graded scene).
- script: a script or subtitle draft. decision: anything that needs a yes/no or a choice, with the cost if paid.
The director answers from the card (Approve / Looks good / Note); the event carries `queue_id`. After acting, close it:
`tools/review_inbox.py close <film> <item-id> --text "<what was done>"` (approved shots also leave the list on their own).
`tools/review_inbox.py queue <film>` lists open items.

Never edit inbox.jsonl (it is the director's record); state lives only in inbox-status.json and review-queue.json.
