"""Tests for CLI interface."""
import os
import tempfile
import subprocess
import sys


class TestCLI:
    def test_cli_generates_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = os.path.join(tmpdir, "test.mid")
            result = subprocess.run(
                [sys.executable, "-m", "producer",
                 "--genre", "lo-fi",
                 "--tempo", "85",
                 "--key", "Cm",
                 "--duration", "10",
                 "-o", output],
                capture_output=True,
                text=True
            )
            assert result.returncode == 0
            assert os.path.exists(output)

    def test_cli_help(self):
        result = subprocess.run(
            [sys.executable, "-m", "producer", "--help"],
            capture_output=True,
            text=True
        )
        assert result.returncode == 0
        assert "genre" in result.stdout.lower()
