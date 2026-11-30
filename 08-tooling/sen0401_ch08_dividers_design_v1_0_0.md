# Chapter 8 dividers: design (v1.0.0)

How the seven divider slides are added to the chapter 8 deck, and how every slide number, the route slide, the notes and the page follow the new order.

## Class diagram

```mermaid
classDiagram
  class Deck { +slides +notes }
  class DividerSlide { +title +subtitle +conceptPills +meaningLines +partTable +notes }
  class DividerTemplate { +shapesOfChapter7Divider }
  class SlideMap { +oldToNew(n) +dividerPositions }
  class Renumberer { +footers() +slideReferences() +routeChips() +answerRanges() }
  class Page { +lecture +chapterCode +mission }
  class Checks { +deckStandard() +independentChecker() }
  DividerSlide --> DividerTemplate : copies the form of
  Deck --> DividerSlide : gains seven
  Renumberer --> SlideMap : uses
  Renumberer --> Deck : rewrites text and notes
  Page --> Deck : lecture equals notes
  Checks --> Deck : reads
  Checks --> Page : reads
```

## Sequence diagram

```mermaid
sequenceDiagram
  participant Build as Divider build
  participant Deck
  participant Map as SlideMap
  participant Page
  participant Chk as Checks
  Build->>Deck: insert seven dividers before the first slide of each part
  Build->>Map: old slide number to new slide number
  Build->>Deck: footers, slide references, route chips, answer ranges
  Build->>Page: lecture entries, code slide numbers, notes copied from the deck
  Build->>Chk: deck standard (D10 measured) and independent checker
  Chk-->>Build: 12 of 12 and no violation, or the failing element
```
