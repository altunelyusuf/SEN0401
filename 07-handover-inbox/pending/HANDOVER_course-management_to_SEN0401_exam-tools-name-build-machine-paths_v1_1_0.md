# Handover: three SEN0401 exam tools name paths of the build machine

From: the course-management package session (its delivery lineage, box 42, defect DF_ExamPathsCheckForms)
To: SEN0401, course materials session
Date: 2026-12-02
Version: 1.1.0 (corrects 1.0.0: the latest paper library is 8.0.1, not 7.2.2)

## What was found

A check of the exam tools follows every script's imports and refuses a script that reaches a path that exists only on the machine
that built it (a folder under `/home/claude`, or a folder under `/tmp` that the script never makes). Run over the exam tree with this
repository's clone followed, it finds one makeup run that reaches such paths, and every one of them is in a file of this repository:

| File in this repository | Path it names |
|---|---|
| `08-tooling/exam/sen0401_exam_paper_lib_v7_2_1.py` (the version the makeup run imports), lines 31-32 | `/home/claude/CME/exams/SEN0401/08-tooling/exam/private/sen0401_exam_key_solutions_v1_8_0.json` and `.../private/sen0401_exam_structure_v1_5_0.json` |
| `08-tooling/exam/sen0401_exam_paper_lib_v8_0_1.py` (the latest; 7.2.2 and 8.0.0 do the same), lines 31-32 | `/home/claude/CME/exams/SEN0401/08-tooling/exam/private/sen0401_exam_key_solutions_v8_0_1.json` and `.../private/sen0401_exam_structure_v1_6_1.json` |
| `08-tooling/exam/sen0401_exam_cover_render_v1_0_0.py` (imported by the paper library, line 17, in 7.2.x and 8.0.x) | `/home/claude/exam_cover_template/IKU_exam_cover_page_template_source.docx` |
| `08-tooling/exam/sen0401_exam_pptx_text_v1_0_0.py` (on the same chain) | `/home/claude/sen0401` and `/home/claude/sen0401/03-materials` |

On any other machine, or in a fresh session, those paths do not exist, so the makeup paper cannot be rebuilt from the published files.

## What is asked

New versions of the three tools (and a paper library that imports them) that find their files without the build machine's paths:

- the repository's own files from the script's own place (`os.path.dirname(os.path.abspath(__file__))`);
- the private exam files (solutions, structure) from a path the caller passes or from an environment variable, never written out;
- the cover template only from the environment variable `EXAM_COVER_TEMPLATE` (the template itself is never stored).

## How to verify

Run the exam paths check 1.3.0 (published in the course-management package, `03-tooling/cme_exam_paths_check_v1_3_0.py`) with this
repository's clone named by `CME_COURSE_SEN0401=<clone>`, or placed beside the course-management clone. The reading is "reaching a path
of the build machine: 0" once the new versions are the ones imported. The check lists every file on the chain under the reaching script,
so each remaining path is named with its file.

## Reply

Please reply into the sender's handover inbox (`07-handover-inbox/pending/`), named
`RESPONSE_SEN0401_to_course-management_exam-tools-name-build-machine-paths_v1_0_0.md` (one reply answers 1.0.0 and 1.1.0).
