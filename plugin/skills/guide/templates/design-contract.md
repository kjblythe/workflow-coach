<!-- template: The design contract, for big work with several builders only (design.md, section 6); other
work keeps the look as a few lines in the plan Doc. Short: every builder works from it. A change to it is a decision: log it in the plan Doc. -->
# Design contract: {{deliverable}}

Direction: **{{direction_name}}**. {{one_sentence_on_the_idea}}
Picked {{date}} (D{{n}}). Brand guide: {{the one the user named, and what it fixes | none}}.

## Colors
| Token | Value | Used for |
|---|---|---|
| {{--ink}} | {{#hex}} | {{body text}} |

## Type
- {{family, weights, sizes for each level, line length}}
- Fonts come from: {{files in fonts/ (downloaded on the user's yes) | system fonts named here}}. Settled
  now, so the build never falls back to a font nobody saw.

## Layout
- {{grid, margins, the sizes in scope (smallest to largest), what changes on a phone}}

## Visual vocabulary
- {{each kind of content and how it is shown: a number, a quote, a comparison, a step, a chart}}

## Motion
- {{what moves, how it enters, timing and easing, holds, the resting frame, reduced motion}}

## Ruled out
- {{what the user ruled out, in their words, dated}}

## References
- {{each reference: what the user likes about it, in their words}}
