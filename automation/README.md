# Prospect workshop customization

Keep the base fork's `main` aligned with the upstream workshop. Each run creates a dedicated public repository named `<base-repository>-<prospect-slug>` with the customized workshop on its `main` branch, ready for the Workshop Library's Lab Org Repo URL setting. The customizer updates:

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

## One-time Actions credential

The default `GITHUB_TOKEN` can read the base repository but cannot create other repositories. Create a classic GitHub personal access token with `repo` and `workflow` scopes, then add it as an Actions secret named `WORKSHOP_PROVISIONING_TOKEN` on the base fork:

```bash
gh secret set WORKSHOP_PROVISIONING_TOKEN --repo <owner>/harness-devsecops-workshop
```

Paste the token when prompted. The secret remains only on the base repository and is not copied into generated prospect repositories. Use an expiration and revoke the token if it is no longer needed.

## Create a prospect workshop in GitHub

1. Enable Actions in the fork if GitHub prompts you to do so and add the provisioning secret described above.
2. Open **Actions > Customize workshop for a prospect > Run workflow**.
3. Select the base repository's `main` branch and enter the prospect details.
4. When the run finishes, open the dedicated repository linked in the run summary.

| Input | Example | Purpose |
| --- | --- | --- |
| Prospect display name | `Acme Corp` | Workshop banner and application branding |
| Prospect slug | `acme-corp` | Creates the public `harness-devsecops-workshop-acme-corp` repository |
| Docker repository | `acme/harness-workshop` | Image push and deployment artifact source |
| Git connector | `harness-devsecops` | Existing Harness Git connector identifier |
| Docker connector | `dockerhub` | Existing Harness Docker connector identifier |
| Logo URL | `https://example.com/acme.svg` | Optional public prospect logo |

The workflow deliberately rejects an existing prospect repository that already contains commits instead of overwriting it. An empty repository is accepted so a failed initial publication can be retried safely. Use a new slug for a new version. Older `prospect/<slug>` branches are retained only for history and are not used for new Workshop Library provisioning.

## Import into the Workshop Library

1. In the Workshop Library, clone the existing lab and open its **Repositories** tab.
2. Set **Lab Org Repo URL** to the generated repository in `organisation/repository` format, for example `youCanCallMeStevie/harness-devsecops-workshop-rentokil`.
3. Do not append `/blob/...`, `/tree/...`, or a branch name; the provisioner imports the customized `main` branch.
4. Save the custom lab and provision it with **Quickstart > Custom Labs**.
5. Confirm an attendee project receives the prospect banner, evaluation guidance, lab callouts, and branding from the generated repository's `README.md` and application source.

The dedicated repository replaces only the external lab guide. It does not modify the lab's Harness component or infrastructure Terraform repositories.

Before running the labs, confirm that the Harness project has the connectors entered above, access to the generated repository and Docker repository, and the templates, environments, infrastructure, policies, and variables referenced by the root `README.md`. In particular, verify `username`, `lab_subdomain`, and `lab_endpoint` with the workshop environment owner.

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
python3 automation/customize_workshop.py \
  --prospect "Acme Corp" \
  --docker-repository acme/harness-workshop \
  --git-connector harness-devsecops \
  --docker-connector dockerhub \
  --logo-url https://example.com/acme.svg \
  --evaluation-guide automation/prospects/acme-corp.md \
  --lab-callouts automation/prospects/acme-corp-labs.md

git diff --check
git diff
```

Review and test the changes before committing and pushing them to the `main` branch of a new public prospect repository. `--branch` defaults to `main`; omit `--logo-url` to retain the Harness logo, and omit the evaluation or lab-callout arguments when those prospect-specific sections are not needed. The local command customizes files only; repository creation and publication are handled by the GitHub Actions workflow or your own Git commands.

## Test

```bash
python3 -m unittest discover -s automation/tests -v
```
