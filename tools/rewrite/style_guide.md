# Speculative Markets text style

Target: read like Victoria 3's own English (samples in vanilla_reference.md). A person wrote it, for players.

From the game:
- Toasts say what happened, plainly, often in the present perfect ("has refused", "has spread"). One or two short sentences.
- Event text is narrative and concrete, with a little period colour. Options are short and in the speaker's voice.
- Tooltips are terse and factual, the way vanilla lists effects. Effect lists stay lists.

From "How to humanize AI text" (Microsoft):
- Vary sentence length and shape. Never open several neighbouring lines the same way.
- Put the main idea first.
- Plain words and concrete verbs ("decide", not "make a decision"; "use", not "utilize").
- Cut filler ("in order to", "just", "basically") and stock connectors ("additionally", "furthermore").
- No vague stock phrases. Say the specific thing.
- Read it aloud. If it sounds stiff, it is.

When to change a string (learned from the pilot, where blind judges threw out taste-only edits):
- Keeping the original is the default. Change a string only to fix a problem you can name: a vague "it" or "its", broken grammar, a missing "if", a stiff or machine-sounding phrase, a word the game never uses, a "Label: description" shape, a run-on sentence, or meaning that is hard to follow.
- Never swap a word for a synonym just for taste. "Cut" to "dented" lost; "lets it down" to "to bring it down" won because the old line was broken.
- Prefer words the game itself uses. tools/rewrite/count.py "phrase" shows how often the game's English uses a phrase; zero or one use is a warning sign.
- Do not rename things. Title Case labels, headers, button and action names, goods, laws and term names stay as they are, so the rest of the mod still matches them. Refer to an action by its exact name ("Restrain Speculation", not "Restraining Speculation").
- Keep the length about the same or shorter unless clarity needs the words.

House rules:
- No colons, semicolons or dashes in shown text. Never "Label: description".
- Never change a number, a game term, or what the line means.
- Every [ ], $ $, #v #! and @ ! piece stays exactly as it is.
- Toast bodies stay one or two short sentences. Detail belongs in tooltips.
