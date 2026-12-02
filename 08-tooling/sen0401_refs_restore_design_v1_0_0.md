# References cited in the ontologies: restore (box 17, story ST_Rulings_A2_Restore)

Ruling: a reference stays on a chapter page when the lecture cites it, or when a research, document or domain ontology of the chapter cites it. Box 16 removed 243 references that the lecture did not cite and wrongly counted only the lecture; 406 references in chapters 1-10 and 12-14 are cited by the chapter ontologies and are put back. Chapter 11 is governed by another lineage item and is not touched.

```mermaid
classDiagram
  class Chapter { +deck +notes +page +ontologies }
  class Reference { +label +url }
  class Ontology { +kind research|document|domain +citations }
  class RestorePlan { +restore[] per chapter }
  class RestoreTool { +run(chapter, newPageVersion, plan) }
  class Checker { +A2 cited by lecture or ontology +violations +unproven }
  Chapter "1" o-- "*" Reference
  Chapter "1" o-- "*" Ontology
  Ontology --> Reference : cites
  RestorePlan --> Reference : names
  RestoreTool --> RestorePlan : reads
  RestoreTool --> Chapter : writes new page version, old stays
  Checker --> Chapter : reads page, deck, ontologies
```

```mermaid
sequenceDiagram
  participant P as Restore plan
  participant T as Restore tool 1.0.0
  participant C as Checker 1.0.3
  P->>T: references per chapter (label, address)
  T->>T: adds those not on the page yet, new page version, old kept
  T->>C: page
  C->>C: cited = key in lecture, or address in an ontology of the chapter
  C-->>T: violations 0, uncited 0, unproven 0
```
