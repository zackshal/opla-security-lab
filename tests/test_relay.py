import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('relay',ROOT/'deploy/relay/opla-smtp-relay.py')
relay=importlib.util.module_from_spec(spec); spec.loader.exec_module(relay)

class RelayTests(unittest.TestCase):
    def test_mailbox_ignores_esmtp_parameters(self):
        self.assertEqual(relay.mailbox('<shalash.z2005@gmail.com> SIZE=241'), 'shalash.z2005@gmail.com')
        self.assertEqual(relay.mailbox('<shalash.z2005@gmail.com>'), 'shalash.z2005@gmail.com')

if __name__=='__main__': unittest.main()
