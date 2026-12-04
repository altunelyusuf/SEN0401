# Chapter pages that read the same in any viewer (box 19, story ST_PageEncoding)

Defect: the explorer tree of a chapter page showed its arrow and folder icon as letter sequences in a viewer that overrides the declared UTF-8 (reproduced by serving a page with a Windows-1252 header). Cause: the page scripts held about 500 raw non-ASCII characters and the page relied on the declared encoding; the existing charset control checked only the declaration and the first 1024 bytes. Standard: a chapter page file holds no byte above 127 (markup as character references, scripts and JSON as \uXXXX, styles as CSS escapes). A tool that writes a page ends with `to_ascii`; the page charset check 1.1.0 and checker control A6 refuse any page that does not.

```mermaid
classDiagram
  class ChapterPage { +file +no byte above 127 }
  class PageAscii { +to_ascii(text) +run(chapter) new patch version }
  class PageCharsetCheck { +tag in 1024 bytes +decodes as UTF-8 +no byte above 127 }
  class Checker { +A1..A5 +A6 charset +page health }
  class EncodingProof { +old as UTF-8 equals new as UTF-8 and as Windows-1252 +old as Windows-1252 shows the fault }
  PageAscii --> ChapterPage : writes new version, old kept
  Checker --> PageCharsetCheck : runs for A6
  Checker --> ChapterPage : reads
  EncodingProof --> ChapterPage : renders in a browser
```

```mermaid
sequenceDiagram
  participant W as Page-writing tool
  participant A as PageAscii 1.0.0
  participant K as Charset check 1.1.0
  participant P as Encoding proof 1.0.0
  W->>A: page text
  A-->>W: text with no byte above 127
  W->>K: page file
  K-->>W: refused when a byte is above 127
  K->>P: converted page against the old page
  P-->>K: same text, attributes and markup after 20 views; the old page garbles under the wrong set
```
