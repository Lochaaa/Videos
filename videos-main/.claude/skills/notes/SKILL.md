---
name: notes
description: Turn the director's feedback into concrete, scoped changes and apply them. Use whenever the director gives feedback on characters, shots or cuts, or for "/notes".
---
# Notes

1. Collect the notes: from the conversation, or from the dailies page (comments or stored notes).
2. Map every note to a target id (character id, shot id or cut version). If a note is ambiguous, ask instead of guessing.
3. Restate them as a change list: `target | change | which files or prompts change | what gets regenerated | cost`. For vague notes ("feels flat"), propose 1–2 concrete interpretations.
4. Get the director's OK on the list (a "go" covers everything listed).
5. Apply the changes:
   - Character look → edit the canonical block in gita.md (bump the version), then regenerate the explorations.
   - Shot → edit the prompt as a new version and re-shoot that shot only.
   - Never touch anything locked unless the note explicitly unlocks it.
6. Append each note to the target's `notes:` list in shots.yaml, or to its character gita, with the date and the resolution.
