import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


WORKFLOW = Path(__file__).resolve().parents[1] / '.github/workflows/social-scheduler.yml'


class FeedbackWorkflowTests(unittest.TestCase):
    def run_step(self, event, schedule, failure=False):
        text = WORKFLOW.read_text()
        block = text.split('      - name: Sync Buffer feedback metrics\n', 1)[1].split('      - name:', 1)[0]
        script = block.split('        run: |\n', 1)[1]
        script = '\n'.join(line[10:] for line in script.splitlines())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'python').write_text('#!/bin/bash\nprintf \'{"ok":true}\\n\'\nexit ' + ('7' if failure else '0') + '\n')
            (root / 'python').chmod(0o700)
            # A delayed runner must never consult its wall clock for eligibility.
            (root / 'date').write_text('#!/bin/bash\nexit 99\n')
            (root / 'date').chmod(0o700)
            result = subprocess.run(['bash', '-e', '-c', script], cwd=root, env={**os.environ, 'PATH': str(root) + os.pathsep + os.environ['PATH'], 'SYNC_EVENT_NAME': event, 'SYNC_SCHEDULE': schedule, 'GITHUB_STEP_SUMMARY': str(root / 'summary')}, capture_output=True, text=True)
            artifact = (root / 'artifacts/metrics-sync.json').read_text()
            return result.returncode, artifact

    def test_daily_run_works_after_runner_delay(self):
        code, artifact = self.run_step('schedule', '45 6 * * *')
        self.assertEqual(code, 0)
        self.assertIn('"ok":true', artifact)

    def test_other_hour_defers(self):
        code, artifact = self.run_step('schedule', '45 0-5,7-23 * * *')
        self.assertEqual(code, 0)
        self.assertIn('deferred_to_daily_metrics_window', artifact)

    def test_manual_run_syncs(self):
        self.assertEqual(self.run_step('workflow_dispatch', '')[0], 0)
        self.assertIn('"ok":true', self.run_step('workflow_dispatch', '')[1])

    def test_failure_is_not_hidden_by_tee(self):
        self.assertEqual(self.run_step('schedule', '45 6 * * *', failure=True)[0], 7)

    def test_hourly_schedule_has_exactly_one_daily_slot(self):
        crons = re.findall(r'    - cron: "([^"]+)"', WORKFLOW.read_text())
        self.assertEqual(crons, ['45 6 * * *', '45 0-5,7-23 * * *'])
        covered = [6] + list(range(6)) + list(range(7, 24))
        self.assertEqual(sorted(covered), list(range(24)))


if __name__ == '__main__':
    unittest.main()
