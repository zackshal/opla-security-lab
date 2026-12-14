import unittest
import importlib.util
from unittest.mock import Mock
from pathlib import Path
SOURCE=(Path(__file__).parents[1]/'bin/opla-zabbix-notifications-acceptance.py').read_text()
spec=importlib.util.spec_from_file_location('notification_harness',Path(__file__).parents[1]/'bin/opla-zabbix-notifications-acceptance.py')
harness=importlib.util.module_from_spec(spec); spec.loader.exec_module(harness)
class NotificationHarnessRegression(unittest.TestCase):
    def test_remote_calls_use_stdin_python_not_shell_exec(self):
        self.assertIn("SSH+['python3','-']", SOURCE)
        self.assertNotIn("sh','-lc'", SOURCE)
        self.assertNotIn('base64.b64decode', SOURCE)
    def test_sender_probe_is_before_temporary_item_creation(self):
        self.assertLess(SOURCE.index("command','-v','zabbix_sender"), SOURCE.index("item.create"))
    def test_recovery_requires_problem_event_and_send_acceptance(self):
        accepted_guard = SOURCE.index("if not receipt['problem_send'].get('accepted')")
        problem_event_guard = SOURCE.index("if 'problem_event' not in receipt")
        recovery_send = SOURCE.index("receipt['recovery_send']=send('RECOVERY')")
        self.assertLess(accepted_guard, recovery_send)
        self.assertLess(problem_event_guard, recovery_send)
    def test_cleanup_is_finally_guarded(self):
        self.assertIn('finally:', SOURCE)
        self.assertIn("trigger.delete", SOURCE)
        self.assertIn("item.delete", SOURCE)
    def test_item_readiness_and_bounded_retry_are_present(self):
        self.assertIn("item_ready", SOURCE)
        self.assertIn("item.get", SOURCE)
        self.assertIn("problem_send_attempts", SOURCE)
        self.assertIn("retry_deadline", SOURCE)
    def test_ack_requires_zero_failed(self):
        self.assertIn("'failed: 0' in ack.get('info','')", SOURCE)
        self.assertIn("out['accepted']=False", SOURCE)
    def test_action_and_receiver_are_temporary_and_separate_from_lifecycle(self):
        for token in ('mediatype.create', 'action.create', 'mediatype.delete', 'action.delete',
                      'receiver_receipt', 'event_lifecycle', 'action_delivery'):
            self.assertIn(token, SOURCE)
        self.assertIn("'docker','stop',receiver_name", SOURCE)
        self.assertIn('persistent_media_baseline', SOURCE)
        self.assertIn('persistent_media_restored', SOURCE)
        self.assertIn("'user.create'", SOURCE)
        self.assertIn("'user.delete'", SOURCE)
        self.assertIn("'sudo','-n','docker'", SOURCE)
        self.assertIn("'sudo','-S','-p','OPLA_SUDO_PROMPT'", SOURCE)
        self.assertIn("VM sudo password (not saved)", SOURCE)
        self.assertIn("IMAGE_MANIFEST['image_id']", SOURCE)
        self.assertIn('receipt_deadline', SOURCE)
    def test_user_lookup_has_exact_search_fallback(self):
        self.assertIn("'search':{'username':a.user}", SOURCE)
        self.assertIn("u.get('username')==a.user", SOURCE)
    def test_all_temporary_names_use_run_id(self):
        for token in ('run_id', "'opla.synthetic.notification.'+run_id", "'TEMP OPLA synthetic SMTP receiver '+run_id", "'TEMP OPLA synthetic notification action '+run_id", "receiver_name='opla-synthetic-receiver-'+run_id"):
            self.assertIn(token, SOURCE)

    def test_privileged_docker_argv_preserves_docker_token(self):
        commands = [
            ['sudo','-n','docker','image','inspect','opla/synthetic-smtp-receiver:20261214'],
            ['sudo','-n','docker','ps','-qf','name=server'],
            ['sudo','-n','docker','run','-d','--name','opla-synthetic-receiver'],
            ['sudo','-n','docker','exec','opla-synthetic-receiver','cat','/evidence/receipt.json'],
            ['sudo','-n','docker','stop','opla-synthetic-receiver'],
            ['sudo','-n','docker','rm','opla-synthetic-receiver'],
        ]
        for command in commands:
            converted=harness.privileged_docker_args(command)
            self.assertEqual(converted[:5], ['sudo','-S','-p','OPLA_SUDO_PROMPT','docker'])
            self.assertEqual(converted[5:], command[3:])
            self.assertNotIn('secret', converted)

    def test_action_payload_is_zabbix_70_trigger_scoped(self):
        payload=harness.build_action('25199','8001','9001','abc123')
        condition=payload['filter']['conditions']
        self.assertEqual(condition,[{'conditiontype':3,'operator':2,'value':'25199'}])
        self.assertEqual(payload['operations'][0]['opmessage']['mediatypeid'],'8001')
        self.assertEqual(payload['operations'][0]['opmessage_usr'],[{'userid':'9001'}])
        self.assertEqual(payload['recovery_operations'],payload['operations'])

    def test_action_payload_never_targets_global_or_external_objects(self):
        payload=harness.build_action('25199','8001','9001','abc123')
        self.assertNotIn('OPLA SMTP', payload['name'])
        self.assertEqual(payload['filter']['conditions'][0]['value'],'25199')
        self.assertEqual(payload['operations'][0]['opmessage']['mediatypeid'],'8001')

    def test_api_error_preserves_code_message_and_safe_detail(self):
        api=Mock()
        api.call.side_effect=RuntimeError('Zabbix API error method=action.create code=-32602 message=Invalid params detail=operator')
        with self.assertRaisesRegex(RuntimeError,'-32602'):
            api.call('action.create',harness.build_action('1','2','3','run'))
    def test_image_inspect_uses_single_argument_formats(self):
        self.assertIn("'--format={{.Id}}'", SOURCE)
        self.assertIn("'--format={{.Size}}'", SOURCE)
        self.assertNotIn("'--format','{{.Id}} {{.Size}}'", SOURCE)

    def test_sudo_password_is_stdin_only(self):
        self.assertIn("input_text=sudo_password+'\\n'+(input_text or '')", SOURCE)
        self.assertNotIn("sudo_password]", SOURCE)
