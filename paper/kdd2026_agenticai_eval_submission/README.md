# KDD 2026 Agentic AI Evaluation Workshop Submission Folder

This folder is a working submission branch derived from:

- Source paper: [../main.tex](../main.tex)
- Source bibliography: [../ref.bib](../ref.bib)

Copied into this folder:

- `main.tex`
- `ref.bib`
- `acmart.cls`
- `ACM-Reference-Format.bst`
- `acmart.dtx`
- `acmart.ins`

Current status:

- `main.tex` has been converted from the parent IEEE manuscript into an anonymous ACM review draft.
- The local TeX environment did not include `acmart`, so the ACM class files were vendored into this folder for reproducible local builds.
- A local build now succeeds and produces `main.pdf`.
- The current compiled PDF is 9 pages total; verify the workshop's body-page interpretation before final submission.

Primary target:

- Workshop: KDD Workshop on Evaluation and Trustworthiness of Agentic AI 2026
- Submission page: <https://kdd-eval-workshop.github.io/agenticai-evaluation-kdd2026/>

Recommended next steps:

1. Re-check anonymity for any self-identifying content beyond the title block and data-availability text.
2. Confirm whether the workshop expects ACM CCS concepts even for workshop submissions.
3. Confirm whether the 9-page limit applies to body pages only or to the full PDF excluding references.
4. Move any overflow material into a supplement if a stricter interpretation is required.
5. Rebuild and check the final PDF on the exact submission system before upload.
