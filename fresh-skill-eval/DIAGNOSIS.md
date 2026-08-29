# Why the observed artifacts fail

Every failure below is traced from a graded rule back to a specific property of
`contract/skill_v1_snapshot.md`. The claim in each case is not "the model was
careless" but "the text makes this outcome the natural one" — which is the only
kind of finding a skill rewrite can act on.

Baseline: LITERAL 0.303, DERIVED 0.167, 0/3 conformant (`runs/observed-v1/`).

---

## D1 — the self-evaluation is specified after the file is already written

**Fails:** R15, R16, R17 (and R18, R19) — 3 of 3 artifacts, no exceptions.

Step 1 says write both files. Step 3 then says: "Voeg toe aan zowel
`session_state.md` als de archive-kopie, onder `## Context`". By the time step 3
is read, both files exist and are complete. Step 3 therefore asks for a second
pass over finished output, and offers no mechanism for it — no "rewrite both
files", no note that step 1's write must wait.

A step that requires undoing the previous step is the one most likely to be
dropped, and it was dropped every single time. This is the single largest
contributor to the score: five of the twenty-six literal rules hang off it.

**Fix:** compose first, write once. The self-evaluation becomes part of the
content specification, not a step that follows the write.

---

## D2 — the section list reads as topics to cover, not as headings to use

**Fails:** R11, R12, R13, R14 — 3 of 3; R29 — 3 of 3.

The skill writes the sections as glossed bullets:

> - **Taak** — waar werkten we aan?
> - **Beslissingen** — wat hebben we onderweg besloten en waarom?

That is a list of *subjects*. Nothing states that `Taak` is a literal `##`
heading, and nothing says the list is closed. The observed artifacts duly cover
the subjects under names of their own choosing — `Open acties` for Todo,
`Bestanden in …` for Gewijzigde bestanden — and add nine to fifteen further
sections beside them.

The cost is real rather than cosmetic: the next session is told to say "lees
session_state.md en pak op", which presumes a shape it can rely on. Sixteen
unpredictable headings is not that shape.

**Fix:** a literal skeleton, with the names stated to be fixed and the reason
given.

---

## D3 — nothing says the live file is replaced rather than extended

**Fails:** R09 — 2 of 3; R27 — 2 of 3.

"Schrijf **twee** bestanden met identieke inhoud" does not distinguish writing a
new snapshot from updating an existing one. Run against a file that already
exists, the natural reading is to add to it. The result is visible in the
frontmatter: `updated:` in the August artifact holds 14 084 characters — a
chain of dated entries separated by `|`, each one a former value that was never
displaced. A second key, `sessie-update`, holds 19 576 characters the same way.

The 2026-05-22 artifact, written when the file was still young, has a correct
`updated: 2026-05-22T15:00:00+02:00`. The format was understood. What was
missing was any instruction that the old value should go.

**Fix:** say the live file is overwritten in full, and that the archive — which
already carries a unique timestamp per run — is where history lives.

---

## D4 — no size budget, so the artifact outgrows its purpose

**Fails:** R28 — 2 of 3.

The same file measured 38 164 characters on 7 June and 93 292 on 5 August: it
roughly doubles every two months and nothing in the skill bounds it. At 93 KB
the handover costs the next session more context than the session it is handing
over would have.

This is the failure that matters most, because it inverts the skill's own
premise. The opening section says the skill exists because "lange Cowork-sessies
raken vervuild" and a new session should start "zonder de vervuiling van oude
tool-output, gefaalde pogingen of achterhaalde context". The artifact has become
that pollution, in the one file every session is told to read first.

**Fix:** a stated budget, and an explicit instruction about what to drop when
over it — closed items and superseded context go, since the archive keeps them.

---

## D5 — the Cowork/Claude Code split is stated last and enforced nowhere

**Fails:** R06 in principle; untestable on these artifacts, and declared
inapplicable to them for that reason.

Two sibling skills share the name `fresh`. The distinction lives in the final
sentence of the frontmatter description and in a prose "Scope" paragraph. The
three reachable artifacts sit in `Documents\Claude\Projects\…`, not in
CoworkMemory — consistent with the sibling having run, but not proof of a
misroute, which is why the contract declines to score it here.

Regardless of which variant wrote them, a distinction that decides *where the
whole output goes* should be the first thing checked, not the last thing
mentioned.

**Fix:** a stop-condition at the top of the procedure.

---

## D6 — the skill never asks whether it succeeded

**Fails:** contributes to all of the above.

There is no verification step. The skill ends by printing a confirmation that
the save happened; nothing checks that it happened correctly. A four-line check
before the confirmation would have caught D1 on every one of the three runs,
because the missing self-evaluation is trivially observable in the text just
written.

**Fix:** a short verification list, before the confirmation, phrased as
observations rather than intentions.

---

## What this predicts

D1, D2 and D3 account for **all 23 literal-rule failures** in the baseline —
9 from the dropped self-evaluation, 12 from the renamed or absent sections, 2
from the accumulated `updated:` value. D4 and D2 account for 7 of the 10 derived
failures (size and shape), with the remaining 3 following from the missing
self-evaluation there is nothing to judge for specificity.

Nothing is left over. That is a strong claim and it is falsifiable: if a
revision that addresses these four leaves failures behind, the diagnosis was
incomplete. What no wording can address is whether the run happens at all and
whether the session had anything worth recording — those stay outside the
contract's reach.
