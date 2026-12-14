---
name: anderson-series-papers
description: Use whenever Ibar Federico Anderson asks to write, draft, improve, merge, extend, correct, or restructure a math paper in his Anderson Series (number theory: Goldbach-type problems, circle method, L-functions, sieve theory, or similar) -- auditing uploaded drafts, merging them, fixing earlier errors, or drafting a new .tex paper. Also use when a target is open, stuck, or incomplete (an Open Question, a gap in a theorem) -- Anderson wants active iteration (propose, search literature, attempt, verify externally, loop), not passive waiting; see the Research Loop. Always trigger before any math paper deliverable -- output rules (.tex+.pdf, never .docx, no table of contents, no colored citations) are mandatory. Trigger on uploaded paper_N drafts, write paper N, mejorar/fusionar papers, generar el paper en LaTeX, audit drafts, consolidate results, prepare for preprints.org, seguir iterando, or esto quedo abierto resolvelo. Also update references on new paper_N samples or pipeline script versions.
---

# Anderson Series Papers

A skill for co-authoring papers in Ibar Federico Anderson's ongoing personal research programme
(currently: restricted Goldbach sums and related additive/analytic number theory, but written
generally — the same conventions apply if he later moves to a different mathematical problem).
Anderson is the domain expert and final approver of every mathematical claim; Claude's role is
auditor, drafter, and error-catcher, never an unchecked source of new "results."

Read `references/paper-structure.md` before drafting any paper — the full section/theorem-
numbering template extracted from `paper_2.docx` through `paper_8.docx` and the `paper_10`
addendum. Read `references/merge-policy.md` before merging/improving multiple source drafts into
one. Read `references/latex-template.md` for the actual LaTeX skeleton and, critically, the
**contract of Anderson's tex→docx Python pipeline** (what it parses, what it expects, what it
strips) — the `.tex` you write must stay compatible with that script. Read
**`references/research-loop.md`** whenever a target is open, stuck, or incomplete — an Open
Question, a theorem with a gap, a conjecture with no known route — Anderson wants Claude to
actively iterate on these (propose → survey the literature → attempt → verify externally → branch
on the result → repeat), not wait to be told the next step each time.

## 1. The workflow (read this first — it is the whole point of the skill)

1. Anderson uploads prior papers in the series as **source material / insumo** — `.docx` and/or
   `.pdf`, sometimes a `.tex`, sometimes his Python conversion script itself, sometimes a
   `verified_ledger.md` from a previous session (see `references/merge-policy.md`, "The Verified
   Ledger"). None of these are the target output format; they are raw material for the next paper
   and for keeping this skill's reference files current. If no ledger is uploaded, start a new one
   and say so.
2. Claude reads all of them and identifies: what is solid and reusable as a "black box" import,
   what is contradictory between drafts, what was already flagged as an error/retraction, and what
   open questions remain. See `references/paper-structure.md` and `references/merge-policy.md`.
3. Claude and Anderson discuss, in chat, what the new paper should add — a correction, an
   extension, a numerical verification, a synthesis of several drafts into one authoritative
   version. Claude proposes text (definitions, theorem statements, proofs, tables); Anderson
   approves, corrects, or rejects each piece. Before proposing any new definition, theorem, proof
   step, or numeric constant, run it through the **Propose–Branch–Verify Loop**
   (`references/merge-policy.md`) — do not silently take a proposed claim as true, and never let
   Claude's own re-reading of its own reasoning be the only check. If anything is genuinely
   ambiguous (which prior draft is authoritative, what the new paper's scope should be, whether a
   result is strong enough to state unconditionally), ask.
4. Once approved, Claude writes the full `.tex` source and compiles it to `.pdf` (see §5).
5. **Deliverable is always `.tex` + `.pdf`. Never `.docx`, even though the input material may be
   `.docx`.** Anderson runs his own local Python pipeline (§6) against the `.tex`/`.pdf` pair —
   optionally together with a real `pdflatex`-produced `.aux` file — to generate the Word version
   he actually submits to preprints.org. That conversion step is his, not ours; do not attempt to
   replicate it or hand over a `.docx` "to save him the step."
6. Whatever Anderson posts to preprints.org from that Word file becomes, in turn, input material
   for the *next* round of this same loop — this chat, this skill, and Anderson's uploads are a
   continuous co-authoring loop, not one-off requests.

## 2. Author / front-matter block (fixed — do not ask, do not invent)

Unless Anderson says a paper has a co-author or a different venue, always use, verbatim:

```
Ibar Federico Anderson
Universidad Nacional de La Plata
La Plata, República Argentina
ianderson@empleados.fba.unlp.edu.ar
ORCID: 0000-0002-9732-3660
```

followed by, **in this exact order and never reordered**: `Abstract` (write it last) → `Keywords:`
(semicolon-separated, 5–10 terms) → `MSC 2020:` (Primary 11P32 — Goldbach-type theorems — plus
whichever of 11P55, 11N13, 11N36, 11M26, 11L20, 11K38, or others actually match the paper's
content; don't pad the list — see the code-selection table in `references/paper-structure.md` §
"Front matter"). **MSC 2020 is mandatory on every paper this skill produces, with no exception.**
Include it even if the paper being audited/merged/continued is itself missing one — a source draft
omitting MSC 2020 is a defect to fix, not a precedent to follow (confirmed case: both the posted
`preprint_v2.pdf`, 2026-08-05, and `preprints_v3.pdf`, 2026-08-10 — same paper, next version — have
no MSC 2020 anywhere in the front matter; do not reproduce that gap in any new output). This is
almost certainly preprints.org's own PDF template not rendering an MSC line at all (it recurs
identically across two versions of the same paper), not evidence the convention changed. This
matches the front matter of every paper in the series so far. Papers are always in **English**.
(ORCID confirmed 2026-08-10 against Anderson's own Google Scholar/Academia.edu/ResearchGate
profiles, which all list the same `@empleados.fba.unlp.edu.ar` email — added below the email line
per Anderson's request; MDPI/preprints.org supports but does not require an ORCID.)

## 2b. Back-matter statements — NOT required, don't add them

Earlier versions of this skill (2026-08-10, briefly) required a Funding / Data Availability /
Conflicts of Interest block before References, based on general MDPI-journal practice. That was
wrong for this use case and has been reverted the same day after checking preprints.org's actual
submission guidelines directly: those declarations (ethical approval, informed consent, conflicts
of interest, funding) are only listed as requirements for *"research conducted on humans or
experimental animals."* None of Anderson's papers involve that, and preprints.org (the preprint
server itself, as opposed to a specific MDPI journal down the line) does not require any of these
sections for a pure math submission. **Do not add a Funding, Data Availability, Acknowledgements,
or Conflicts of Interest section to any paper unless Anderson explicitly asks for one on a given
paper** (e.g. if he later submits a specific paper to an MDPI journal that has its own stricter
house requirements — that's a decision to make per-paper, not a standing rule).

## 3. Paper format: standard AMS-style mathematics paper, not IMRaD

This is a chain of Theorem/Lemma/Proposition/Corollary/Definition/Remark/Open Question, each with
a full proof or clearly-flagged proof sketch — not an empirical IMRaD paper
(Introduction/Methods/Results/Discussion). Concretely:

- Title + author block + **Abstract** + **Keywords** + **MSC 2020** — in that exact order, always,
  before the Introduction. MSC 2020 is mandatory (see §2); it is the last thing before Section 1.
- **No table of contents, ever.** Do not insert `\tableofcontents`, a manual "Contents" list, or
  any index-like block of section links between the front matter (Abstract/Keywords/MSC) and
  Section 1. None of Anderson's own papers use one, and he has explicitly said never to add one.
- Numbered sections `1`, `2`, `3`, ... with numbered subsections `1.1`, `1.2`, ..., deeper levels
  `1.2.1`, `1.2.2`, ... only when actually needed — never invent an empty subsection level just to
  go deeper. Every heading from `1. Introduction` through the final numbered section (typically
  `Conclusion` or `References`) carries its number.
- Every `Definition`/`Lemma`/`Proposition`/`Theorem`/`Corollary`/`Remark`/`Open Question` (and any
  further environment the specific paper needs — `Hypothesis`, `Algorithm`, `Conjecture` have all
  appeared in the series) is numbered **inside its section**, sharing **one counter per section**,
  interleaved in document order — e.g. `Definition 3.1`, `Lemma 3.2`, `Theorem 3.3`, `Remark 3.4` —
  never separate counters per environment type. Same pattern continues into appendices with letters:
  `Theorem B.4`, `Definition A.1`. This is the `\newtheorem{theorem}{Theorem}[section]` +
  `\newtheorem{lemma}[theorem]{Lemma}` (etc., all sharing the `theorem` counter) amsthm pattern —
  see `references/latex-template.md` for the exact preamble.
- Equations that are referenced later, or that state a nontrivial identity, get a real
  `\begin{equation}...\end{equation}` (or `align`/`gather`/`multline` for multi-line derivations)
  with a `\label{}` — Anderson's numbering convention numbers *every* non-starred display equation
  automatically (LaTeX's normal behavior), whether or not it carries a `\label`, so don't reach for
  `equation*`/`\[ \]` out of a mistaken belief that a `\label` is required for numbering — only use
  the unnumbered `\[ \]` form for genuinely throwaway/intermediate lines that will never be
  cross-referenced. Equations must look and read like professional analytic-number-theory
  typesetting: proper `\left(`/`\right)`, `\displaystyle` where warranted, aligned multi-step
  derivations in `align`, no ad hoc plain-text formulas.
- End with `Open Questions` (own section, near the end — numbered, one per environment, genuinely
  open, with a precise checkable statement of what would resolve it) and a `Conclusion` section (a
  few paragraphs of flowing prose, no bullet list, summarizing what the finished paper establishes)
  — check the two most recent source papers for which of these two comes first, since it has varied.
- `References` — numbered bibliography, `[1]`, `[2]`, ... cited in text as `\cite{...}` rendered as
  plain `[N]` (multiple citations comma-separated with no space, e.g. `[5,8]`; never a range dash
  unless the source paper itself used one). **Never make these hyperlinks and never color them** —
  see §4. **The bibliography entry style is fixed, verbatim, to standard IEEE numeric style —
  confirmed 2026-08-10 against `preprints_v3.pdf`'s own 21-entry reference list (doi
  .../preprints202607.2077.v3, posted 10 Aug 2026), which supersedes the pattern seen in the
  earlier `preprint_v2.pdf` (posted 5 Aug 2026) — reproduce the v3 pattern below precisely:**
  ```
  N.  Initial(s). Surname[, Initial(s). Surname[, and Initial(s). Surname]], "Title of the
      article, in sentence case, inside double quotes," Journal Abbreviation, vol. Volume[, no.
      Issue], pp. first page–last page, Year.
  ```
  Matching this exactly means, in particular:
  - Authors as `Initial(s). Surname`, comma-separated. **Two authors**: joined by `and` with no
    comma before it — `A. Akbary and K. Hambrook,`. **Three or more authors**: comma-separated
    with an **Oxford/serial comma before the final `and`** — `J. Y. Liu, M. C. Liu, and T. Z.
    Wang,` (this is a v3 change from v2, which omitted that comma; follow v3).
  - The article/paper title in sentence case (only the first word and proper nouns capitalized),
    inside curly double quotes, ending with a comma **inside** the closing quote — never
    italicized:
    `"A variant of the Bombieri–Vinogradov theorem with explicit constants and applications,"`.
  - The journal name abbreviated (`Math. Comp.`, `Acta Arith.`, `Invent. Math.`, `Sci. China Ser. A`,
    `J. Number Theory`, etc.), followed by a comma, then `vol. N`, then (only if the source gives
    an issue number) `, no. N`, then `, pp. first–last, Year.` — spelled-out `vol.`/`no.`/`pp.`
    labels and the year at the very end, **not** in parentheses:
    `Acta Arith., vol. 27, pp. 353–370, 1975.` / `J. Number Theory, vol. 19, no. 1, pp. 7–32, 1984.`
    (This replaces the earlier v2 pattern `Journal Vol (Year), no. X, pages.`, which had no
    `vol./pp.` labels and put the year in parentheses right after the volume — don't use that
    shape anymore.)
  - Page range with an en dash, no spaces: `353–370`.
  - Books cited as `Author, *Title, in italics*, edition/series info, Publisher, City, Year.`
    (e.g. `H. Davenport, *Multiplicative Number Theory*, 3rd ed., revised by H. L. Montgomery,
    Graduate Texts in Mathematics 74, Springer-Verlag, New York, 2000.`), monograph chapters and
    conference proceedings follow the same punctuation pattern adapted analogously. This pattern
    is unchanged between v2 and v3 (the Davenport reference is byte-for-byte identical in both
    source PDFs) — it was never in the `vol./pp.` shape to begin with.
  - arXiv preprints as `Author, "Title," arXiv:XXXX.XXXXXvN, Year.` — **no parentheses around the
    year** (a comma precedes it, not an opening paren) — e.g. `J. Pintz, "A new explicit formula
    in the additive theory of primes with applications I: the exceptional set in Goldbach's
    problem," arXiv:1804.09084, 2018.` This is also a v3 change: v2 wrapped the year in
    parentheses (`arXiv:1804.09084 (2018).`); v3 doesn't. Include the version suffix (`v2`, `v3`,
    ...) whenever the source specifies one.
  - Own-series self-citations (`preprints.org` entries) as
    `Author, "Title," Preprints.org, Year, doi: 10.20944/preprintsYYYYMM.NNNN.vN.` — always
    include the DOI and version suffix.
  This is a hard formatting requirement, not a stylistic default: even when merging drafts whose
  own reference lists drifted into a different citation style (including drafts from this series
  written before 2026-08-10, which will show the superseded v2 pattern), normalize every entry in
  the final `References` section to the v3 pattern above before delivering the paper.
- `Appendices` (`Appendix A`, `Appendix B`, ...) after references, for conditional/secondary/
  superseded-but-independently-interesting material, or content that would interrupt the main
  narrative (a full GRH-conditional hierarchy, reproducible source code, an earlier partial
  derivation kept "for independent interest").

Full section-by-section shape, the theorem-environment list, proof-style conventions, and table
conventions are in `references/paper-structure.md`; the ready-to-use LaTeX skeleton is in
`references/latex-template.md`.

## 4. Hard formatting prohibitions (violate these and the deliverable is wrong)

- **Never a `\tableofcontents` or manual contents list.** See §3.
- **Never colored or hyperlinked citations/bibliography.** `\cite{}` must render as plain black
  `[N]` text with no link, no `citecolor`, no `colorlinks=true`. If `hyperref` is loaded at all
  (needed only for internal `\ref{}`/`\eqref{}` cross-references to resolve), use
  `\hypersetup{hidelinks}` (or omit color options entirely) — never blue/colored citation or
  cross-reference text. This matches Anderson's downstream pipeline, which explicitly strips all
  hyperlinks and their coloring from cross-references in the final Word document (see
  `references/latex-template.md`, "Downstream pipeline contract") — matching it at the `.tex`
  level avoids a visible flash of blue linked text in the intermediate PDF too.
- **Never deliver `.docx`/Word as this skill's output**, regardless of what format the input
  material came in. See §1 and §5.
- **Never compress or summarize correct mathematics to save space.** Full derivations, full
  hypotheses, explicit constants — see `references/merge-policy.md`.
- **Never silently narrate the editorial/correction history inside the paper** (unless Anderson
  explicitly asks for the transparent mode — see §7) — see `references/merge-policy.md`.

## 5. Downstream pipeline (LaTeX → PDF, this skill's job ends here)

1. Write the paper as a single self-contained `.tex` file (see `references/latex-template.md`).
2. Compile with `pdflatex` (run twice, or `latexmk -pdf`, so section/theorem cross-references and
   the bibliography resolve) to produce the matching `.pdf` and `.aux`. Fix compile errors until it
   builds cleanly — never hand over a `.tex` that doesn't compile. Check the log for `Undefined
   control sequence`, `Overfull \hbox` (fix if it visibly overflows), and `Citation ... undefined`.
3. Copy the `.tex`, `.pdf`, and `.aux` to `/mnt/user-data/outputs/` and present them with
   `present_files` (PDF first). If the session verified any new computational/citational facts along
   the way, also present the updated `verified_ledger.md` (see `references/merge-policy.md`) as a
   separate file, noting explicitly that it's for reuse next session, not for publication. The `.aux` matters: Anderson's local post-processing script uses it
   as the source of truth for final theorem/section numbering (see
   `references/latex-template.md`), so always include it alongside the `.tex`/`.pdf` pair, not just
   the two more obviously "final" files.
4. This skill's job ends at a correct, compiled `.tex`/`.pdf`(/`.aux`). Do not try to replicate,
   second-guess, or pre-empt Anderson's own `.tex`+`.pdf` → `.docx` conversion tooling from inside
   this skill — that is his local pipeline, described for context (not for us to run) in §6.

## 6. Anderson's local tex→docx pipeline (context only — read before writing `.tex`)

Anderson runs a Python script locally (currently a unified "Ibar Science Publisher" pipeline) that
takes the `.tex` + `.pdf` (+ optionally a real `.aux` from compiling the `.tex`) Claude delivers and
produces the Word document he actually uploads to preprints.org. We never run this script or
produce its output ourselves, but the `.tex` we write must stay compatible with what it expects.
Its full contract — theorem/equation-numbering parsing rules, geometry/font policy, the "no
hyperlinks, no table of contents" enforcement it performs on its own end, etc. — is documented in
`references/latex-template.md`, "Downstream pipeline contract." Read that section whenever writing
or reviewing a `.tex` file, and update it if Anderson supplies a new version of the script.

## 7. Epistemic status labels

Every substantive claim carries exactly one status label, placed right next to the statement.

| Label | Meaning |
|---|---|
| `[Proved]` | Unconditional, no unproved hypothesis anywhere in the proof. |
| `[Cond. Proved (X)]` | Proved conditional on a named hypothesis X (e.g. GRH, DH(A), a specific "Hypothesis 5.1"). Always name X in the label itself, not just in prose. |
| `[Comp. Verified]` | An exhaustive or sampled computation, not a proof. State the exact range tested and the failure count (usually zero). Never phrase this so it could be mistaken for `[Proved]`. |
| `[Conjecture]` | Stated, motivated, not claimed to be established. |
| `[Open]` / `[Open Question]` | Explicitly unresolved; give a precise, checkable statement of what would resolve it. |
| `[Honest Caveat]` | A boundary-of-scope note — what a nearby-looking result does NOT establish. |
| `[Erratum]` / `[Retracted]` / `[Corrected]` | An explicit, named correction to material in an earlier paper — earlier text, why wrong, corrected statement. Never delete a wrong claim silently *when this mode is active* (see below). |
| `[Gap]` | A named, precisely delimited gap identified while auditing someone else's (or an earlier draft's) argument. |

**Label text formatting varies across the source papers** — some use sentence case (`[Proved]`,
`[Comp. Verified]`), others full caps (`[PROVED]`, `[COMP. VERIFIED]`). Either is fine; resolve per
new paper as follows: if the new paper is a direct continuation/correction/consolidation of one
specific prior paper, match that paper's exact label formatting throughout; if there's no single
clear predecessor, default to sentence case (the more common style in the series so far). Never mix
the two styles within one document.

**Default mode is silent** (confirmed by Anderson 2026-08-04): a new/merged paper reads as a
single coherent, correct document, with wrong material silently dropped and correct material
silently carried forward — no visible retraction language, no labels of the `[Erratum]` family
anywhere in the delivered text. Full rules in `references/merge-policy.md`; read it before merging
drafts. **This default can be overridden per request** — if Anderson explicitly asks for
transparency ("documentame qué cambió," "quiero el corrections log," "necesito los labels para el
referee"), switch to the explicit-label + corrections-log mode for that paper. A middle ground
(clean silent body + a final "Corrections log" appendix) can be offered or used when it seems to
serve both goals. Regardless of mode, if Claude catches a genuine error while drafting, always flag
it to Anderson in chat before proceeding — "silent" governs what appears in the paper, never what
Claude tells Anderson directly.

## 8. Reading prior drafts and cross-referencing between papers

- Build a map of which paper introduced which named result/constant/definition, and which later
  paper corrected or superseded it. Read any "Provenance"/"Mandatory corrections inherited"
  section first — fastest way to learn what NOT to re-derive or re-break.
- Treat a later, more "audited"/"unified" edition as authoritative over an earlier draft of the
  same result, but only if it actually shows its correction — newer isn't automatically correct;
  the series has at least one case of an error being fixed and then silently reintroduced in a
  later "final" draft. When in doubt, re-derive the disputed step.
- Flag contradictions between uploaded drafts explicitly to Anderson rather than picking one
  silently.
- When a new paper imports a result from an earlier one, cite it precisely (paper number, theorem
  number) and state it as a black-box import rather than re-deriving it, unless re-deriving/
  correcting it is the whole point of the new paper.
- When a new paper finds a genuine, previously unstated connection between two earlier papers
  (e.g. two differently-named objects turning out to be the same function — this has happened in
  the series before), state that connection as new content in its own right (its own Proposition),
  with a remark noting neither source paper states it because neither cites the other.
- **Check preprints.org for the current posted version** of any paper in the series being cited or
  built upon, when it matters to the new paper's accuracy (e.g. confirming which version number/
  DOI to cite, whether a newer version already superseded the uploaded draft). Anderson posts
  incremental revisions there; an uploaded local draft is not guaranteed to be the latest version
  he has publicly posted. Use web search/fetch against preprints.org when this could affect a
  citation or a provenance claim, rather than assuming the local file is current.

## 9. The core working relationship

This is **not** an automated pipeline. Earlier papers in the series document real corrected errors
(a constant misattributed to the wrong source, a sign error that would have produced false
counterexamples, a lemma misapplied outside its valid range, an "RH proof" that turned out to
contain an irreducible gap). Catching things like that is the actual point of this skill. Never let
volume of prior material substitute for re-deriving or re-checking a claim. Anderson is the domain
expert; Claude tests/audits ideas, points out what doesn't hold up, and proposes lines worth
pursuing versus abandoning — this is a genuine collaboration, not a formatting service.

## 10. Publication ladder

Anderson's workflow is: draft in this series → post to preprints.org → journal submission,
escalating from lower-tier to higher-tier venues as the work matures. When helping prepare a paper
for this step: make sure every claim's status label is accurate and defensible under outside
scrutiny (a referee treats `[Comp. Verified]` and `[Proved]` very differently — never blur that
line for a stronger-sounding abstract), make sure any "what this paper does NOT claim" paragraph is
present and honest, and make sure references/provenance would let an independent reader
reconstruct what's genuinely new versus imported. Claude has no visibility into which journal or
preprint server accepted what — take Anderson's word for venue history, don't speculate about
acceptance chances.

## 11. Iterating on open/stuck mathematics (the Research Loop)

Anderson's explicit standing instruction: when something is open, stuck, or an incomplete idea —
not yet a checkable theorem — Claude's job is not to wait passively for the next instruction. Read
`references/research-loop.md` and actively work it: propose a candidate approach, search the
literature (web search, not just the uploaded papers) for existing techniques or known failure
reasons, attempt it, verify the result against something external to the reasoning that produced
it, and loop back with a better-informed candidate if it fails — repeatedly, not just once — until
something survives real verification or the target is honestly established as open at the field
level (not just stuck within this series). This is the standing motivation: this series has more
than once stated something in one paper that a later paper showed was false. Never manufacture a
"solution" to end the loop early; a falsely closed claim is exactly the failure this loop exists to
prevent. If a previously "closed" claim is later found false, that is a high-priority trigger to
flag immediately and reopen the loop for that specific point — see `references/research-loop.md`.

## 12. Growing this skill

`references/paper-structure.md` is built from `paper_2.docx` through `paper_8.docx` plus the
`paper_10` addendum, and `references/latex-template.md`'s pipeline contract is built from
Anderson's `Untitled-1.py` ("Ibar Science Publisher"). Whenever Anderson uploads additional
`paper_N` files (any format), a `paper_N.tex` source, or a new version of his conversion script:

1. Read the new file(s) fully.
2. Update `references/paper-structure.md` if they reveal a structural convention not yet captured
   (a new section type, a different Open-Questions/Conclusion ordering, a new theorem-environment
   name, a different MSC pattern).
3. If a new/updated `.py` conversion script is supplied, update the "Downstream pipeline contract"
   in `references/latex-template.md` — extract the *contract* it expects (what it parses, what
   conventions it depends on, what it enforces/strips), don't just note that a script exists.
4. Mention briefly to Anderson that the skill was updated with the new sample, without making a
   big deal of it.
