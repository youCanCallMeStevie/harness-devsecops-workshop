import subprocess
import sys
import tempfile
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "automation/customize_workshop.py"
TARGETS = (
    "README.md",
    "frontend-app/harness-webapp/src/app/home/home.component.ts",
    "frontend-app/harness-webapp/src/index.html",
    "frontend-app/harness-webapp/src/app/side-bar/side-bar.component.html",
)


class CustomizeWorkshopCliTest(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.repo = Path(self.temporary_directory.name)
        for target in TARGETS:
            destination = self.repo / target
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text((ROOT / target).read_text(encoding="utf-8"), encoding="utf-8")

    def tearDown(self):
        self.temporary_directory.cleanup()

    def run_customizer(self, *arguments, check=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--repo-root", str(self.repo), *arguments],
            capture_output=True,
            text=True,
        )
        if check and result.returncode:
            self.fail(f"Customizer failed:\nstdout: {result.stdout}\nstderr: {result.stderr}")
        return result

    def valid_arguments(self):
        return (
            "--prospect", "Acme & Sons",
            "--branch", "prospect/acme-sons",
            "--docker-repository", "acme/harness-lab",
            "--git-connector", "acme-github",
            "--docker-connector", "acme-dockerhub",
        )

    def test_customizes_instructions_and_branding(self):
        evaluation_guide = self.repo / "evaluation.md"
        evaluation_guide.write_text(
            "## Agreed success criteria\n\n1. Build once and promote the same image.\n",
            encoding="utf-8",
        )
        lab_callouts = self.repo / "labs.md"
        lab_callouts.write_text(
            "## Lab 1\n\n> **Criterion 2.** Build the image once.\n\n"
            "## Lab 7\n\n> **Criterion 3.** Gate on security evidence.\n",
            encoding="utf-8",
        )
        self.run_customizer(
            *self.valid_arguments(),
            "--logo-url", "https://example.com/logo.svg?x=1&y=2",
            "--evaluation-guide", str(evaluation_guide),
            "--lab-callouts", str(lab_callouts),
        )

        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertIn("# Acme & Sons | Harness DevSecOps Workshop", readme)
        self.assertEqual(readme.count("| Branch Name | <pre>`prospect/acme-sons`</pre>"), 5)
        self.assertIn("| Branch | <pre>`prospect/acme-sons`</pre>", readme)
        self.assertIn("| Repository Name | <pre>`acme-github`</pre>", readme)
        self.assertIn("| Repository | <pre>`acme-github`</pre>", readme)
        self.assertIn("| Docker Connector | acme-dockerhub |", readme)
        self.assertIn("| Docker Registry Connector | acme-dockerhub |", readme)
        self.assertIn("| Docker Repository | <pre>`acme/harness-lab`</pre>", readme)
        self.assertIn("| Image Path | <pre>`acme/harness-lab`</pre>", readme)
        self.assertNotIn("nikpap/harness-workshop", readme)
        self.assertNotIn("<pre>`main`</pre>", readme)
        self.assertIn("1. Build once and promote the same image.", readme)
        self.assertLess(readme.index("## Agreed success criteria"), readme.index("## Lab pre-read"))
        lab_one = readme.index("## Lab 1: Build")
        self.assertLess(lab_one, readme.index("<!-- prospect-lab-1 -->"))
        self.assertLess(readme.index("<!-- prospect-lab-1 -->"), readme.index("## Key Outcomes", lab_one))
        self.assertIn("Build the image once.", readme)
        self.assertIn("Gate on security evidence.", readme)
        self.assertLess(readme.index("## Lab 7:"), readme.index("<!-- prospect-lab-7 -->"))

        home = (self.repo / TARGETS[1]).read_text(encoding="utf-8")
        self.assertIn('serviceName= "Acme & Sons | Harness DevSecOps Workshop"', home)
        index = (self.repo / TARGETS[2]).read_text(encoding="utf-8")
        self.assertIn("<title>Acme &amp; Sons | Harness DevSecOps Workshop</title>", index)
        sidebar = (self.repo / TARGETS[3]).read_text(encoding="utf-8")
        self.assertIn('src="https://example.com/logo.svg?x=1&amp;y=2"', sidebar)
        self.assertIn('alt="Acme &amp; Sons logo"', sidebar)
        self.assertIn('style="height: 48px; width: auto; max-width: 240px; object-fit: contain;"', sidebar)

    def test_derives_branch_and_retains_default_logo(self):
        self.run_customizer(
            "--prospect", "Acme & Sons",
            "--docker-repository", "acme/harness-lab",
        )
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertIn("Use the `prospect/acme-sons` branch", readme)
        self.assertNotIn("<!-- prospect-evaluation -->", readme)
        self.assertNotIn("<!-- prospect-lab-", readme)
        sidebar = (self.repo / TARGETS[3]).read_text(encoding="utf-8")
        self.assertIn('alt="Harness logo"', sidebar)

    def test_can_update_an_existing_customization(self):
        self.run_customizer(*self.valid_arguments())
        self.run_customizer(
            "--prospect", "Acme Updated",
            "--branch", "prospect/acme-sons",
            "--docker-repository", "acme/updated-lab",
            "--git-connector", "updated-github",
            "--docker-connector", "updated-dockerhub",
        )
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readme.count("<!-- prospect-customization -->"), 1)
        self.assertIn("# Acme Updated | Harness DevSecOps Workshop", readme)
        self.assertNotIn("acme/harness-lab", readme)
        self.assertIn("acme/updated-lab", readme)

    def test_replaces_and_removes_evaluation_guidance(self):
        evaluation_guide = self.repo / "evaluation.md"
        evaluation_guide.write_text(
            "## First evaluation\n\n| Branch | <pre>`profile-example`</pre> | Profile table |\n",
            encoding="utf-8",
        )
        self.run_customizer(*self.valid_arguments(), "--evaluation-guide", str(evaluation_guide))
        evaluation_guide.write_text("## Updated evaluation\n", encoding="utf-8")
        self.run_customizer(*self.valid_arguments(), "--evaluation-guide", str(evaluation_guide))
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readme.count("<!-- prospect-evaluation -->"), 1)
        self.assertIn("## Updated evaluation", readme)
        self.assertNotIn("## First evaluation", readme)

        self.run_customizer(*self.valid_arguments())
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("<!-- prospect-evaluation -->", readme)
        self.assertNotIn("## Updated evaluation", readme)

    def test_replaces_and_removes_lab_callouts(self):
        lab_callouts = self.repo / "labs.md"
        lab_callouts.write_text("## Lab 1\n\n> First callout.\n", encoding="utf-8")
        self.run_customizer(*self.valid_arguments(), "--lab-callouts", str(lab_callouts))
        lab_callouts.write_text("## Lab 1\n\n> Updated callout.\n", encoding="utf-8")
        self.run_customizer(*self.valid_arguments(), "--lab-callouts", str(lab_callouts))
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readme.count("<!-- prospect-lab-1 -->"), 1)
        self.assertIn("Updated callout.", readme)
        self.assertNotIn("First callout.", readme)
        stable_readme = readme
        self.run_customizer(*self.valid_arguments(), "--lab-callouts", str(lab_callouts))
        self.assertEqual((self.repo / "README.md").read_text(encoding="utf-8"), stable_readme)

        self.run_customizer(*self.valid_arguments())
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("<!-- prospect-lab-", readme)
        self.assertNotIn("Updated callout.", readme)

    def test_invalid_input_does_not_modify_files(self):
        original = {target: (self.repo / target).read_bytes() for target in TARGETS}
        empty_guide = self.repo / "empty.md"
        empty_guide.write_text("", encoding="utf-8")
        unknown_lab = self.repo / "unknown-lab.md"
        unknown_lab.write_text("## Lab 99\n\n> Unknown lab.\n", encoding="utf-8")
        invalid_cases = (
            ("--docker-repository", "missing-namespace"),
            ("--docker-repository", "acme/workshop:latest"),
            ("--git-connector", "invalid|connector"),
            ("--docker-connector", "invalid connector"),
            ("--branch", "invalid..branch"),
            ("--logo-url", "javascript:alert(1)"),
            ("--evaluation-guide", str(empty_guide)),
            ("--lab-callouts", str(empty_guide)),
            ("--lab-callouts", str(unknown_lab)),
        )
        for argument, invalid_value in invalid_cases:
            with self.subTest(argument=argument, value=invalid_value):
                arguments = list(self.valid_arguments())
                if argument in arguments:
                    arguments[arguments.index(argument) + 1] = invalid_value
                else:
                    arguments.extend((argument, invalid_value))
                result = self.run_customizer(*arguments, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("error:", result.stderr)
                for target, content in original.items():
                    self.assertEqual((self.repo / target).read_bytes(), content)

    def test_unexpected_upstream_format_does_not_modify_files(self):
        readme_path = self.repo / "README.md"
        original = readme_path.read_text(encoding="utf-8")
        readme_path.write_text(original.replace("| Image Path |", "| Removed Image Path |"), encoding="utf-8")
        before = {target: (self.repo / target).read_bytes() for target in TARGETS}
        result = self.run_customizer(*self.valid_arguments(), check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("upstream workshop format may have changed", result.stderr)
        for target, content in before.items():
            self.assertEqual((self.repo / target).read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
