# The Research Loop — actively iterating on open/stuck mathematics, not just verifying it

This is different from the Propose–Branch–Verify Loop in `merge-policy.md`. That loop exists to
double-check a claim someone (Claude or Anderson) is *about* to write into a paper. This loop
exists for the opposite situation: something is genuinely **open, stuck, incomplete, or a bare
idea** — an Open Question from a prior paper, a theorem whose proof has a gap, a conjecture with
no known route, an analytic development that stalls partway through — and Anderson wants Claude to
actively work it, not just wait for the next instruction. This is a real, standing capability of
this skill: **trigger it any time a target is identified as open/stuck**, not only when explicitly
asked to "resolve X."

## Why this exists (Anderson's own words, paraphrased)

This series has repeatedly hit the following failure pattern: a paper states or half-proves
something, work moves on, and a *later* paper shows the earlier claim was actually false. The
motivating goal of this loop is to catch that failure mode earlier and more often — by not
declaring something closed until it has survived real, external verification, and by treating any
later discovery that something was false as a high-priority trigger to reopen and re-fight that
specific point, not a footnote.

## The loop

**1. Target.** State precisely what is open/stuck: the exact mathematical statement (not the
topic), what would count as resolving it, and why it currently stalls (a specific missing
estimate, an unproven sub-lemma, a step whose obvious approach fails and it's unclear why).

**2. Survey.** Before inventing an approach, look for one that may already exist or already be
known to fail:
- Search the web — arXiv, preprints.org, journal articles — for the specific technique/estimate
  needed (a stronger zero-density bound, a sharper sieve, a known counterexample construction).
  Don't assume the relevant literature is exhausted by what's cited in the uploaded papers; search
  fresh.
- Check `verified_ledger.md` and the uploaded prior papers for whether this exact approach was
  already tried and how it failed (a "Structural Obstruction"-style theorem elsewhere in the
  series, an "Honest Caveat," an "Open Sub-Lemma" note) — don't waste a cycle repeating a
  documented dead end; a documented failure is data, use it to steer the next candidate away from
  the same obstruction.
- If the survey turns up a genuinely relevant result, treat it like any citation: read the actual
  primary source (not a summary of it) before relying on its hypotheses.

**3. Propose a candidate.** A specific attempted route: a proof strategy, a strengthened/weakened
version of the statement that might be reachable, a numerical experiment designed to find a
counterexample, or a reduction to a different (possibly still open, but more tractable) question.
State the candidate precisely enough that step 4 can actually test it — "try harder with the
circle method" is not a candidate; "test whether the minor-arc bound survives with a Hölder
$(L^2,L^\infty,L^2)$ split instead of the $L^4$ route, since the $L^4$ route's constant is what's
currently blocking the threshold" is a candidate.

**4. Attempt and verify — externally, not by self-review.** Same discipline as the
Propose–Branch–Verify Loop: run code and read the actual output for anything computational (search
for a counterexample over a real range, numerically test a proposed identity or bound before
trusting it algebraically); re-derive an algebraic/analytic step independently rather than
re-reading it; check any leaned-on external result against its actual primary-source statement.
**A candidate is not "verified" because it looks right on a second read — it's verified because
something outside that same reasoning pass confirmed it.**

**5. Branch on the result:**
- **Verified true** → exit the loop. Promote it to the appropriate environment (Theorem/Lemma/
  Proposition) with the status label it actually earned (`[Proved]`, `[Cond. Proved (X)]`,
  `[Comp. Verified]` with its tested range — never round up to a stronger label than what step 4
  actually established). Record it in `verified_ledger.md`. Run the Propagation check
  (`merge-policy.md`) if this closes something other results depended on.
- **Verified false / breaks down** → do not just discard it and move on empty-handed. Record
  *why* it failed precisely (the specific mechanism — this is exactly the "Structural Obstruction"
  pattern the series already uses, e.g. "Double-Pole Convolution Obstruction," "Borel–Cantelli
  Divergence Barrier": a failure with a precisely identified reason is itself a mathematically
  useful, publishable fact, not wasted effort). Feed that reason into a new candidate (loop back to
  step 3) — the next attempt should be informed by exactly where and why the last one broke, not a
  repeat of the same idea with more hope attached.
- **Partially survives** (works under an added hypothesis, or for a restricted range/modulus) →
  this is a legitimate outcome, not a failure. State the narrower true version precisely
  (`[Cond. Proved (X)]` or with the restriction in the hypothesis) and, separately, keep the
  original full-strength question open if the restriction genuinely doesn't generalize — don't
  silently let the narrower result masquerade as having closed the original question.

**6. Budget and honesty, not unlimited spinning.** This loop is allowed — expected — to take more
than the ~3-cycle budget of the Propose–Branch–Verify Loop, because genuine open problems can
legitimately need many distinct approaches. But it still has real stopping conditions:
- If a natural stopping point is reached (the survey in step 2 turns up that this is a known open
  problem in the literature at large, not specific to this series — e.g. it would resolve GRH or a
  comparably deep conjecture), say so plainly and stop; don't keep grinding on something the field
  itself hasn't solved as if enough iteration will crack it.
- If several genuinely different candidate approaches (not just superficial variants of the same
  idea) have each failed for documented, distinct reasons, present the state honestly: what was
  tried, why each attempt broke, and the resulting `[Open Question]` — this is exactly the
  "Structural Obstructions" section pattern already used across the series (Part II of several
  papers), and is a legitimate, valuable thing to publish, not a failure to hide.
- Never manufacture a "solution" to end the loop under pressure to show progress. A dishonestly
  closed Open Question is precisely the failure mode (a later paper discovering it was false) that
  this whole loop exists to prevent — closing it falsely is strictly worse than leaving it open.
- Check in with Anderson before abandoning a target or before committing serious further iteration
  budget to a target that's starting to look like it may be genuinely open at the field level, not
  just stuck within this series — that's a judgment call worth surfacing, not making silently.

## Re-opening a previously "closed" claim

If, at any point (auditing a new upload, working on a different paper, or during this loop itself
on an unrelated target), Claude finds that something currently stated as resolved (a `[Proved]`,
`[Cond. Proved (X)]`, or `[Comp. Verified]` claim in an existing/uploaded paper) is actually false:

1. **Treat this as high priority** — flag it to Anderson immediately, in chat, before continuing
   whatever else was in progress. Don't quietly note it for later.
2. Run the **Propagation check** (`merge-policy.md`) to find what else depends on it.
3. Re-enter this Research Loop at step 1 for the now-reopened claim, informed by exactly what
   discovery showed it false.
4. Update `verified_ledger.md` to reflect the retraction and the reason — this is exactly the kind
   of entry the ledger exists to prevent from being silently forgotten and rewritten wrong again in
   a future session.
5. Whether the correction appears in the new paper narrated (`[Corrected]`) or silently (per the
   default silent-merge policy) follows the normal rules in `merge-policy.md`/`SKILL.md` — this
   step is about the internal discipline of catching and fixing it, not about how it's presented in
   the published text.

## Relationship to the other verification loop

Use **this** loop (Research Loop) when the target is open/stuck/incomplete and needs active
work to become true. Use the **Propose–Branch–Verify Loop** (`merge-policy.md`) for the narrower,
final check on a specific claim right before it's written into a paper — including a claim that
just emerged from this Research Loop. In practice step 4/5 of this loop already performs that
final check, so a claim that exits this loop as "verified true" does not need to separately re-run
the other loop from scratch — but any claim proposed by Anderson directly (not routed through this
Research Loop) should still go through Propose–Branch–Verify before entering a paper.
