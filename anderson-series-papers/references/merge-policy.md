# Merge policy — improving paper A using paper B (or C, D, ...)

This is Anderson's explicit standing instruction (given 2026-08-04) for how
to build a new/improved paper out of one or more prior drafts, and is the
**default** mode — apply it every time unless the user explicitly asks for
the transparent corrections-log mode instead (see SKILL.md, "Corrections
log discipline" — labels like `[Proved]`/`[Erratum]`/etc. and a stated
corrections log are the right tool for that mode, not this one).

## The goal in one sentence

The reader of the final paper should experience a single, coherent,
correct mathematics paper — never a redline, never a "here's what changed"
document, even though internally you did in fact cross-check, drop wrong
material, and pull in better material from another source.

## What to do

1. **Read every candidate source paper fully first.** Identify, for each
   nontrivial claim, whether it is (a) correct and well-derived, (b)
   correct but under-developed (could be completed further with true
   mathematics), (c) wrong / unsound / relies on an impossible step, or
   (d) unverifiable with the material at hand.
2. **Cross-check overlapping claims between sources.** When two sources
   give different treatments of "the same" result, work out which is
   actually correct — don't default to "the newer file wins" without
   checking; but in practice a later document that explicitly audits and
   corrects an earlier one (i.e. it says outright "the following step in
   the earlier draft is unsound, here is why, here is the fix") should
   normally be trusted for that specific result, once you've verified the
   audit's own reasoning holds up.
3. **For category (a)/(b) [correct] material:** carry it into the new
   paper, and if (b), complete it — write out the full proof, compute the
   constant explicitly, state the full hypotheses — using only steps that
   are actually mathematically justified. Do not shorten or summarize
   correct material to save space. Do not add unnecessary adjectives,
   hedging, or grandiose framing either; just state it fully and plainly.
4. **For category (c) [wrong] material:** remove it. Do not:
   - mention that something was removed,
   - mention that an earlier version had an error,
   - add a remark like "note the corrected value here" or "cf. the
     original which claimed...",
   - leave a numbered gap or a dangling forward/backward reference to the
     removed result.
   Instead, renumber cleanly and, if something later in the paper cited
   the removed result, either (i) re-derive that downstream claim from a
   correct source/method instead, or (ii) if no correct route is available,
   drop the downstream claim too (or convert it into an honest Open
   Question if it's a genuinely interesting unresolved question, phrased
   on its own mathematical merits, not phrased as "this used to rely on a
   theorem we removed").
5. **For category (d) [unverifiable] material:** leave it out, unless it
   can be independently confirmed against a standard reference. When in
   doubt, prefer omission to inventing a justification.
6. **Never invent new theorems, constants, or numerical values** to patch
   a hole left by removed material. A gap in coverage is acceptable and
   normal in a research paper (that's what Open Questions are for); a
   fabricated fix is not acceptable under any framing.
7. **No meta-commentary about the editorial process anywhere in the
   paper** — not in the abstract, not in the introduction, not in a
   footnote, not in the conclusion. No "this edition merges...", no
   "provenance of corrections" narrative, no "we identified an error
   in...". If Anderson wants a record of what changed between drafts for
   his own bookkeeping, that belongs in the chat response *outside* the
   paper file (a short note to him), never inside the `.tex`/`.pdf`.
8. **Scope restrictions must be carried silently too.** If the correct
   version of a result only holds for a restricted range (e.g. a modulus
   restricted to a certain form, or a threshold requiring a size
   condition), state that restriction plainly as part of the hypothesis of
   the theorem ("Let $q = 2^k$...") — this is normal, honest mathematical
   practice, not a "correction" to flag. Don't add a sentence explaining
   *why* the restriction wasn't there before.
9. **Conditional results stay honestly labelled.** "Silent" applies to the
   editorial history, never to mathematical hypotheses. Every conditional
   theorem must still clearly state what it assumes (GRH, DH(A), etc.) in
   its own statement. That is required rigor, not a disallowed narration.

## Optional supersession line (use only if Anderson asks for it; not the default)

Because several earlier papers in the series are already public on preprints.org and contain
numerical values later found wrong, Anderson may sometimes want the new paper to not stay
*completely* silent about the existence of those earlier public versions, without narrating what
changed or why (still forbidden in the body under the silent default above). If he asks for this,
add exactly one short, neutral line — no more — placed in a Funding/Data-Availability section or a
title-page footnote:

> "This paper supersedes numerical values in [paper_X]–[paper_Y] of this series; see preprints.org
> for version history."

Rules for this line: name only the actual paper range being superseded (never copy an example range
by default); say "numerical values," never "results," "errors," or anything conceding a conceptual
mistake; never use "retracted," "corrected," "erratum," "wrong," or similar; point to preprints.org
rather than reconstructing the diff in the paper; this is the *only* place such an acknowledgment
belongs — do not also add a version of it in the abstract, introduction, or elsewhere; omit it
entirely if nothing numerical actually changed relative to the public prior papers. This is an
opt-in addition to the silent default, not a replacement for it — use it only when Anderson asks,
not automatically.

## What NOT to silently drop

- Genuine open questions carried over from a source paper — keep them,
  rephrased if needed to stand on their own without referencing "the
  earlier draft."
- Results unique to one source that nothing else contradicts — keep them
  even if the other source doesn't mention them at all.
- Honest conditional/hypothetical labelling, appendix separation between
  unconditional and conditional material, and any genuine mathematical
  caveat a theorem needs to be true as stated.

## Verification methodology: Propose–Branch–Verify Loop

Before any new definition, theorem, proof step, or numeric constant enters a paper, run it through
this loop. Applies equally to anything Claude proposes on its own initiative and to anything
Anderson proposes and asks Claude to work out.

**The rule that makes this loop work rather than just adding ceremony: the verifier in step 3 must
be something other than Claude re-reading its own reasoning and feeling convinced.** Self-critique
by the same reasoning process that produced the claim shares the same blind spots — this is exactly
how a fabricated citation, a sign error, and an algebraically impossible optimisation step each made
it into "audited" drafts earlier in this series despite internal review passes.

1. **Propose.** State precisely what is being claimed and what would count as it being established
   — `[Proved]`, `[Cond. Proved (X)]`, or `[Comp. Verified]` with a stated range.
2. **Branch.** Work out at least two independent approaches when more than one is plausible (two
   proof strategies, or a proof attempt plus an independent numerical search for a counterexample).
   If only one approach is available, say so explicitly rather than silently skipping this step.
3. **Verify each candidate against something external to the reasoning that produced it**, in order
   of preference: (a) run it — for anything computational, write and execute code and read the
   actual output, never assert a computed value from reasoning alone; (b) check it against the
   primary source, not memory of it — re-read the actual statement/hypotheses of any cited theorem
   (Bombieri–Vinogradov, Siegel–Walfisz, a zero-free-region constant, etc.) before relying on it;
   (c) cross-check against the other uploaded drafts — does it agree, contradict, or silently
   reintroduce something already fixed elsewhere in the series; (d) for a step with no computational
   or citable check available, re-derive it independently (from the target backwards, or via a
   different method) rather than re-reading the same derivation a second time.
4. **Decide.** If a candidate survives step 3 with no unresolved objection, propose it with the
   status label it actually earned — not necessarily the strongest-sounding one (a candidate that
   only survives numerically is `[Comp. Verified]`, not `[Proved]`, even if an unverified proof
   sketch also exists). If every candidate fails, report exactly where each attempt broke and either
   propose the claim as `[Open]`/`[Conjecture]` or ask Anderson for guidance — never present a
   best-effort candidate as if it passed. If a candidate fails but points to a corrected/weaker
   version, loop back to step 1 with the corrected target and flag that it changed.
5. **Don't loop silently past a fixed budget.** If a claim survives more than ~3 propose→verify
   cycles without resolving, stop and hand it to Anderson rather than continuing unattended.

## Benchmark-first: sanity-check any code against known values before trusting it on new ones

Whenever Claude writes code to verify a claim over an extended or new range (a wider numerical
search, a bigger prime bound, a new N), the code must first reproduce the already-published values
it is extending, before being trusted on the new range. If a paper's table states a value at some
bound, the extension script computes that same value with the same code path first and confirms it
matches (to the stated precision) before reporting anything the paper doesn't already contain. If
the benchmark step doesn't match, stop — there is a bug in the new code, full stop, no exception for
"the new range is what matters anyway."

## Propagation check before replacing a superseded claim

Before a corrected value or theorem silently replaces an earlier one, check what else in the prior
papers was derived *from* the thing that just changed. A wrong sub-lemma or constant that fed into
later theorems doesn't just need its own statement fixed — every downstream result that imported it
as a black-box needs to be re-run through the Propose–Branch–Verify Loop too, not assumed to still
hold. State to Anderson, before drafting, which downstream results (by paper/theorem number) were
checked for this dependency and whether any also needed to change — this is a judgment call to
surface, not to make silently, since it can expand what the "new paper" needs to cover.

## The Verified Ledger (cross-session scratch file — never published)

Claude has no memory of this project between sessions; a bug that was already found and fixed can
be silently reintroduced later, rewritten from memory, with the same mistake, unless something
persists across sessions. Maintain a working file, `verified_ledger.md` — infrastructure for Claude
and Anderson, like `/mnt/skills` itself, **never included in the published paper**.

- **What goes in it**: one entry per verified computational or citational fact — the exact claim,
  the method used to verify it (code, with the snippet or a path to it; or the primary source, with
  the specific theorem/lemma cited), the result, and the date/session verified. Example: "S(N)
  Euler-factor helper: must strip factor 2 before iterating odd primes — verified against
  sympy.factorint on N=7956000, matched to 6 decimal places, 2026-08."
- **Before recomputing anything**, check the ledger first; reuse a validated entry instead of
  re-deriving from memory.
- **After verifying anything new** in a session, add it to the ledger before moving on, not as an
  end-of-session afterthought.
- **At the end of a session working on a paper**, present the updated `verified_ledger.md` as a file
  (via the file tools) so Anderson can re-upload it next time, explicitly noting it's for reuse, not
  for publication.
- If Anderson's upload includes a ledger from a previous session, trust its entries the same way the
  loop trusts any external verification — but if a new candidate contradicts an existing entry,
  resolve the contradiction (re-verify both, don't just pick the newer one) before proceeding.

## Checking preprints.org before finalizing self-citations

Anderson posts incremental revisions of series papers to preprints.org. An uploaded local draft
is "insumo" — it may not be the latest version he has publicly posted. Before finalizing the
References section of a new/merged paper, if a citation's exact version number/DOI matters (it
usually does, since these are self-citations to a fast-moving series), search/fetch the relevant
preprints.org page rather than assuming the uploaded file's stated version is current.

## Quick self-check before delivering

Read the finished paper as if you were a referee who has never seen the
source drafts. If anything in the text only makes sense to someone who
*has* seen the source drafts (a reference to "the previous version", "the
correction", "an earlier attempt", a stray footnote about an audit), that
sentence must be rewritten or deleted before delivery.
