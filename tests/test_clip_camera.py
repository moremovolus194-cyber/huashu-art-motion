import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'engine'))
from clip_camera import camera_errors


class ClipCameraTests(unittest.TestCase):
    def test_valid_options(self):
        for spec in ({}, {'data': {}}, {'data': {'camera': None}},
                     {'data': {'camera': 'smooth'}}, {'data': {'camera': 'snap'}},
                     {'cues': [{'data': {'rect': [0, 0, 1, 1]}}]}):
            with self.subTest(spec=spec):
                self.assertEqual(camera_errors(spec), [])

    def test_misplaced_options(self):
        for spec, path in (({'camera': 'snap'}, 'camera:'),
                           ({'cues': [{'camera': 'snap'}]}, 'cues[0].camera:'),
                           ({'cues': [{}, {'data': {'camera': 'snap'}}]}, 'cues[1].data.camera:')):
            with self.subTest(spec=spec):
                self.assertEqual(len(camera_errors(spec)), 1)
                self.assertTrue(camera_errors(spec)[0].startswith(path))

    def test_invalid_values(self):
        for value in ('fast', '', 1, False, [], {}):
            with self.subTest(value=value):
                self.assertEqual(len(camera_errors({'data': {'camera': value}})), 1)

    def test_multiple_errors_are_reported(self):
        spec = {'camera': 'snap', 'data': {'camera': 'fast'},
                'cues': [{'camera': 'snap', 'data': {'camera': 'smooth'}}]}
        self.assertEqual(len(camera_errors(spec)), 4)

    def test_localize_rejects_invalid_camera_before_asset_lookup(self):
        from spec_assets import localize
        spec = {'camera': 'snap', 'cues': [{'image': 'missing.png'}]}
        allowed = set()
        with self.assertRaisesRegex(ValueError, 'camera'):
            localize(spec, Path('.'), allowed)
        self.assertEqual(allowed, set())

    def test_lint_rejects_misplaced_camera(self):
        import json
        import subprocess
        import tempfile
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            spec = Path(directory) / 'clip.json'
            spec.write_text(json.dumps({'grammar': 't2_keynote_ui', 'duration': 3,
                'camera': 'snap', 'cues': [{'at': 0, 'kind': 'title', 'text': 'Test'}]}))
            result = subprocess.run([sys.executable, str(root / 'scripts' / 'clip_lint.py'),
                                     str(spec)], capture_output=True, text=True,
                                     encoding='utf-8', env={**__import__('os').environ, 'PYTHONUTF8': '1'})
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn('spec.data.camera', result.stdout)


if __name__ == '__main__':
    unittest.main()
