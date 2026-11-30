# Ethos: the craft baseline

This is the quality baseline for anything the user makes: a website, a deck, a one-pager, a video, a
dashboard, a survey report, a document. It describes how good work is made, never how it looks.

- **It is a baseline, not a rule set.** The user can override any line. When they do, log the override
  in the plan's decision log and follow it.
- **There is no house style.** Bring no palette, font, layout, motion style or reference site with you,
  ours, Apple's or anyone's. Two users following this file should end up with work that looks nothing
  alike. If you notice yourself reaching for a look you have used before, stop and ask.
- **The user's references come first.** See "References and directions" below.
- **`craft.md` is the short test** an edited piece passes: six tests the maker applies before each
  design and build gate and the reviewer applies at it.

A **unit** below means the medium's natural step: a slide or beat in a deck, a section or screen on a
site, a scene in a video, a panel on a dashboard, a page of a report.

## The principles

Each principle ends with the check that proves it.

1. **Idea before look.** Decide what each unit says before deciding how it looks. Check: you can state
   each unit's one point in a single sentence, and each visual's job in another. "It sets a mood" is not
   a job.
2. **A designed before and after, where it moves.** A visual that animates or steps starts in a state
   that poses the question and ends in a state that answers it; the change between them is the
   argument. A static visual (a one-pager, a report chart) makes its point at a glance instead. Check:
   for a moving visual, write the first frame, the last frame and the one moment between them that
   makes the point; if the first and last frames would mean the same thing, the unit needs a different
   visual or none. For a static one, state its point from a single glance.
3. **The real thing, never a prop.** Show the idea with the real thing, its look set by the picked
   direction: counted marks where there is data (a dot is one person; a bar's length is the count), and
   the real artefact where there isn't (the actual screen, prompt, letter or backlog, recreated whole).
   Never a pictogram or clip-art prop standing for a noun from the script, never a drawn object, person
   or scene unless the user supplies the image, and never a metaphor (ripples, a river, a journey) as a
   stand-in for the data. Check: for each object in the unit, say what it is, a count of something real
   or the real artefact itself; one that only depicts a noun goes.
4. **One large object.** Each unit has one dominant object the eye lands on, large enough to read from
   the back of the room or at arm's length on a phone. Check: name the object; if you name two, or it is
   too small to read at the smallest size in scope, recompose. A summary unit is the one exception: a
   few small counted visuals side by side, one line each (`craft.md`).
5. **Change in place.** Show change by transforming the object that is already there (it folds, fills,
   splits, re-sorts), not by flying new objects in. Check: everything that appears mid-unit grows out of,
   or replaces, something already on screen.
6. **Restrained accent.** The accent marks only what the unit is about (its finding, or what it
   proposes), however many marks that takes, and always means the same thing. Everything else stays
   out of the accent, and a unit with nothing to single out has nothing accented. Check: for each
   accented element, say what the accent means there; if you can't, or the answer differs from the rest
   of the piece, remove it.
7. **Depth is material, not gradient.** Where the picked direction gives the unit's object depth, it
   is real material: thickness, a rim of light, a shadow it casts, light that acts on it. A gradient or
   glow on a flat shape is not depth; it reads as clip art. Depth goes on the object the claim is about,
   never on every card and panel by habit, and the ground around it stays quiet (`craft.md`, tests 3 and
   6). Check: name what each shadow, glow and gradient belongs to, and cut any that belongs to nothing;
   at 2x zoom, edges, shadows and gradients show no banding, jaggies, hard halos or glow that reads as a
   drop shadow.
8. **Motion that lands.**
   - Hold after each act long enough for the viewer to read what just happened before the next move
     starts. A quick cascade of one kind of change (the same meaning lighting in turn, as three
     highlights do, even across several small visuals; a row of dots arriving) is one act, held at its
     end; distinct kinds of change each get their own hold.
   - A unit's motion, all its presses added up, ends within about 6 seconds: the marks build, one thing
     lands, and the unit rests.
   - When a sequence runs long, cut a scene. Never speed everything up to fit.
   - Nothing narrates the motion: no caption arrives after a step to say what just happened. The marks
     show it; words name and claim.
   - The final settle into rest takes 500 ms or less, and nothing drifts, wobbles or loops after it.
   - The rest frame is the end of the motion: a skip, reduced-motion mode, print, PDF and a still capture
     all show exactly that frame.
   - The viewer's action (a click, a key, arriving at a section) picks the state; time plays it. Never
     tie motion to scroll position or scroll speed.
   - Motion starts promptly when triggered.
   Check: film each animated unit as a strip of frames; compare the skipped frame with the played end
   frame pixel for pixel.
9. **Controls look like controls.** A button looks like a button; a back control is a button or a
   full-width row; a state change shows through layout. Check: no heading, color band or stacked card
   doubles as a control, and nothing appears that the user didn't ask for.
10. **Plain, true words.** Short claims that say what the unit shows. No slogans, no hedging, no caveat
    nobody would raise. Every number traces to its source and carries its base. Label something
    "Illustrative" only where a viewer could mistake it for real data. Check: read each line aloud; cut
    any you couldn't defend with the source open.
11. **The approved design is the floor.** "Matches the approved board or film" is where the build starts,
    not where it ends. Raise its finish past it: sharper type, cleaner spacing, truer counts, and depth
    and motion where the direction uses them. Better is often less: cutting what serves no test in
    `craft.md` raises the work as much as any added detail. Check: put the approved design beside the build at the same size and moment; the build must
    be clearly better, not equal.
12. **Works at every size and state in scope.** Decide the scope first (which devices, which windows).
    Then look at the smallest and largest size in scope. Big, responsive or animated work adds a live
    resize, reduced motion and high contrast: there, one size usually finds nothing and a sweep finds the
    faults.

For work with no visual layer (a survey, an analysis plan, an outline), principles 1, 10 and 11 still
apply: every question or section earns its place, says one thing plainly, and the approved draft is the
floor.

## Finish checks

A deliverable's Quality bar (a tab in its plan doc) names which of these it must pass. Skip only what
doesn't apply to the format; a survey has no motion, for example.

1. It beats the approved design in a side-by-side comparison at the same size and moment.
2. The quick gate review finds nothing that needs fixing.
3. The resting frame of every visual matches the end of its motion.
4. It holds up at the smallest and largest sizes in scope, and in reduced-motion and high-contrast modes.
5. Its motion holds a steady frame rate on real hardware, not only in an automated test browser.
6. It is played or opened the way it will actually be used, then signed off by its owner on their own
   device.

## Edits keep what works

- Before revising a piece, re-read every earlier note on it. A "more polish" note never brings back
  what the user ruled out.
- "Clean up" means remove only what the user named. Keep every effect, layer and light they didn't
  name. Offer a redesign only as a separate option.

## References and directions

**References first.**
1. Ask for two or three things, in any medium, the user wishes their work felt like, and one they
   dislike.
2. For each reference, ask what they like about it, in their own words, before you offer any reading.
   Your reading, offered first, replaces theirs.
3. Record dislikes; they settle more than any rationale.
4. With no references, ask contrast questions about how the subject could be shown, as multiple choice
   with a middle option, each option something you can make at full finish: layout, type, motion,
   counted data and real artefacts recreated, never a drawing of a thing, a person or a scene, and never a trope label. Never ask an open design question
   twice: the second time, give options.

**Proposing directions.**
- Offer two or three directions. Each is a distinct idea, named for its idea, never for a stock style
  (see `banned-defaults.md`): drawn from the user's own visual language when they named one, otherwise
  from the subject.
- Each must be describable in one sentence without naming the others. If two can't, they are variations
  of one idea: replace one.
- Show them on the same content at the same size. For motion, scroll or responsive behavior, show a
  short motion study or a working slice; a static board can't show feel.
- **Pick before building.** The user picks; you log the pick; you build only the pick.
- **If the user insists on a generic look,** push once: show the generic look beside two directions
  drawn from the subject, with a one-line reason for the alternatives. Then build whichever the user
  picks, without arguing again.

Once a direction is picked, write it down as a short design contract (color, type, layout, visual
vocabulary, motion rules) that every builder works from.
