# Paper structure — extracted from paper_2.docx through paper_8.docx, and the paper_10 addendum

Source papers analyzed: `paper_2` ("From Almost All to All but Finitely Many"), `paper_3`
("Unconditional Bound on the Exceptional Set... Above 10^19.9"), `paper_4` ("A Conditional Proof of
the Restricted Goldbach Conjecture for Every Even Integer Beyond 10^19.9"), `paper_5` ("A
Restricted Weak Ternary Goldbach Theorem via Prime Anchoring..."), `paper_6` ("Restricted Goldbach
Sums in Arithmetic Progressions: Analytic Hierarchy, Sub-Exponential Bounds, and Riemann Zero
Detection"), `paper_7` ("Restricted Goldbach Sums over Arithmetic Progressions: Unconditional
Theory, Conditional Refinements, and Ternary and Quaternary Extensions"), `paper_8` (same title as
paper_7, "A Corrected and Unified Treatment"), and the `paper_10_addendum_FINAL` (a short
cross-validation note referencing a "host paper" and a "companion study" in the same series). All
are long (1,000–2,500+ lines as markdown/plain text) analytic-number-theory papers on restricted
Goldbach sums and their extensions. They share one structural DNA, documented below. Update this
file as more `paper_N` samples are supplied.

## Front matter (fixed order, before Section 1 — NOTHING ELSE goes here)

1. **Title** — specific, often long/descriptive; colon-separated clauses are common, e.g.
   "Restricted Goldbach Sums in Arithmetic Progressions: Analytic Hierarchy, Sub-Exponential
   Bounds, and Riemann Zero Detection" or "A Corrected and Unified Treatment, with Ternary,
   Quaternary, and Conditional Extensions."
2. **Author block**: name / affiliation / city, country / email / ORCID — see SKILL.md §2 for the
   exact fixed text (ORCID added 2026-08-10). Order of Name/University/City line varies slightly
   across source papers (sometimes University then City then Name, sometimes Name first) — either
   order is acceptable; don't treat it as a convention to enforce strictly.
3. **Abstract** — one or more blocks of flowing prose (not bullet points), stating the object of
   study (the exact formula for the restricted sum under study, e.g. $R_{a,q}(N)$ or
   $W_{a,q}(n)$), its main term, the exceptional-set definition, then typically one short paragraph
   per "level"/"part"/numbered result (I, II, III or "Main results (A)...(B)..."), ending with what
   is unconditional vs. conditional. Longer/more consolidated papers (e.g. paper_6, paper_7,
   paper_8) use a multi-paragraph abstract explicitly split "Part I (Unconditional core)... Part II
   (Structural obstructions)... Part III (...)" mirroring the paper's own Part structure.
4. **Keywords:** one line, semicolon-separated (5–15 terms seen in practice). Always placed
   immediately after the Abstract and before MSC 2020 — never after MSC.
5. **MSC 2020: MANDATORY, no exceptions.** Every paper in this series gets an MSC 2020 line,
   always placed directly after Keywords and before Section 1. This is enforced by the skill
   regardless of what any uploaded source draft does — if an uploaded/audited draft is missing it
   (confirmed case: `preprint_v2.pdf`, posted 2026-08-05, has Title/Author/Abstract/Keywords but no
   MSC 2020 anywhere in the front matter), that is a defect in that draft, not a convention to
   replicate. Add it to any new/merged paper regardless.
   - **Format:** `Primary: XXXXX (short gloss). Secondary: XXXXX, XXXXX, XXXXX.` — spelled-out
     Primary/Secondary is preferred over a bare comma list for a new paper (the bare-list form,
     e.g. `11P32, 11N13, 11M26`, appears in some older source drafts but is not the format to
     originate going forward).
   - **Code-selection routine** — pick Primary + Secondary by matching the paper's actual content
     against this table (built from the codes actually used across paper_2–paper_8); don't pad the
     list with codes the paper doesn't substantively use, and don't omit one that it does:

     | Code | Covers | Use as Primary when the paper's central object is... |
     |---|---|---|
     | `11P32` | Goldbach-type theorems | any binary/ternary/quaternary restricted-Goldbach sum — this is the Primary for essentially every paper in the series |
     | `11P55` | Applications of the circle method | circle-method dissection (major/minor arcs) is a load-bearing technique in the paper |
     | `11N13` | Primes in arithmetic progressions | restriction to a residue class mod $q$, character decomposition, Siegel–Walfisz/Bombieri–Vinogradov input |
     | `11N36` | Applications of sieve methods | a Selberg/Chen-type sieve argument appears (e.g. the restricted Chen-type theorem) |
     | `11M26` | Nonreal zeros of $\zeta(s)$/$L(s,\chi)$; Riemann/GRH-type | GRH, Density Hypothesis, or explicit zero-free-region/Siegel-zero material |
     | `11L20` | Sums over primes | exponential-sum bounds over primes ($S(\alpha)$, Vaughan's identity) are a major component |
     | `11K38` | Irregularities of distribution, discrepancy | additive-energy/Gowers-$U^2$/pseudorandomness results on the exceptional set |

     A typical paper in this series (e.g. one with a circle-method core plus a conditional GRH
     appendix) states: `Primary: 11P32 (Goldbach-type theorems). Secondary: 11P55, 11N13, 11M26.`
     — Secondary order follows the order the topics appear in the paper, not alphabetical.
6. **NO table of contents anywhere in the front matter or between it and Section 1.** This is a
   hard rule (see SKILL.md §3–4), confirmed explicitly by Anderson; none of the eight source papers
   reviewed use one.

**Strict front-matter order, always**: Title → Author block → Abstract → Keywords → MSC 2020 →
Section 1. Keywords never follows MSC; MSC is never dropped even if absent from a source draft.

## Back matter — no Funding/Data Availability/Acknowledgements/Conflicts of Interest section

Don't add one. Checked directly against preprints.org's own submission guidelines (2026-08-10):
those declarations are only listed as requirements for research involving humans or experimental
animals, not for math papers, and Anderson doesn't want a Funding statement anywhere regardless.
An earlier version of this file required these sections based on general MDPI-journal practice —
that was wrong for this use case and was reverted the same day. See SKILL.md §2b.

## Body structure

Longer/consolidated papers organize the body into explicit **Parts** (`PART I: THE UNCONDITIONAL
CORE`, `PART II: STRUCTURAL OBSTRUCTIONS`, `PART III: THE GOWERS–SPECTRAL BRIDGE`, `PART IV:
CERTIFICATES AND OPEN PROBLEMS` — seen in paper_6; similarly "Part I / Part II / Part III" prose
divisions without a formal `\part{}` in paper_2). Shorter papers skip explicit Parts and just use
plain numbered sections. The consistent shape, whichever granularity is used:

- **Introduction** (Section 1): states the problem, defines the central object(s) precisely (with
  a numbered display equation for $R_{a,q}(N)$/$W_{a,q}(n)$/etc.), a short historical-background
  paragraph citing the classical predecessors (Hardy–Littlewood, Montgomery–Vaughan, Pintz,
  Vinogradov, Helfgott for ternary), and typically:
  - a subsection stating precisely **what the paper does and does not claim** ("What this paper
    does not claim" / "What this theorem does not say" — paper_3, paper_4 all have this,
    frequently as an explicit bulleted list of non-claims: does not prove Goldbach, does not prove
    GRH, does not prove the result for every specific N, etc.);
  - a subsection on relation to companion/prior papers in the series (paper_3 §"The two input
    theorems", paper_5 §1.2 "Relation to Papers 1 and 2");
  - a "Structure of the paper"/"Organisation" paragraph or subsection near the end of the
    Introduction, listing what each following section does.
  - **In the default silent-merge mode** (see SKILL.md §7 / merge-policy.md), an explicit
    "Provenance"/"corrections inherited from earlier drafts" subsection should generally **not**
    be reproduced verbatim — that belongs in chat with Anderson, not in the delivered paper.
- **Notation and Fundamental Constants** (own section, early — Section 2 typically): defines every
  recurring symbol once: $S(\alpha)$, $S_\chi(\alpha)$, $\mathfrak S(N)$ / $S(N)$ (singular
  series), $C_2$ (twin-prime constant), $G$ (Gallagher–Goldston constant), $\varphi$, the
  major/minor arc dissection $\mathfrak M \cup \mathfrak m$, $\kappa_{\text{safe}}$, $R$ (Stechkin/
  McCurley zero-free-region constant), etc. — almost always as a single `Definition` environment
  listing the whole constant chain at once, each constant with a certified numerical enclosure
  (e.g. $C_2 \in [0.66016120, 0.66016252]$) and a one-line proof sketch of how the enclosure is
  computed (partial Euler product to some $P$, Mertens-type tail bound).
- **Unconditional core** (several sections): character decomposition (via Dirichlet-character
  orthogonality), minor-arc bound (Vaughan's identity / Hölder route), major-arc evaluation, the
  exact second-moment/diagonal constant, the resulting "almost-all" theorem(s) with an explicit
  constant $K$, sub-exponential exceptional-set bound (Stechkin/McCurley zero-free region), and
  structural rigidity of the exceptional set (gap bound, non-consecutiveness, three-term-
  progression avoidance, additive-energy/Gowers-$U^2$ decay). This is the heart of the paper and
  should be the most complete, most fully-derived part — full proofs, not sketches, wherever the
  source material allows it.
- **Structural obstructions** (own Part/section in the more developed papers, e.g. paper_2's Part
  II, paper_6's Part II): named theorems proving that certain "natural" routes to an unconditional
  finiteness result *cannot* work (e.g. "Double-Pole Convolution Obstruction," "Borel–Cantelli
  Divergence Barrier," "ETK Dimensional Explosion," "Saturation Barrier of the Circle Method" /
  GRH-equivalence). These are genuine impossibility results, stated and proved like any other
  theorem, not hedged commentary.
- **Extensions** (ternary sum $W_{a,q}(n)$, quaternary singular series, or whatever the specific
  paper's topic extends to): defined via a transfer/anchoring lemma from the binary core (e.g.
  "prime anchoring": $W_{a,q}(n) \ge (\log 3)\, R_{a,q}(n-3)$), then almost-all theorems for the
  extension, then (optionally) a fully self-contained minor-arc bound for the extension via an
  $(L^2, L^\infty, L^2)$ Hölder factorization — paper_5, paper_6 §6, paper_7 §6, paper_8 §12 all
  do this for the ternary case.
- **Conditional hierarchy** (own Part/section, clearly separated from the unconditional core, e.g.
  "PART III" or an "Appendix B" carrying that title): results under the Density Hypothesis DH(A)
  (exceptional-set exponent $\theta(A) = 1 - 2/(A+2)$, with the saddle point $\sigma^* = 1 -
  1/(A+2)$) and under GRH (pointwise bound $R_{a,q}(N) = M_{a,q}(N) + O(N^{1/2+\varepsilon})$ with
  an explicit threshold $\log N_0(q)$ derived via a Banach-contraction fixed-point iteration).
  Every conditional theorem states its hypothesis in the theorem statement itself, not just once
  at the top of the section — keep this even in silent-merge mode (hypotheses are mathematical
  content, not editorial history; see SKILL.md §7).
- **Numerical certification** (own section, typically titled "Numerical Certificates"/"Numerical
  Certification"): explicit numerical constants with a described, reproducible certification
  procedure (e.g. "truncate the Dirichlet series at $10^5$ terms on a 50-point grid, bound the tail
  via Pólya–Vinogradov"), Siegel-zero-freeness certification tables for $q \le 200$, tables of
  computed constants with their derivation method and epistemic status. A "stage-by-stage"
  numbered certification chain (Stage 1: Euler products, Stage 2: intermediate constants, Stage 3:
  minor-arc bound, Stage 4: second moment, Stage 5: Stechkin-type optimisation) recurs across
  several papers (paper_3, paper_6, paper_7) — reuse that structure when a paper has a comparable
  constant chain.
- **Open Questions** (own section, near the end): a numbered list, each a
  `**Open Question X.Y** (short name). <precise mathematical question, with enough context to be
  self-contained, plus a brief note on what would resolve it and its current status — Open /
  Feasible / etc.>`. Genuinely open — never a resolved question, never a disguised known error.
- **Conclusion** (own section, near the end — order relative to Open Questions varies: some papers
  put Conclusion last, others put Open Problems last after Conclusion; check the two most recently
  uploaded papers for the current preference). Flowing prose, no bullet list (a short bulleted
  recap of "what is proved unconditionally" / "what is conditional" is acceptable if the source
  papers use it, as several do), summarizing what the finished paper establishes. In silent-merge
  mode this must not narrate what was corrected/removed relative to prior drafts — it states only
  what the finished paper shows.
- **References**: numbered bibliography, `[1]`, `[2]`, ... cited in text as `\cite{...}` → plain
  `[N]`, never a hyperlink, never colored (see SKILL.md §4). This is standard **IEEE numeric**
  style. **Confirmed 2026-08-10 against `preprints_v3.pdf` (posted 10 Aug 2026, doi
  .../preprints202607.2077.v3), which supersedes the style seen in the earlier `preprint_v2.pdf`
  (posted 5 Aug 2026)** — v3 is the live preprints.org rendering and is authoritative; the v2
  pattern below is kept only as a record of what changed. **Do not italicize an article title; do
  not put quotes around a book title.** Four exact patterns, by source type:
  - **Journal article**: `Initial(s). Surname [and Initial(s). Surname / , Initial(s). Surname,
    ... and Initial(s). Surname], "Title of the paper," Journal Abbrev., vol. Vol[, no. X], pp.
    First–Last, Year.` — e.g. `H. L. Montgomery and R. C. Vaughan, "The exceptional set in
    Goldbach's problem," Acta Arith., vol. 27, pp. 353–370, 1975.` and `K. S. McCurley, "Explicit
    zero-free regions for Dirichlet L-functions," J. Number Theory, vol. 19, no. 1, pp. 7–32,
    1984.` The `no. X,` clause appears only when the source citation itself has one (roughly half
    do). Two authors joined by `and` with **no** comma before it. Three or more authors use the
    **Oxford/serial comma** before the final `and` — e.g. `J. Y. Liu, M. C. Liu, and T. Z. Wang,`
    — this is a v3 change from v2, which omitted that comma; use the v3 (Oxford-comma) form going
    forward.
  - **arXiv preprint**: `Initial(s). Surname, "Title of the paper," arXiv:XXXX.XXXXX, Year.` — no
    journal field, **no parentheses around the year** (a comma, not a paren, precedes it) — e.g.
    `J. Pintz, "A new explicit formula in the additive theory of primes with applications I: the
    exceptional set in Goldbach's problem," arXiv:1804.09084, 2018.` This is also a v3 change:
    v2 wrapped the year in parentheses (`arXiv:1804.09084 (2018).`); v3 doesn't — follow v3.
  - **Book**: `Initial(s). Surname [and Initial(s). Surname], *Title of the Book* [, Nth ed.]
    [, revised by ...] [, Series Name Number], Publisher, City, Year.` — title in italics, no
    quotes. Unchanged between v2 and v3 (the Davenport, *Multiplicative Number Theory* reference
    is byte-for-byte identical in both source PDFs), so this pattern is stable, not a v3-specific
    change.
  - **Self-citations** to earlier papers in the series: `I. F. Anderson, "<title>," Preprints.org,
    <year>, doi: 10.20944/preprints<code>.v<N>.` — check the current posted version on
    preprints.org before finalizing (see SKILL.md §8) since Anderson revises these.
  - **Rare/one-off**: a journal-plus-arXiv cross-reference joined with a semicolon appears once in
    the v3 list (`T. Tao, "The Erdős discrepancy problem," Discrete Anal., 2016; arXiv:1509.05363.`)
    — don't build this into the default template, but reproduce it verbatim if citing that exact
    source, or a source with a comparable dual venue.
- **Appendices** (`Appendix A`, `Appendix B`, ...) *after* references, for material that is
  conditional, secondary, superseded-but-independently-interesting, or that would otherwise
  interrupt the main narrative flow (e.g. a full conditional-hierarchy-under-GRH appendix, a
  Banach-contraction-lemma proof, full pseudocode for a certification algorithm, a Python
  verification script transcribed into the paper, or an earlier partial derivation "preserved for
  independent interest" and explicitly labelled superseded).

## Numbering convention

- Sections: `1`, `2`, `3`, ... ; subsections `1.1`, `1.2`, ...; deeper levels `1.2.1` etc. only
  when actually needed. Every section/subsection heading from `1. Introduction` onward carries its
  number — this includes every intermediate heading (`2. Notation`, `3. Uniform Minor-Arc L^4
  Bound`, `3.1. Vaughan's identity`, ..., through to `Conclusion`/`References`).
- Every environment (Definition, Lemma, Proposition, Theorem, Corollary, Remark, Open Question,
  and as-needed Hypothesis/Algorithm/Conjecture) shares **one counter per section**, so they
  interleave in the order they appear: e.g. within Section 7 you might see Theorem 7.1, Remark 7.2,
  then Section 8 restarts at Theorem 8.1, Remark 8.2, Open Question 8.3. This is the amsthm
  `\newtheorem{theorem}{Theorem}[section]` pattern with lemma/proposition/corollary/definition/
  remark/openquestion all sharing the *same* counter via `\newtheorem{lemma}[theorem]{Lemma}` etc.
  — NOT independent counters per type.
- Appendix sections use letters (`Appendix A`, `Appendix B`) and their internal numbering
  typically continues in the `A.1`, `B.2` style with the same shared-counter convention (e.g.
  `Theorem B.4`, `Definition A.1`).
- Numbered display equations follow normal LaTeX behavior: every non-starred `equation`/`align`/
  `gather`/`multline`/`eqnarray` block is numbered automatically whether or not it has a `\label`;
  see SKILL.md §3 and the pipeline contract in `latex-template.md` for why this matters for the
  downstream Word conversion.

## Theorem-type environments actually used (define all of these)

`Definition`, `Lemma`, `Proposition`, `Theorem`, `Corollary`, `Remark`, `Open Question`, and (as
needed by the specific paper) `Hypothesis`, `Conjecture`, `Algorithm`. All seven core types appear
repeatedly across the source papers; define all seven in the LaTeX preamble even if a given paper
ends up not using every type in every section.

| Environment | Use |
|---|---|
| `Definition` | Introducing new notation or objects (e.g. $R_{a,q}(N)$, the exceptional set $E_{a,q}(X)$). |
| `Lemma` | A supporting result used to prove a later Theorem/Proposition — not a headline result itself. |
| `Proposition` | A standalone result of secondary importance, or a structural/negative result (e.g. "Proposition (Effective Bombieri–Vinogradov for general moduli)", "Proposition (Failure of the trivial bound...)"). |
| `Theorem` | A headline result. |
| `Corollary` | An immediate consequence of a nearby Theorem/Proposition, usually with a short or trivial proof. |
| `Remark` | Non-load-bearing commentary, caveats, or context — never contains a claim the rest of the paper logically depends on. |
| `Open Question` (sometimes `Open Problem`) | A precisely stated unresolved question — precise enough that a reader could, in principle, resolve it and know they'd resolved it. |

**This is a vocabulary, not a fixed sequence.** Unlike IMRaD's mandatory phase order, nothing
requires a `Lemma` to always precede a `Proposition`, or a `Corollary` to immediately follow its
`Theorem`. The order in a given section is dictated by what the proof actually needs — e.g. one
section might chain five consecutive `Lemma`s before its first `Proposition` and not use a
`Corollary` until the very end; another might go straight from a `Definition` to a `Theorem` with
nothing in between, or interrupt a chain of results with a `Remark`. When drafting, choose the next
environment type by asking "what kind of claim is this, logically" (a supporting step? the headline
result? an immediate consequence? a non-load-bearing aside?), never by following a template order.
"Proof" is not its own separate link in this chain the way "Results" follows "Methods" in IMRaD —
every Lemma/Proposition/Theorem/Corollary carries its proof *inside* itself, immediately after the
statement, closed with the QED mark. Open Questions sometimes run on the shared per-section counter
and sometimes on their own separate counter — both patterns appear in the series; default to the
shared counter for consistency unless Anderson says otherwise for a given paper.

**Citations to primary sources**: when a paper states a cited theorem's exact mathematical content
precisely (e.g. quoting Johnston's lemmas verbatim in symbols), reproducing the precise mathematical
statement with exact attribution is expected, normal practice in research mathematics — this is
citing a fact/theorem, not the kind of prose quotation subject to the tight paraphrase/word-count
discipline that applies when pulling text from a live web search result.

## Proof style

- `\begin{proof}...\end{proof}` (ends with a solid black QED square `■`, never an outline/blank
  square) for anything claimed as fully proved.
- "*Proof sketch.*" is used sparingly — only when a full proof would be routine/parallel to an
  already-fully-proved earlier result, or would require reproducing a long classical argument
  available elsewhere by citation — never as a way to skip a step that is actually load-bearing and
  original.
- Numerical/empirical claims (exhaustive verification up to some bound, sampled/Monte-Carlo
  computation of a ratio, a certification algorithm run over a finite list) are stated as
  Propositions/Theorems tagged `[Comp. Verified]` with a "*Proof.*" (or "*Justification.*") that
  describes the computational method precisely (sample size, range tested, tolerance, failure
  count) and gives the resulting numbers — never a hidden black box, and never phrased so it reads
  like `[Proved]`.
- Multi-step or previously-doubted derivations are sometimes walked through explicitly step-by-step
  inside the proof ("Step 1: ... Step 2: ..."), including showing an initially-plausible-but-wrong
  approach and why it falls short before the correct derivation (paper_4 §4.2's eight-step
  derivation of $\theta(A)$ is the clearest example) — this is good practice for a genuinely subtle
  derivation, not something to reproduce mechanically in every proof.

## Tables

Plain tables (booktabs-style, no vertical rules) are used for: (a) a hierarchy of conditional
exponents under different hypotheses (method / hypothesis parameter / derived exponent), (b)
certified numerical bounds indexed by modulus or discriminant (e.g. Siegel-zero certification per
discriminant $D$), (c) convergence iterations for a fixed-point computation, (d) side-by-side
comparison of competing unconditional bounds (e.g. Theorem's bound vs. Pintz's $X^{0.72}$ bound at
several values of $X$). Always give a table's numbers a proof or a described computation
immediately above/below it — a table is never the sole justification for a claimed constant.

## Figures (when present)

Later/more empirical papers (e.g. paper_4) include figures with computationally generated plots
(symmetry verification scatter plots, error-vs-$N$ curves, fixed-point convergence traces, Siegel
certification bar charts). Each figure gets: a short "What is plotted" paragraph, a "What it shows"
paragraph describing the observed pattern and connecting it to a stated theorem, and a "Connection
to paper" paragraph naming the exact theorem/section it supports. If Anderson wants a paper with
this style of figure, ask what plotting/verification script should generate them (his own Python
scripts, embedded and described in the paper's own appendix, are the established pattern) rather
than inventing image content.
