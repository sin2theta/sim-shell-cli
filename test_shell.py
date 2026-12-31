import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest


SHELL = Path(__file__).with_name("shell.py")


def run_shell(commands, **kwargs):
    return subprocess.run(
        [sys.executable, str(SHELL)],
        input=commands,
        text=True,
        capture_output=True,
        **kwargs,
    )


class ShellTests(unittest.TestCase):
    def test_external_command_and_quoted_arguments(self):
        command = shlex.join([sys.executable, "-c", "import sys; print(sys.argv[1])", "hello world"])
        result = run_shell(f"{command}\nexit\n")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "hello world\n")

    def test_cd_changes_working_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            command = shlex.join([sys.executable, "-c", "import os; print(os.getcwd())"])
            result = run_shell(f"cd {shlex.quote(directory)}\n{command}\n")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), os.path.realpath(directory))

    def test_errors_do_not_end_the_session(self):
        result = run_shell("no-such-shell-command-12345\ncd /no-such-shell-directory-12345\nexit 7\n")
        self.assertEqual(result.returncode, 7)
        self.assertIn("command not found", result.stderr)
        self.assertIn("cd:", result.stderr)

    def test_syntax_error_and_exit_status(self):
        result = run_shell("'unterminated\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("No closing quotation", result.stderr)

    def test_invalid_exit_argument_keeps_session_running(self):
        result = run_shell("exit nope\nexit 3\n")
        self.assertEqual(result.returncode, 3)
        self.assertIn("numeric argument required", result.stderr)


if __name__ == "__main__":
    unittest.main()
