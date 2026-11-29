# Playbook: Motion films

For an animated video (an explainer, a product walkthrough, a teaser), a video embedded in a deck or a
site, and the short motion study that settles an animated beat in Design. Read it with `ethos.md` and
`banned-defaults.md`; this file adds what is particular to film and never overrides them.

Motion is a Claude artifact type for short, linear films. Claude writes each scene as code, so every
frame is a function of time; reviewers comment on an exact moment or a time range; the film exports as a
video file (MP4). A film is not interactive, so it never replaces a live deck or site. Guide uses
it as **a motion study in Design**, the default way to review any beat that moves; as **the
deliverable**, up to five minutes with an original wordless score, or the approved reference a
live animation is matched to frame by frame; and as **a video embed** in a deck or site, as its MP4.

**Find the Motion type first,** once per session: the Artifact tool's `list` with `scope: "types"`, and
take the `type_url` of the type titled Motion (or, if it was renamed, the one whose description names
animations and films) from that listing, never one written down earlier or in a
file. If the listing says more types exist than it shows, page on or narrow it (`type_query`) before deciding. Three outcomes, each said in one line before going on:
- **Listed:** create a film by publishing with that `type_url` and a `title` in the user's words. The
  type's own instructions come back with it; follow them on mechanics. This file decides what the film
  must be.
- **Not listed** (the listing worked and has no Motion type): this account doesn't have it; use
  "If Motion isn't available", at the end of this file.
- **The listing failed,** or there is no Artifact tool in this session: say Claude couldn't check for
  Motion here, which is not the same as the account lacking it, and use the same fallback.

## The format questions

Ask these after the goal, one per question, your pick first; skip any answered, saying what you took.

1. **How long?** Up to five minutes; Motion won't load a film over 300 seconds. Recommend the shortest
   length the messages need once each has its hold (Plan, below). A fixed slot ("a 60-second spot")
   is a constraint: the storyboard fits it by cutting beats, never by speeding them up.
2. **What shape?** "16:9 widescreen, 1920 x 1080 (Recommended for screens and decks)" · "9:16 vertical"
   · "1:1 square". Each extra shape is a second film composed for that frame, never a resize, so ask now.
3. **Sound?** "An original wordless score with light sound effects" · "Score only" · "Silent". Motion
   writes music and effects, never speech or a voice-over, and never an existing song or jingle.
4. **Where will it play?** A website with sound, a silent looping screen (an event booth, a lobby), a
   deck, a chat or email (watched muted), a social feed; often several. Any muted venue means every
   message reads with the sound off. A loop cuts cleanly from the last frame to the first, or gets a
   separate loop version: ask which.
5. **Is the film the deliverable, or the reference for a live build?** A reference film is matched frame
   by frame later, so its timings become the live build's timings.

## Plan: the storyboard

The storyboard is the plan's core, in a table in the Plan tab, one row per beat:

| Beat | Seconds | What the viewer takes away | First frame | Last frame | On-screen words | Sound |
|---|---|---|---|---|---|---|

- **One point per beat,** in a sentence. The first and last frames must mean different things, and the
  moment between them makes the point (`ethos.md`, principle 2).
- **Budget the holds before the length.** Each beat gets time to arrive, then a hold long enough to read
  its words twice at a normal pace (at least about 1.5 seconds after the last word lands; the final
  card holds at least 3 seconds). Add the beats up. Over the length: cut the least essential beat.
- **On-screen words verbatim,** short, in the user's approved wording.
- **Material.** List what exists (logo, screens, photos) and what doesn't. Anything that must be drawn
  new is drawn in the style and colors of the existing material, and flagged to the user as new.
- **The brief's bans become standing rules** at the top of the plan ("no hand-drawn arrows").
- **The score in plain words:** a mood, two instruments in everyday terms, where it lifts, where it
  drops, and any silence the user asks for. Each sound cue sits in the beat row it belongs to.

## Design: a short Motion study

- **References first,** per `ethos.md`. For film, ask what they like about how each reference moves,
  not only how it looks.
- **Two or three directions, each as a short Motion study** of the same key beat (about 5 to 15
  seconds), same content, same frame: a board can't show pace. Comment rounds at exact seconds (Build,
  below) on the picked study until each hold lands and the settle is clean.
- **The look** (design.md, section 6) for a film: colors as hex values with their roles, the type and
  its sizes on a 1080-high frame, how things enter and leave, hold times, the settle, where depth and
  light are used, and the sound rules. Log the pick. A reference film's seconds become the live build's
  timings, compared frame by frame.

## Answering Motion's questions from the plan

Before the first film, Motion asks Style, Colors and Length; unanswered, its own picks give every film
the same generic look. Never let them decide:
- **Settle all three in the request that creates the film,** so Motion skips its form. Style: the
  picked direction in one sentence, with its motion rules. Colors: the look's hex values in their
  roles, stated as "these colors and no others". Length: the storyboard's exact seconds.
- **If the form appears anyway,** answer each row with Other and the same words, never Motion's offers.

Motion also carries its own craft rules. Several contradict `ethos.md`, so every request to Motion (the
first build and every revision round, since it re-reads its rules each time) states the overrides:

| Motion's default | What this film does instead |
|---|---|
| Every hold keeps moving: a slow push, a drift, shapes breathing, lines boiling | Once a beat lands it holds still. Movement during a hold only where the look names it |
| Overshoot, spring, squash and a decaying wobble on arrival | A quick settle, 500 ms or less, unless the look asks for more; nothing moves after the final settle |
| Flat color; no glows or gradients unless a brand already has them | Depth and light exactly as the look sets them: none it doesn't name, and none that reads as a drop shadow |
| A four-color palette mix, filled out with made-up tints | Only the look's colors, in its roles; the accent only where the look puts it |
| Its own type motion and type sizes | The look's entrances and sizes |
| A check or a still only when the user asks | Guide's gate review and the MP4 check are the user's ask: render the stills they need |

Give Motion the storyboard as a list of beats with their start times and their words verbatim, the
assets, and the score brief. Name any drawn-new material as new.

## Build

- **One film per shape,** titled in the user's words, with the shape when there are several.
- **Watch it against the storyboard,** by eye at each beat's second: the words exact, each beat in place,
  each hold long enough, the settle clean, nothing from the standing rules; muted too, for a muted venue.
  Length within the plan's tolerance (say, two seconds); a long film loses a beat, never speeds up.
- **Comment rounds at exact seconds** ("0:07 arrives too early", "0:31 to 0:34"): re-read the standing
  rules, map every open comment to its beat, decide related ones together, apply the round in one pass.
  Reply in each with what changed at that second ("0:18: the chart now holds 2.5 seconds instead of
  1.2") and leave it open. An open comment at a gate is blocking.
- **The score:** it runs the film's length and fades by the last second; each cue is tied in the code to
  its picture event's beat time; the peak is louder than the opening and below full scale (about -1 dB,
  `volumedetect` where ffmpeg is installed); effects sit under the music; no existing melody, no words.
  Give the user the cue list to hear with the sound on: their ear is the final check.

## The MP4 check

The film's one essential check. Claude can't make the video file: the user presses Export on the film's
page and saves the MP4 into the deliverable's folder, the owner's open step until it arrives (sign-off
can wait, or go ahead with it listed as open). Compare the MP4 with the live film at every commented
second, each rest frame and the first and last frames (blur, shadows, gradients and hairlines can band in
export); check size, frame rate, duration, a sound track, and for a loop a clean cut back to the first.

## Finish checks that apply

All six in `ethos.md`: it beats the approved study side by side at the same seconds; the quick gate
review finds nothing blocking; every rest frame matches the end of its motion; it reads on the smallest
screen it plays on (a phone, a booth screen across a room); it plays steadily; and the owner plays the MP4
where it will run, with and without sound, and signs off.

## If Motion isn't available

Build an **HTML animation**: one self-contained page where every frame is a function of time, with play
and pause, a time readout, and keys that jump to each beat's second; reviewers comment by its seconds.
A score uses the browser's audio. For a video file, capture frames in a headless browser and join them
with ffmpeg, under a time limit, stopping only by the ids you hold (shared/browser-safety.md), or ask the
user to screen-record. The storyboard, holds, settle and MP4 check apply unchanged.
