# Course requirements (summary)

> Summary of the official guide `12.3Mini-Project简介.pdf` that this paper follows.
> The original slide deck is **not** redistributed here.
> Note: the original guide asks for 6 pages; the instructor has since **removed the
> page limit** (2026-12): the paper may be longer or shorter.

## Hard requirements

- Individual or two-person team, with a clear division of work.
- **English** throughout.
- **IEEE double-column** format.
- Page count: **no limit** (instructor, 2026-12); the guide's six-page suggestion no longer applies.
- Deadline: one week after the last lecture and lab.
- Quality target: submission-ready for an IEEE conference/journal.
- Weight: **50% of the course grade**.

## Grading rubric (five dimensions)

| Dimension | Where | What to check |
|---|---|---|
| Literature survey | Related Work + References | **15–25** high-quality references, organised by theme |
| Academic writing | Abstract / Intro / Method / Results | concise, quantitative, logically closed |
| Presentation & figures | figures, tables | every figure self-explanatory, clear caption |
| Organization | section structure | IEEE skeleton, sensible page budget |
| Technical content | Method / Experiment / Ablation | baseline, metrics, reproducibility details |

## Suggested 6-page structure

| Part | Content | ~pages |
|---|---|---|
| Title / Abstract / Keywords | problem, method, key result | 0.4 |
| I. Introduction | background, gap, approach, contributions | 0.8 |
| II. Related Work | thematic survey, gap | 0.7 |
| III. Method | system model, algorithm, formulas | 1.2 |
| IV. Experimental Design | data, baseline, metrics, implementation | 0.7 |
| V. Results and Discussion | main results, ablation, limitations | 1.2 |
| VI. Conclusion | conclusions and future work | 0.3 |
| References / Figures | IEEE references, figures/tables | 0.7–1 |

## Figures, tables, citations

- Figure/table **captions must be self-explanatory** (understandable without the text).
- Tables: **three-line (booktabs)** style.
- Figures: **vector** output (e.g. matplotlib → PDF).
- Result plots: include error bars and statistics where applicable.
- Citations: **bracketed numbers `[1]` in order of appearance**.
- IEEE reference format: initials + surname, multiple authors with commas/`and`,
  title, venue (journal/conference), volume(issue), pages, year, DOI.

## Plagiarism thresholds

`<5%` A · `<10%` B · `<20%` C · `<30%` Pass · `≥30%` unacceptable.

## Pre-submission checklist (from the guide)

- [ ] page count: no limit; check only that the layout has no overflow
- [ ] IEEE double-column template
- [ ] English throughout
- [ ] figures/tables clear, captions self-explanatory
- [ ] citations in standard IEEE format
- [ ] fair baselines
- [ ] contributions and conclusions correspond one-to-one
- [ ] results reproducible, with environment details
- [ ] similarity within the red line
- [ ] file naming per instructions, submitted on time

## Team split (guide suggestion)

One person on method/experiments, one on literature/figures/writing; both must
understand the whole work. Keep all changes in Git / Overleaf so they are traceable.
