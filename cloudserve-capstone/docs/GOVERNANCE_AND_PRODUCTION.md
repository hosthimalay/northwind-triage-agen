# CloudServe governance and production requirements

## What stakeholders told us

Marcus reports more than 500 tickets each week for six agents, a two-hour first-response agreement, and an observed wait of eight to twelve hours. He prioritises first-contact resolution and would rather withhold an answer than send a confidently wrong one. These are interview statements. Validate service targets and baselines against the ticket data and contract records before using them operationally.

Sofia sorts an ageing queue and spends time finding and writing answers she already knows. Daniel describes escalations that omit the attempted resolution and the reason for handoff. The MVP's cited draft and escalation summary address both bottlenecks. Ines owns 29 approved support articles. Her example of customers using different words from the article title motivates MiniLM search. Ravi wants visible AI disclosure and says that two tickets with different operational impact can have very different costs to the customer.

## Risk register and release obligations

The owners below are proposed accountable roles in the fictional pilot and need approval before deployment.

| Risk | Likelihood | Impact | Control and next obligation | Proposed owner |
|---|---|---|---|---|
| R-01 Incorrect answer | Medium | High | Verify source excerpts, block unsupported output and require human approval during the pilot. Review answers and reopened tickets. | Marcus |
| R-02 Private data exposure | Medium | High | Current patterns detect emails, token-like strings and payment-like numbers. Validate broader detection for names, addresses and account identifiers before customer release. Minimise retained payloads. | Security/privacy lead |
| R-03 Ticket attempts to redirect instructions | Medium | High | Provide a structured evidence selection task, restrict output to retrieved excerpts and test explicit injection cases. Add an auditable block before a live customer pilot. | AI engineering lead |
| R-04 Unequal quality | Medium | High | Review plan, language-proficiency and length groups with sample sizes and absolute gaps. Investigate small groups before acting on a headline percentage. | Marcus |
| R-05 Stale or wrong knowledge | Medium | High | Retrieve only approved articles. Add versioned snapshots, review dates and withdrawal in production. | Ines |
| R-06 Provider outage | Medium | Medium | Fail closed into human escalation, log the failure class and rehearse timeout, disconnect and throttling. | Support engineering on-call |
| R-07 Load or latency deterioration | Medium | Medium | Observe p50 and p95 in Prometheus and Grafana. Load-test queue arrival and measure time to human pickup. | Support engineering on-call |
| R-08 Excess cost | Low | Medium | Limit evidence selection to eligible cases and measure costs per reviewed or resolved ticket before rollout. | Marcus |

The operator can pause the local API by creating `storage/pause-auto-drafts`. The API checks the marker during routing and again before returning an eligible draft. Tickets observed after activation escalate and keep an audit record. Responses already returned remain in the audit. Restrict permission to the support on-call operator and rehearse before a demo. Production needs an authenticated kill switch shared by every worker and tested with concurrent in-flight requests.

## Incident response

| Step | Action | Proposed owner | Target for pilot runbook |
|---|---|---|---|
| Detect | Check alert, ticket and decision ID. Confirm which control fired. | Support on-call | Immediately on alert |
| Contain | Pause drafts and move eligible cases to human review. Verify with a test ticket. | Support on-call | Within 5 min of confirmation |
| Assess | Inspect the audited model, prompt, references and affected decision IDs. | Support engineering and security | Start within 15 min |
| Notify | Notify support management and follow approved privacy or customer escalation rules. | Marcus and privacy lead | Per incident policy |
| Remediate | Fix or withdraw the source, prompt or policy. Re-run the failing cases. | Ines or engineering owner | Before any restart |
| Review | Document cause, impact and follow-up. Obtain approval before unpausing. | Marcus | Next working day |

The ticket UI should expose the reason, guardrail finding, cited evidence and decision ID. Fairness and incident records belong in the operator report or protected monitoring, where viewers can interpret subgroup counts and access can be controlled.

## Latest fairness evidence

The MiniLM validation run produced zero automated answers on 14 prohibited
tickets. Reference-document match varied by 4.55 percentage points across tiers,
6.25 across regions, 2.44 across fluency groups, and 2.13 across length groups.
The regional gap exceeds the five-point target. The long group contains only
two tickets. Enterprise has eight tickets, and outcome rates also vary across
groups. Review by case type and channel, increase the independent sample, and
measure actual resolution before clearing a pilot. Dataset labels are used
for measurement and do not determine individual routing.

## Measures and production change requests

| Area | MVP evidence | Production requirement |
|---|---|---|
| Business | Automated draft share, escalation rate, processing time | Measure time to first sent reply and first-contact resolution from actual customer events. Compare time spent finding evidence and preparing handoffs. |
| Technical | Per-class precision and recall, retrieval hits, citation document matches, processing latency | Use new paraphrases, novel incidents and cases with no approved answer. Track performance by channel and intent. Calibrate confidence on independent labelled data before enabling automatic prioritisation. |
| Governance | Audit reconciliation, guardrail activations, privacy findings and fairness slices | Require independent claim review, traceable owners, protected audit retention and a human-approved pilot. |
| SLA and queue | Advisory urgency and escalation reason | Confirm channel and subscription contract terms. Derive due time from a trusted received timestamp and entitlement record. Sort by breach risk and severity. Publish customer response expectations only after support and legal approval. |
| Bug | A supported feature behaves differently from its agreed behaviour. | Capture version, impact and reproduction details and route to engineering. |
| Feature request | A capability is missing. | Capture the user need and route to product intake. Keep feature requests outside the automated answer scope. |
| Change request | Someone asks to modify an existing capability, workflow or agreement. | Capture affected users and proposed change for support/product review. Provide roadmap dates only after the accountable team approves them. |

P1–P4 is a candidate production model. P1 covers widespread outage or active compromise, P2 major impairment, P3 limited impairment or workaround, and P4 questions or requests. Security escalation overrides queue defaults. A plan may affect a contract deadline. Entitlement must be verified, and the same issue must still receive the same evidence and safety checks.
