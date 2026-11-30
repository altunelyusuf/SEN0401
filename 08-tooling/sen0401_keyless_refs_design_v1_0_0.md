# Keyless references: design (box 16, story ST_Rulings_A2_Keyless)

Ruling: a reference stays only when the lecture cites it. A keyless reference has no BIP, RFC, BOLT or SLIP number, Core source file or book title, so the checker cannot decide it alone.

```mermaid
classDiagram
  class Chapter { +deck +notes +links +page }
  class Reference { +label +url +cited }
  class Decision { +remove[] +keep[] }
  class RemovalTool { +run(chapter, newPageVersion, decision) }
  class Checker { +violations +unproven }
  Chapter "1" o-- "*" Reference
  Decision --> Reference : names
  RemovalTool --> Decision : reads
  RemovalTool --> Chapter : writes new page version
  Checker --> Chapter : reads
```

```mermaid
sequenceDiagram
  participant S as Scan
  participant D as Decision file
  participant T as Removal tool
  participant C as Independent checker
  S->>S: keyless reference, link or title in deck text, notes or links?
  S->>D: no -> remove; slug of the link named in the lecture -> keep
  D->>T: labels per chapter
  T->>T: new page version, old version stays
  T->>C: page
  C-->>T: violations and unproven counts
```
