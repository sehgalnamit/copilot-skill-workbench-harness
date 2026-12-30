# Copilot Skill Workbench Harness

Reference manifests, JSON Schema validation, CI/CD governance gates, and unit-economics auto-demotion scripts for a control-plane-governed copilot workbench.

- **Control plane first:** Security rests on identity, ACL-trimmed retrieval, brokered credentials, DLP/output inspection, idempotency, HITL gates, and immutable receipts—not on a per-user sandbox.
- **Subordinate compute containment:** When LLM-generated transforms run, ephemeral per-task containers are an optional containment layer inside the harness, never a substitute for governance.
- **Monitored learning with guardrails:** Redacts PII before mining diff edits and auto-demotes skills after consecutive SLA, cost, or override breaches.

Companion article: <[https://articles.namitsehgal.com/](https://articles.namitsehgal.com/ephemeral-code-reusable-skills-and-action-gateways-applying-deterministic-harness-standards-to-a-control-plane-copilot-workbench)>
