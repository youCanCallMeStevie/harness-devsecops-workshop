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

### How the workshop maps to the success criteria

| Success criterion | Evidence in the workshop | Remaining proof for Rentokil |
| --- | --- | --- |
| **1. One template, many teams** | Lab 2 demonstrates reusable security scan templates. | The seven labs do **not** show a second team reusing a React and Java pipeline by changing only variables. This remains a POV or demo item. |
| **2. Build once, promote** | Labs 1–3 establish one pipeline that builds an image and uses that artifact for deployment. | The workshop does not test the image in Test or promote that same digest through every Staging region. Multi-environment and multi-region promotion remain to be proven. |
| **3. Scan and evidence** | Lab 2 produces Fortify and OWASP findings in a unified view. Lab 7 uses a critical-vulnerability result in a runtime policy gate. | Checkmarx, SBOM generation and display, and the required gate on Rentokil code remain environment-specific proof items. |
| **4. Nightly view — stretch** | The security labs provide the scanning and results foundation. | A scheduled scan of a production branch and its nightly findings view are not included in the seven labs. |
| **5. Change record — stretch demo** | The pipeline provides stages and gates where change automation can be integrated. | Raising or updating a ServiceNow change record is not included in the workshop and requires a separate demo or POV. |
| **6. Regions in order** | Labs 4 and 6 demonstrate canary controls, manual approvals, automated verification, and policy-enforced production approvals. | Ordered Dev, Test, and multi-region Staging deployments, deployment schedules, and regional freeze windows are not configured in the workshop. |

In summary, Labs 1–3 demonstrate the foundation for building once and promoting a single artifact through one pipeline. Lab 2 covers scanning and evidence, while Labs 6 and 7 demonstrate deterministic release gates through policy. Labs 4 and 5 go further with canary releases and automated verification that support Rentokil's rollback requirements.

### Workshop versus Rentokil's environment

The workshop runs in a Harness-hosted environment using Fortify, OWASP, Docker Hub, and a pre-built Kubernetes cluster. Checkmarx, Google Artifact Registry, and Cloud Run can fit into the same pipeline patterns, but their integration with Rentokil's code, triggers, artifact flow, and deployment targets is not proven by these labs alone.

The workshop also does not include the Bitbucket trigger, Rentokil's React and Java pipeline reuse scenario, ServiceNow change automation, nightly production scanning, or the complete regional promotion and freeze design.

### Review and decision

At the end of the lab period, Rentokil, Infosys, and Harness review the success criteria together and choose one of three outcomes:

1. **Criteria met / confidence reached:** the workshop provides sufficient evidence and value; a full POV is not required.
2. **Criteria partly met:** run a shortened POV covering only what the lab could not show—for example, the Bitbucket trigger, Checkmarx and SBOM on Rentokil code, Cloud Run deployment through Google Artifact Registry, and any remaining ServiceNow, nightly-scan, or regional requirements.
3. **Criteria not met, or proof is required on Rentokil's own code:** proceed with the full POV defined for the evaluation.
