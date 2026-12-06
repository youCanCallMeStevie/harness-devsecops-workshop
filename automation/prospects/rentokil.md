## Workshop-first evaluation for Rentokil and Infosys

The workshop is designed to prove the agreed success criteria before anything is connected to Rentokil's environment. If it demonstrates the minimum capabilities and the value of Harness to Rentokil and Infosys, a full POV may not be needed; any follow-up can focus only on the gaps identified below.

### Agreed success criteria

1. **One template, many teams:** a second team reuses the React and Java pipeline by changing only variables.
2. **Build once, promote:** the same image is tested in Test and deployed to every Staging region.
3. **Scan and evidence:** a Checkmarx scan, SBOM, and results are shown before release, with a gate.
4. **Nightly view (stretch):** a scheduled scan of a production branch reports findings.
5. **Change record (stretch, demo):** a ServiceNow change is raised or updated from the pipeline.
6. **Regions in order:** Dev, Test, and Staging regions deploy in order with approvals, plus schedules and regional freezes.

### What you will build in the workshop

Over seven labs, you will build one Harness pipeline and take it from code to production.

| Lab | What you will build | Value to the evaluation |
| --- | --- | --- |
| **1. Build** | Create a CI pipeline that runs tests, compiles the application, and pushes an artifact to a registry. | Establishes a repeatable build and a single artifact for downstream deployment. |
| **2. DevSecOps** | Add reusable Fortify and OWASP security scan templates. Results appear in one deduplicated and prioritized view. | Shows reusable security standards and consolidated scan evidence. |
| **3. Continuous Deploy — Frontend** | Extend the pipeline to deploy the built artifact to Kubernetes with a rolling deployment. | Demonstrates using the artifact produced by the build in a deployment stage. |
| **4. Continuous Deploy — Backend** | Deploy with a canary strategy, beginning with a manual approval and then replacing it with automated verification. | Shows controlled rollout, approval gates, and reduced release risk. |
| **5. Validate Release** | Generate traffic, observe the split between canary and stable instances, and see Harness assess release health. | Provides evidence for automated release validation and rollback decision-making. |
| **6. Governance — Policy as Code** | Write a policy requiring approvals in production pipelines, see a non-compliant pipeline blocked, and then fix it. | Demonstrates deterministic governance and reusable release controls. |
| **7. Governance — Advanced** | Write a policy that blocks a deployment at runtime when scans find critical vulnerabilities. | Shows security evidence being used as an automated release gate. |

### Workshop versus Rentokil's environment

The workshop runs in a Harness-hosted environment using Fortify, OWASP, Docker Hub, and a pre-built Kubernetes cluster. Checkmarx, Google Artifact Registry, and Cloud Run can fit into the same pipeline patterns, but their integration with Rentokil's code, triggers, artifact flow, and deployment targets is not proven by these labs alone.

The workshop also does not include the Bitbucket trigger, Rentokil's React and Java pipeline reuse scenario, ServiceNow change automation, nightly production scanning, or the complete regional promotion and freeze design.
