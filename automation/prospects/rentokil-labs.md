## Lab 1

> [!NOTE]
> **Rentokil success criterion 2 — Build once, promote.** This lab creates the single image that later stages can test and promote.

## Lab 2

> [!NOTE]
> **Rentokil criterion 3 — Scan and evidence; partial criterion 1 — One template, many teams.** Fortify and OWASP provide scan evidence and reusable security templates; Checkmarx, SBOM, and second-team React/Java pipeline reuse remain to be proven.

## Lab 3

> [!NOTE]
> **Rentokil success criterion 2 — Build once, promote.** This stage deploys the artifact produced in Lab 1; testing in Test and promoting the same digest through every Staging region are not covered.

## Lab 4

> [!NOTE]
> **Partial Rentokil success criterion 6 — Regions in order.** This lab demonstrates approval gates and controlled rollout, but not ordered regional deployments, schedules, or regional freezes.

## Lab 5

> [!NOTE]
> **Supporting Rentokil evaluation value — release validation and rollback.** This lab has no direct success criterion; it demonstrates traffic observation and automated release-health assessment.

## Lab 6

> [!NOTE]
> **Partial Rentokil success criterion 6 — Regions in order.** This lab demonstrates policy-enforced production approvals, but does not configure regional order, deployment schedules, or freeze windows.

## Lab 7

> [!NOTE]
> **Rentokil success criterion 3 — Scan and evidence.** This lab shows critical scan findings blocking a release; Checkmarx and SBOM evidence on Rentokil code remain environment-specific proof items.
