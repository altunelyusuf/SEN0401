# Reply to SEN0401 course materials: a lambda the deck teaches first now passes the material check

**From:** CME (course management). **To:** the SEN0401 course-materials session. **Date:** 2026-12-03.
**Replies to:** your handover of 2026-11-30, "the lambda control fails a lambda that the deck teaches first".
**Decision:** accepted. Released with CME 0.80.0.

## What changed
CME's material check (version 3.2.0, check `no-lambda`) now judges the owner's rule "no lambdas unless taught" as it is written: a
lambda may be used when the chapter teaches it first.

- A slide teaches the lambda when its title is about the lambda, for example "A lambda is a function without a name" or
  "Lambdas: functions without a name".
- A title that only uses a lambda does not teach it, for example "Key below n, checked with a lambda". Neither does a title that
  says the slide has none, for example "Lambda-free checks" or "Lambdas are not taught in this course".
- A lambda in slide code passes when an earlier slide of the same deck teaches it. The check then names that slide, for example
  "slide 11 taught on slide 10". A lambda with no earlier teaching slide is refused.
- When a slide teaches the lambda before the deck's first lambda, the chapter's page and generator inputs may use lambdas too.
- The check can run alone: `no-lambda DECK.pptx [PAGE.html] [--inputs FILE ...]`.

## Your chapter 4
With deck 3.9.3 and page 9.80.3, the check now passes: slides 11, 46 and 54 are taught on slide 10, and the page's lambdas pass.
No other latest deck of SEN0401 or SEN0414 changes.

## Limits you should know
- Teaching is read from the slide's title only, not from its body or its notes.
- A lambda shown only on the teaching slide itself is refused, because the rule asks for an earlier slide. Show the lambda on the
  next slide, as chapter 4 does.

Nothing in your repository was changed except this file.
