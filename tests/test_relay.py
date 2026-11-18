import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('relay',ROOT/'deploy/relay/opla-smtp-relay.py')
relay=importlib.util.module_from_spec(spec); spec.loader.exec_module(relay)

class RelayTests(unittest.TestCase):
    def test_mailbox_ignores_esmtp_parameters(self):
        self.assertEqual(relay.mailbox('<student@example.org> SIZE=241'), 'student@example.org')
        self.assertEqual(relay.mailbox('<student@example.org>'), 'student@example.org')

if __name__=='__main__': unittest.main()
