# Chapter proof flow: design (v1.0.0)

How one chapter is made to hold the three rulings and then proven, by a tool that is not the one that made the change.

## Class diagram

```mermaid
classDiagram
  class Chapter { +number +deck +page }
  class Remedy { +expandFirstUses() +addAbbreviationRows() +alignLectureToNotes() +removeUncitedReferences() }
  class IndependentChecker { +A1() +A2() +A3() +A4() +A5() +pageHealth() }
  class DeckStandardCheck { +twelveControls() }
  class RenderReview { +renderChangedSlides() +read() }
  class ProofRecord { +checkerOutput +standardResult }
  class Box { +open() +act() +close() }
  Remedy --> Chapter : writes new versions
  IndependentChecker --> Chapter : reads latest versions
  DeckStandardCheck --> Chapter : reads deck
  RenderReview --> Chapter : reads changed slides
  ProofRecord --> IndependentChecker : holds output
  ProofRecord --> DeckStandardCheck : holds result
  Box --> ProofRecord : closes with it as evidence
```

## Sequence diagram

```mermaid
sequenceDiagram
  participant Box
  participant Remedy
  participant Checker as IndependentChecker
  participant Std as DeckStandardCheck
  participant Review as RenderReview
  Box->>Remedy: chapter number, new versions
  Remedy-->>Checker: new deck and page
  Checker-->>Box: violations, unproven references
  Box->>Std: deck
  Std-->>Box: 12 of 12 or failures
  Box->>Review: changed slides
  Review-->>Box: fits or reword
  Box->>Box: commit work, act, close with proof record
```
