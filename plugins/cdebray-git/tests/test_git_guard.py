import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).parent.parent / "hooks" / "git_guard.py"


class GitGuardTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True)

    def run_hook(self, command):
        payload = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(self.repo)}
        return subprocess.run(
            [sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True, text=True
        )

    def assert_blocked(self, *commands):
        for command in commands:
            with self.subTest(command=command):
                result = self.run_hook(command)
                self.assertEqual(result.returncode, 2)
                self.assertIn("Blocked by git-guard", result.stderr)

    def assert_allowed(self, *commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(self.run_hook(command).returncode, 0)

    def test_push_to_protected_branch(self):
        self.assert_blocked(
            "git push origin main",
            "git push",
            "git push origin HEAD",
            "git push origin HEAD:develop",
            "git push -f origin +main",
            "cd . && git push origin main; echo done",
            "git -C . push origin develop",
            "git status\ngit push origin main",
        )

    def test_push_of_feature_branch(self):
        self.assert_allowed(
            "git push -u origin feature/main",
            "git push origin feature/x && git log main",
            'echo "git push origin main"',
        )

    def test_bare_push_from_feature_branch(self):
        self.git("switch", "-q", "-c", "feature/x")
        self.assert_allowed("git push")

    def test_redirections_do_not_hide_the_branch(self):
        self.assert_blocked("git push origin 2>&1", "git push 2>/dev/null", "git push origin main>log")

    def test_push_all_and_tags(self):
        self.assert_blocked("git push --all", "git push --mirror origin")
        self.assert_allowed("git push --tags", "git push origin --tags")

    def test_combined_no_verify_flag(self):
        self.assert_blocked("git commit -nm x", "git commit -anm x")

    def test_project_config_sets_protected_branches(self):
        config = self.repo / ".claude" / "project.json"
        config.parent.mkdir()
        config.write_text(json.dumps({"git": {"base_branch": "staging", "prod_branch": "prod"}}))
        self.assert_blocked("git push origin staging", "git push origin prod")
        self.assert_allowed("git push origin develop")

    def test_no_verify(self):
        self.assert_blocked("git commit --no-verify -m x", "git commit -n -m x")
        self.assert_allowed('git commit -m "docs: explain --no-verify"')

    def test_secret_files(self):
        self.assert_blocked("git add .env", "git add config/.env.production", "git add a.pem b.py")
        self.assert_allowed("git add .env.example", 'git commit -m "chore: ignore .env"')

    def test_ai_attribution(self):
        trailer = "Co-Authored-By: Claude <noreply@anthropic.com>"
        self.assert_blocked(
            f'git commit -m "feat: x" -m "{trailer}"',
            f"git commit -m \"$(cat <<'EOF'\nfeat: x\n\n{trailer}\nEOF\n)\"",
            'gh pr create --body "Generated with [Claude Code]"',
            f'cd . && gh issue create --body "{trailer}"',
        )
        self.assert_allowed(
            'git commit -m "docs: update CLAUDE.md"',
            'git commit -m "feat: x" -m "Co-Authored-By: Jane <jane@example.com>"',
            f'grep -r "{trailer}" .',
        )

    def test_heredoc_commit_message(self):
        self.assert_allowed(
            "git commit -m \"$(cat <<'EOF'\nfix: don't run git push origin main\nEOF\n)\""
        )


if __name__ == "__main__":
    unittest.main()
