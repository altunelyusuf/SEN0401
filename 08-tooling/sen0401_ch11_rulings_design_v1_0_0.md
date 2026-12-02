# Chapter 11 under the three rulings (box 18, story ST_Rulings_Ch11)

Rulings: no lambda unless taught; abbreviations written in full at first use; a reference stays when it is cited anywhere (lecture, reports, slides, pages or ontologies). Chapter 11 had been rebuilt outside the lineage; that work is evidence only and was not adopted. Here the chapter 11 page and deck are built inside the box: the abbreviations pane and cited-references list that chapters 1-10 and 12-14 carry are ported to the page, and the deck writes each abbreviation in full at first use. The checker 1.0.4 now counts the deck's own links, picture credits and block or transaction numbers as citations, so every chapter is judged on all its sources.

```mermaid
classDiagram
  class Chapter11 { +deck 2.7.1 +page 9.101.2 }
  class PortTool { +run(page) adds abbreviations pane and cited references }
  class RemedyTool { +run(deck, page) writes abbreviations in full, keeps every reference }
  class Checker { +A1..A5 +lambda scan +citations from lecture, ontologies, deck links, credits, ids }
  class PageTest { +394 features }
  Chapter11 <-- PortTool : new page version
  Chapter11 <-- RemedyTool : new deck and page versions
  Checker --> Chapter11 : reads page, deck, ontologies
  PageTest --> Chapter11 : runs page
```

```mermaid
sequenceDiagram
  participant P as Port tool 1.0.0
  participant R as Remedy tool 1.0.2
  participant C as Checker 1.0.4
  participant T as Page test 9.45.0
  P->>R: page 9.101.1 with panes
  R->>C: deck 2.7.1, page 9.101.2
  C-->>R: violations 0, uncited 0, unproven 0 on 14 chapters
  R->>T: page 9.101.2
  T-->>R: 394 features passed, 0 failed
```
