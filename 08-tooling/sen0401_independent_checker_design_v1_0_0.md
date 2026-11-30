# Independent checker: design (class and sequence)

Class diagram (design level):

```mermaid
classDiagram
  class Checker { +check(chapter) ChapterReport }
  class ChapterReport { chapter; A1; A2_uncited; A2_unproven; A3; A4; A5_ok; H_js_errors; violations }
  class KnownAbbreviations { abbreviation; full_name; meaning }
  class DeckReader { +stream(deck) text_blocks; +notes(deck) }
  class PageReader { +data(html) lecture, refs; +abbr_rows(html) }
  class PageProbe { +load(html) panes, js_errors, playground_note }
  Checker --> ChapterReport
  Checker --> KnownAbbreviations
  Checker --> DeckReader
  Checker --> PageReader
  Checker --> PageProbe
```

Sequence diagram (design level):

```mermaid
sequenceDiagram
  participant R as Runner
  participant C as Checker
  participant D as DeckReader
  participant P as PageReader
  participant B as PageProbe
  R->>C: check(chapter)
  C->>D: stream(latest deck)
  D-->>C: slide text, table text, notes (code and result shapes left out)
  C->>P: data and abbreviation rows (latest page)
  P-->>C: lecture, references, rows
  C->>B: load page in a browser
  B-->>C: script errors, panes filled, playground note
  C-->>R: ChapterReport (violations, unproven)
```

The checker imports no builder module. A reference with no recognisable key is reported unproven, never passing.
