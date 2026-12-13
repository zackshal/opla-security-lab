import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PrivilegedStagingContractTests(unittest.TestCase):
    def test_http_policy_staging_is_checked_before_install(self):
        source = (ROOT / "bin/security-http.sh").read_text(encoding="utf-8")
        self.assertIn("os.O_NOFOLLOW", source)
        self.assertIn("os.fstat(fd)", source)
        self.assertIn("info.st_nlink != 1", source)
        self.assertIn("os.replace(temporary, target)", source)
        self.assertIn("os.fsync(directory_fd)", source)


if __name__ == "__main__":
    unittest.main()
