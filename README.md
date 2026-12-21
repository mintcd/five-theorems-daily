# Five Theorems of the Day

A cumulative book on the mathematics of average-case analysis of algorithms.

[Read the book](https://mintcd.github.io/ftd/) · [Chapter sources](lessons/) · [PreTeXt](https://pretextbook.org/)

Each lesson develops five results. Each result includes a statement, the idea behind the proof, a proof, an application, a limitation and an unanswered check. The chapters keep the original sequence so references such as Check 3.2 remain useful.

## Editorial note

Chapters 1–33 cover the lessons given from 18 November through 20 December 2026. This edited study edition draws on the available lesson text, excerpts and detailed course records. Where the original prose was unavailable, proofs and examples have been reconstructed. Check wording may differ from the original. No learner submissions or assessment notes are included.

## Reading paths

- Start with Chapters 1–6 for convergence, compactness, counting, conditioning and concentration.
- Read Chapters 7–12 for generating functions, linear probing and drift.
- Read Chapters 13–16 for Markov chains, branch prediction and caching.
- Read Chapters 17–22 for stopping, martingales, regeneration and long-run averages.
- Read Chapters 23–27 for weak convergence and Gaussian fluctuations.
- Read Chapters 28–33 for bounded scans, restart models, state reduction and robustness.

For one short session, read a statement and proof idea, try the proof on paper, and then compare it with the proof in the book. Each check can be attempted separately.

Use **Search Book** in the PreTeXt toolbar to search across chapters. On the study index, enter a section number or a phrase from a title, proof, example or check. The index accepts “Galton–Watson”, “Galton-Watson” and “Galton Watson” for the same name.

## Build locally

Use Python 3.12 in a virtual environment. From the project root, run

```sh
python -m pip install -r requirements.txt
python build.py
python -m pretext validate --engine salve
python -m http.server 8080 --directory output/web
```

Open [the study index](http://localhost:8080/). The web edition uses PreTeXt's CDN and MathJax for typesetting. The study index works independently of these services. The last chapter and checkpoint are stored only in the reader's browser.

The editable sources live in [lessons](lessons/). Running `python build.py --source-only` creates the full PreTeXt XML in `source/main.ptx` with the Python standard library alone. A full build also creates the website under `output/web/`. Changes to these generated directories are overwritten on rebuild.

## Add a chapter

Use the next consecutive number, padded to at least two digits. Chapter 1 is dated 18 November 2026 and each subsequent chapter advances one day. Keep filenames and existing chapter numbers stable. The [first chapter](lessons/01.md) illustrates the supported Markdown subset.

1. Begin with a single `#` title and a short introduction.
2. Write exactly five `##` result titles in plain text. Use en dashes for paired names and ranges, as in Galton–Watson and 1–3. Under each title, start paragraphs with `**Statement.**`, `**Idea.**`, `**Proof.**`, `**Example.**`, `**Limit.**` and `**Check.**` in order. Separate paragraphs with blank lines.
3. Use dollar delimiters for inline mathematics and double dollar delimiters for displays. Finish with `## References` and linked primary sources, giving precise locations when possible.
4. Keep checks open. Use original mathematical prose and omit learner submissions, private notes and assessment history.
5. Run the build and follow the validation results. The index, dates, result links and exercise links are generated from the sources. A reference such as Check 1.2 has a stable [direct link](https://mintcd.github.io/ftd/lesson-01.html#check-1-2).

## Publication

The daily lesson is authored here. GitHub Actions checks the book and produces the XML and web edition as a build artifact. To publish a verified version, update `ftd-revision.txt` on the main branch of [the Pages repository](https://github.com/mintcd/mintcd.github.io) to the full commit SHA from this repository. The website build uses that specific revision to generate the book under `/ftd/`. Reverting the revision file restores an earlier edition on the next successful build.
