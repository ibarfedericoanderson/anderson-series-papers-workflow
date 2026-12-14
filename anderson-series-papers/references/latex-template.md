# LaTeX skeleton

Start every new/merged paper from this skeleton. Compile with `pdflatex` (run twice, or
`latexmk -pdf`) so cross-references and the bibliography resolve. Keep everything in a single
`.tex` file unless the paper becomes very large, in which case use `\input{}` for appendices only.

```latex
\documentclass[11pt]{amsart}

\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{amsmath,amssymb,amsthm}
\usepackage{mathtools}
\usepackage{booktabs}
\usepackage{enumitem}
\usepackage[margin=1in]{geometry}

% hyperref ONLY for internal \ref{}/\eqref{} resolution -- NEVER colored,
% NEVER a table of contents. See SKILL.md section 4 "Hard formatting
% prohibitions": Anderson's downstream pipeline strips all hyperlink
% coloring anyway, and never wants a table of contents.
\usepackage{hyperref}
\hypersetup{hidelinks}
% Do NOT set colorlinks=true / citecolor=... / linkcolor=... anywhere.
% Do NOT add \tableofcontents anywhere in the document.

% --- Theorem environments: ONE shared counter per section (see
% references/paper-structure.md -- this is the "X.X" numbering Anderson uses
% throughout: Theorem 7.1, Remark 7.2, Open Question 8.3, etc.)
\theoremstyle{plain}
\newtheorem{theorem}{Theorem}[section]
\newtheorem{lemma}[theorem]{Lemma}
\newtheorem{proposition}[theorem]{Proposition}
\newtheorem{corollary}[theorem]{Corollary}
\newtheorem{conjecture}[theorem]{Conjecture}
\theoremstyle{definition}
\newtheorem{definition}[theorem]{Definition}
\newtheorem{hypothesis}[theorem]{Hypothesis}
\newtheorem{algorithmenv}[theorem]{Algorithm}
\theoremstyle{remark}
\newtheorem{remark}[theorem]{Remark}
\newtheorem{openquestion}[theorem]{Open Question}

% --- Common macros seen across Anderson's papers (extend as needed) ---
\newcommand{\vp}{\varphi}                 % Euler totient, used constantly
\DeclareMathOperator{\gcdop}{gcd}
\newcommand{\Sfrak}{\mathfrak{S}}         % singular series
\newcommand{\Mfrak}{\mathfrak{M}}         % major arcs
\newcommand{\mfrak}{\mathfrak{m}}         % minor arcs

\title{[Paper title]}
\author{Ibar Federico Anderson}
\address{Universidad Nacional de La Plata \\ La Plata, Rep\'ublica Argentina}
\email{ianderson@empleados.fba.unlp.edu.ar}
% ORCID: 0000-0002-9732-3660 -- amsart has no dedicated \orcid field, so add it as a plain
% line right after \email (either via a second \address line or just as literal text in the
% author block); the pipeline doesn't need special markup for this, it's just front-matter text.

% Order matters: Keywords always before MSC 2020 (\subjclass), matching the mandatory front-matter
% order Abstract -> Keywords -> MSC 2020 -> Section 1 (see SKILL.md sec.2, paper-structure.md).
% MSC 2020 is mandatory on every paper -- never omit \subjclass, even if a source draft lacks one.
\keywords{[keyword one]; [keyword two]; ...}
\subjclass[2020]{Primary 11P32 (Goldbach-type theorems); Secondary 11P55, 11N13, 11N36}

\begin{document}

\begin{abstract}
[One or more self-contained paragraphs -- write this LAST, after the paper is done. No bullet
points; flowing prose stating the object of study, main term, exceptional set, and a short
paragraph per part/level of result, ending with what is unconditional vs. conditional.]
\end{abstract}

\maketitle

% NO \tableofcontents HERE OR ANYWHERE. Go straight to Section 1.

\section{Introduction}
...

\section{Notation and Fundamental Constants}
...

% ... unconditional core, extensions, structural results, conditional
% hierarchy, numerical certification, as needed for the specific paper ...

\section{Open Questions}
\begin{openquestion}[Short name]
...
\end{openquestion}

\section{Conclusion}
...

% NOTE: no Funding / Data Availability / Acknowledgements / Conflicts of
% Interest block here. Checked directly against preprints.org's own
% submission guidelines (2026-08-10): those declarations are only required
% for research involving humans or experimental animals, not for math
% papers. Don't add this section unless Anderson explicitly asks for a
% specific paper -- see SKILL.md 2b.

% References: numbered bibliography, plain [N] in text via \cite{}, no
% color, no hyperlink coloring (hidelinks above already enforces this).
\begin{thebibliography}{99}
% Journal article -- title in quotes, never italics; "no. X," only if the original source had an
% issue number; vol./no./pp. all spelled out; year at the very end, not in parentheses.
% Two authors: "and" with no comma before it. Three+: Oxford/serial comma before "and".
\bibitem{key1} A. Author and B. Author, ``Title of the article,'' J. Abbrev., vol. 12, no. 3, pp. 45--67, 2020.
% arXiv preprint -- no journal field, year as a trailing comma-year (NOT in parentheses).
\bibitem{key2} C. Author, ``Title of the article,'' arXiv:2001.00000, 2020.
% Book -- title in italics, NO quotes; edition/series/publisher/city/year comma chain.
\bibitem{key3} D. Author, \emph{Title of the Book}, 2nd ed., Publisher, City, Year.
% Self-citation to an earlier paper in this series -- confirm the live posted version/DOI first.
\bibitem{key4} I. F. Anderson, ``Title of the earlier paper,'' Preprints.org, 2026, doi: 10.20944/preprints######.####.v#.
\end{thebibliography}

\appendix
\section{[Appendix title]}
...

\end{document}
```

## Compilation checklist

1. `pdflatex paper.tex` twice (theorem/section cross-references need a second pass; add a third
   pass if `hyperref` warns about it).
2. Check the log for `Undefined control sequence`, `Overfull \hbox` (fix if it visibly overflows
   the page -- long inline formulas are the usual cause; break them with `\[ ... \]` display mode
   or `align`), and `Citation ... undefined` (means a `\cite{}` key has no matching `\bibitem`).
3. Open the resulting PDF (or at least check page count / that it has the expected number of
   pages) before presenting it -- don't hand over a PDF you haven't confirmed compiled to something
   reasonable. Visually confirm there is no table of contents and no colored/underlined citation
   text anywhere.
4. Also keep the `.aux` produced by the compile -- Anderson's local post-processing step (see
   below) uses it as the ground truth for final section/theorem numbering. Deliver `.tex` + `.pdf`
   + `.aux` together.

## Downstream pipeline contract (Anderson's own local step -- for context, we do not run this)

Anderson runs a local Python pipeline (currently his **"Ibar Science Publisher v9"** script,
`papers_4.py` -- built on v8, with `fix_docx_ibar.py`-equivalent post-processing merged into the
same file) against the `.tex` + `.pdf` (+ optionally a real `.aux`) Claude delivers, to produce the
Word document he actually uploads to preprints.org. We never run this ourselves, but every `.tex`
we write should stay compatible with what it expects. Its contract, as confirmed from the actual
script:

**Style profile (new in v9) -- pick one, doesn't change what we write.** The script has two output
profiles, chosen at conversion time (`--estilo anderson|preprints` on the CLI, or a dialog in the
GUI) -- `ANDERSON` (Times New Roman, 12pt body -- the default, his own house style deduced from
`paper_1..paper_6.docx`) and `PREPRINTS_ORG` (Palatino Linotype, 10pt body, Heading 2 italic
non-bold -- copied directly from preprints.org's own official submission template, the MDPI `.dot`/
`mdpi.cls`). This is purely a Word-side formatting choice Anderson makes when running the
pipeline; **nothing changes in the `.tex` we write** for either profile -- don't try to guess which
one he'll pick or hand-tune point sizes for it.

**Source of truth for page/paper geometry.** It reads `\documentclass[...]` and
`\usepackage[...]{geometry}` directly out of the `.tex` first (this is treated as ground truth);
the PDF is only a fallback/cross-check if no `geometry` package is found, or if the PDF's
detected page size disagrees (a warning is logged, not an auto-fix). **Always include an explicit
`\usepackage[margin=1in]{geometry}` (or the paper's actual margins) in every `.tex`** so this
detection is reliable -- the skeleton above already does this; don't drop it.

**Body typography is fixed by editorial policy, not detected from the PDF.** Body text is always
forced to 12pt Times New Roman (or whatever `TAMANO_CUERPO_PT`/`FUENTE_CUERPO_DEFAULT` are
currently set to) regardless of what size LaTeX rendered at in the PDF; only the *font family* is
read from the PDF as a hint. Headings get fixed relative sizes (Title 20pt bold, Heading 1 16pt
bold, Heading 2 14pt bold non-italic, Heading 3 12pt bold italic, Heading 4 12pt italic). This
means: don't worry about exact point sizes in the `.tex` -- the script normalizes them -- but DO
make sure heading levels map correctly (`\section` -> Heading 1, `\subsection` -> Heading 2,
`\subsubsection` -> Heading 3) since the script keys off Pandoc's resulting Word heading styles.

**First-line indent** is applied to every body paragraph except the one immediately following a
heading (replicating LaTeX's default `\parindent` behavior without `indentfirst`) -- this is
inferred from paragraph-style adjacency in the generated `.docx`, not from anything in the `.tex`;
no special LaTeX markup is needed for it.

**Equation numbering** -- this is the most `.tex`-convention-sensitive part:
- Every `equation`/`align`/`gather`/`multline`/`eqnarray` block (non-starred) is numbered, whether
  or not it has a `\label{}` inside it (matching real LaTeX behavior) -- the script auto-assigns a
  synthetic internal id to unlabeled ones so the Word doc still gets a visible `(N)`.
- Bare `\[ ... \]` display math is treated as `equation*` (never numbered) UNLESS it contains a
  `\label{...}` inside it, in which case the script numbers it too. **Practical rule: use
  `\begin{equation}`/`align`/etc. for anything you want numbered; reserve `\[ \]` for genuinely
  throwaway unnumbered lines.**
- ANY `\label{...}` found inside a numbered display block counts (not just labels prefixed
  `eq:`) -- so label equations descriptively (`\label{eq:main-term}`, `\label{thm:key-bound}` used
  inside a display, etc.) without worrying about a required naming convention.
- `\notag`/`\nonumber` on a line inside `align`/`gather` correctly excludes just that line from
  numbering, as in real LaTeX -- use it normally for intermediate unnumbered steps inside a
  multi-line derivation.
- `\eqref{...}` is cross-checked against the bibliography of `\label`s found and flagged in an
  audit report if unresolved -- keep `\label`/`\eqref` pairs consistent (every `\eqref` needs a
  real matching `\label` somewhere in a numbered display) so this check passes cleanly.

**Citations.** If a `references.bib` file is present alongside the `.tex`, the script uses real
`--citeproc`/BibTeX processing. Otherwise it parses `\bibitem{key}` occurrences to build a
citation map and rewrites every `\cite{key}` (and `\citep`/`\citet`/`\citealt`/`\citeauthor`/
`\citeyear` variants) to plain `[N]` IEEE-style numbers matching bibliography order -- **never a
hyperlink, never colored**, which is exactly what SKILL.md section 4 requires at the `.tex` level
too. A later post-processing pass additionally strips ALL remaining hyperlinks (including any
cross-reference hyperlinks Pandoc/`hyperref` might have produced) and their blue coloring from the
final Word document -- so even if `hyperref` resolves internal `\ref`s via colored links in the
intermediate PDF, the delivered Word file will end up with plain black text regardless.
Matching this at the `.tex` level (via `\hypersetup{hidelinks}`, never `colorlinks=true`) is still
correct practice since it avoids a misleading colored intermediate PDF.

**Bibliography list formatting (changed in v9 -- AMS/preprints.org style).** In-text citations are
still `[N]` as above and this doesn't change. But each `\bibitem{key}` entry in the final Word
reference list is now rendered as **`N. Author, ...`, with no brackets around the number**, and the
script forces a paragraph break before every entry (the plain `.tex` source has no blank lines
between consecutive `\bibitem`s, which used to make Pandoc run all references into one solid
paragraph -- v9 fixes this downstream, so nothing needs to change in how we write
`\begin{thebibliography}` in the `.tex`, just be aware the delivered Word references list will
*not* look like `[1] ... [2] ...`, it will look like `1. ... ` / `2. ...` each on its own line, to
match preprints.org's own reference style).

**Theorem/section numbering.** The script parses `\newtheorem{...}[...]{...}` declarations in the
preamble to reconstruct which environments share a counter and whether that counter resets per
section (`\newtheorem{theorem}{Theorem}[section]`), then simulates that shared-counter numbering
against the body text to correct whatever Pandoc's own (word-processor-native, per-environment-
type) numbering produced. **This is exactly why the skeleton above's `\newtheorem` block --
`theorem` as the root counter reset per section, everything else sharing it via
`[theorem]` -- must be used precisely as shown; deviating from this pattern (e.g. giving Lemma
its own independent counter) will make the downstream renumbering wrong.** A companion pass, when
a real `.aux` from compiling the `.tex` is supplied, uses `\newlabel{...}` entries in it as the
authoritative numbering source (most reliable route) -- another reason to always deliver the
`.aux` alongside `.tex`/`.pdf`.

**Tables.** Gets a uniform font/size, bold centered header row, thin uniform borders, and
proportional column widths (empty columns are dropped) applied automatically -- no special LaTeX
table markup is required beyond a normal `tabular`/`booktabs` table; don't hand-tune column widths
in LaTeX expecting them to survive, the script recomputes them from cell content length.

**Math font.** Cambria Math is force-applied to every OOXML math run in the final Word file --
nothing to do on the `.tex` side for this.

**QED symbol.** Whatever square glyph Pandoc emits for `\begin{proof}...\end{proof}` is normalized
to a solid black square `■` in the final Word file -- always use a real `proof` environment (never
hand-write "Proof." as plain bold text) so this normalization applies and so the script's
Proof-count vs. QED-count cross-check in its audit report passes.

**Keywords/MSC labels.** The script force-bolds several label prefixes even if the `.tex` didn't
wrap them in `\textbf{}` -- among them `Keywords:`, `MSC 2020:`, and (unused in this skill, see
SKILL.md 2b) `Funding:`/`Data Availability Statement:`/`Acknowledgements:`. Wrapping
`\textbf{Keywords:}` explicitly in the `.tex` is still good practice and avoids relying on the
fallback.

**What the script explicitly enforces that we must already be doing upstream:** no table of
contents (it has no TOC-removal step because none of Anderson's own `.tex` sources ever produce
one -- don't be the first), and no colored/hyperlinked bibliography (enforced both by our
`\hypersetup{hidelinks}` and by the script's own hyperlink-stripping pass as a second line of
defense).

If Anderson supplies a new/updated version of this script, re-read it and update this section --
extract the *contract* (what conventions it depends on, what it now enforces or stops enforcing),
not just a note that a new version exists.

(Updated 2026-08-10 from `papers_4.py` = Ibar Science Publisher v9. Confirmed via real `grep`/code
reading, not just its changelog comment -- v9's own header documents that v7's changelog made
several claims about v6 that weren't actually true in the code; the two items above, style
profiles and AMS-style references, are verified present in v9's actual source.)
