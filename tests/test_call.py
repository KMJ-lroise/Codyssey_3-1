import io
import json
import os
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch
from urllib.error import HTTPError

from src import call_once as app


class CallTests(unittest.TestCase):
    def run_case(self, code, body, key="test-only-value"):
        out = io.StringIO()
        with patch.dict(os.environ, {"AI_API_KEY": key}), redirect_stdout(out), \
                redirect_stderr(out), patch.object(app.request, "build_opener") as build:
            send = build.return_value.open
            if code == 200:
                stream = io.BytesIO(body.encode())
                stream.code = code
                send.return_value = stream
            elif code:
                send.side_effect = HTTPError(app.URL, code, "", {}, io.BytesIO(body.encode()))
            else:
                send.side_effect = TimeoutError()
            status = app.main()
            if key:
                send.assert_called_once()
                req = send.call_args.args[0]
                self.assertEqual(req.get_header("X-goog-api-key"), key)
                self.assertNotIn(key, req.full_url)
                self.assertEqual(json.loads(req.data)["contents"][0]["parts"][0]["text"], app.PROMPT)
                self.assertNotIn(key, out.getvalue())
            else:
                build.assert_not_called()
            return status, out.getvalue()

    def test_missing(self):
        self.assertEqual(self.run_case(None, "", "")[0], 2)

    def test_success(self):
        body = '{"text": "연습", "usageMetadata": {}}'
        status, output = self.run_case(200, body)
        self.assertEqual(status, 0)
        self.assertIn("HTTP 200\n" + body, output)

    def test_errors(self):
        for code in (401, 403, 429):
            status, output = self.run_case(code, '{"error":"mock"}')
            self.assertEqual(status, 1)
            self.assertIn(f'HTTP {code}\n{{"error":"mock"}}', output)

    def test_timeout(self):
        self.assertEqual(self.run_case(None, "")[0], 1)

    def test_echo(self):
        self.assertEqual(self.run_case(200, "test-only-value")[0], 1)
