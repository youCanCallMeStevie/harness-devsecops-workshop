# Prospect workshop customization

Keep `main` aligned with the upstream workshop and use a separate `prospect/<slug>` branch for each customer. The customizer updates:

- Git and Docker connector identifiers in the lab instructions
- Docker image repository in the build and deployment labs
- Git branch in every pipeline and manifest instruction
- Workshop banner, application title, and initial service name
- Navigation logo when a public logo URL is supplied
- Prospect-specific evaluation guidance and success-criteria mapping when a matching profile exists
- Lab-level success-criteria callouts when a matching lab profile exists

It does not create Harness projects, connectors, templates, environments, policies, delegates, or project variables.

## One-time fork setup

Install and authenticate the [GitHub CLI](https://cli.github.com/), then run:

```bash
gh auth login
gh repo fork nikpapag/harness-devsecops-workshop --clone --default-branch-only
cd harness-devsecops-workshop
```

The clone's `origin` remote points to your fork and `upstream` points to the source repository. To update a clean base branch:

```bash
git fetch upstream
git switch main
git merge --ff-only upstream/main
git push origin main
```

## Create a prospect workshop in GitHub

1. Enable Actions in the fork if GitHub prompts you to do so.
2. Open **Actions > Customize workshop for a prospect > Run workflow**.
3. Select `main` and enter the prospect details.
4. When the run finishes, open the branch linked in the run summary.

| Input | Example | Purpose |
| --- | --- | --- |
| Prospect display name | `Acme Corp` | Workshop banner and application branding |
| Prospect slug | `acme-corp` | Creates the `prospect/acme-corp` branch |
| Docker repository | `acme/harness-workshop` | Image push and deployment artifact source |
| Git connector | `harness-devsecops` | Existing Harness Git connector identifier |
| Docker connector | `dockerhub` | Existing Harness Docker connector identifier |
| Logo URL | `https://example.com/acme.svg` | Optional public prospect logo |

The workflow deliberately rejects an existing prospect branch instead of force-pushing over it. Use a new slug for a new version. Prospect branches are self-contained and should not be merged into `main`.

Before running the labs, confirm that the Harness project has the connectors entered above, access to the fork and Docker repository, and the templates, environments, infrastructure, policies, and variables referenced by the root `README.md`. In particular, verify `username`, `lab_subdomain`, and `lab_endpoint` with the workshop environment owner.

## Add prospect evaluation guidance

Create `automation/prospects/<prospect-slug>.md` before running the workflow. When the slug matches, the workflow inserts that Markdown directly after the prospect banner and before the lab pre-read. If no matching profile exists, it generates the standard workshop without an evaluation section.

Use the profile to record:

- Agreed success criteria and the value the prospect needs to demonstrate
- The workshop labs that provide evidence for each criterion
- Gaps that remain for a demo, shortened POV, or full POV
- Differences between the Harness-hosted workshop and the prospect's environment
- How the prospect, its partner, and Harness will review the outcome

See [`prospects/rentokil.md`](prospects/rentokil.md) for a complete example. Keep criteria and coverage claims explicit: distinguish direct evidence from partial alignment and capabilities not covered by the seven labs.

To place criterion callouts beneath individual lab headings, also create `automation/prospects/<prospect-slug>-labs.md`. Use one `## Lab <number>` heading per callout; the customizer inserts each body after the matching lab heading and removes it cleanly if the workshop is regenerated without callouts.

```markdown
## Lab 1

> [!NOTE]
> **Success criterion 2 — Build once, promote.** This lab creates the image used by later deployment stages.

## Lab 2

> [!NOTE]
> **Success criterion 3 — Scan and evidence.** This lab produces security findings before release.
```

See [`prospects/rentokil-labs.md`](prospects/rentokil-labs.md) for all seven Rentokil callouts.

## Run locally

The same customization is available without GitHub Actions:

```bash
git switch main
git switch -c prospect/acme-corp
python3 automation/customize_workshop.py \
  --prospect "Acme Corp" \
  --branch prospect/acme-corp \
  --docker-repository acme/harness-workshop \
  --git-connector harness-devsecops \
  --docker-connector dockerhub \
  --logo-url https://example.com/acme.svg \
  --evaluation-guide automation/prospects/acme-corp.md \
  --lab-callouts automation/prospects/acme-corp-labs.md

git diff --check
git diff
```

Review and test the changes before committing and pushing the branch. Omit `--branch` to derive it from the prospect name, `--logo-url` to retain the Harness logo, and the evaluation or lab-callout arguments when those prospect-specific sections are not needed.

## Test

```bash
python3 -m unittest discover -s automation/tests -v
```
