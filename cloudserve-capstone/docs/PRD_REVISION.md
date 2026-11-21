# CloudServe PRD revision log

## 1. Revision summary

| Field | Value |
|---|---|
| Version | 2.0 draft |
| Revision compiled | 21 November 2026 |
| Prepared by | Codex, from the project history and validation evidence |
| Reviewed and agreed | Pending student review. No stakeholder approval has been recorded. |
| Scope of entries | Four candidate revisions. Reconcile against the original signed PRD before recording official changed, added and removed counts. |

## 2. Changes

| Requirement area | Earlier implementation or working assumption | Revised requirement | Evidence that prompted it | Agreement |
|---|---|---|---|---|
| Retrieval | Search by word and character overlap | Use the prescribed MiniLM and Chroma stack with stable source IDs. Retain the lexical baseline for comparison. | Top-three reference article hits went from 49/53 to 53/53 on the same validation file. | Pending |
| Evidence quality | Ranking a relevant article was treated as enough to support a draft | Verify citation provenance and separately ask two readers whether the claim is supported. | Reference-document matching measures a different outcome from passage-level support. | Pending |
| Release control | A draft meeting thresholds could normally be returned | Provide an operator pause and record when a decision is blocked. Require human approval before any production pilot sends customer messages. | Marcus prioritises avoiding incorrect answers. Sofia wants a draft and source she can review. | Pending |
| Performance and escalation | Processing speed and automated routing were used as outcome indicators | Track actual first reply and first-contact resolution through customer events in production. Give human reviewers the reason, source links and a summary on escalation. | The validation corpus has no post-response customer outcome. Daniel describes escalations arriving with little context. | Pending |

## 3. Assumptions checked

| Assumption | Did it hold? | Finding and resulting change |
|---|---|---|
| Keyword search would find enough of the approved knowledge | Partly | MiniLM improved reference coverage. Keep the approved corpus and compare both approaches. |
| Validation predicts performance on unseen tickets | Uncertain | Earlier analysis found repeated development texts. Use grouped holdout, an independently authored rehearsal set and the single authorised hidden evaluation. |
| More automatic drafts imply better support outcomes | Unproven | Record automated draft share separately and collect resolution and reopen events in a pilot. |

## 4. Decisions kept

| Item | Why it remains | Cost of change | Revisit |
|---|---|---|---|
| SQLite for the MVP | Reconciles the audit on a clean local run | Managed storage and migration | Before multi-user production deployment |
| Advisory urgency | No approved contractual targets or sufficiently strong unseen-data urgency evidence | Entitlement data, calibrated triage and queue integration | Before enabling SLA-based dispatch |

## 5. Reflection draft for student review

1. The build clarified how much of the problem is finding and trusting an answer. Producing fluent text is only one part of that workflow.
2. Shadowing a Tier One ticket through its handoff to Tier Two would have exposed the search and context gaps earlier.
3. I would rehearse from a fresh machine earlier and compare retrieval methods before preparing reviewer packs.
4. I still need evidence that real customers resolve issues faster and that quality holds across customer groups. A monitored pilot and a larger independent sample can address that uncertainty.
