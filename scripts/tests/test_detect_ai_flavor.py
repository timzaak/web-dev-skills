"""Offline regression checks for t-doc's language routing and verdicts."""

import importlib.util
import io
import json
import sys
import unittest
from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
spec = importlib.util.spec_from_file_location("gate", Path(__file__).parents[1] / "detect-ai-flavor.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class LanguageGate(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "doc.md"
        self.path.write_text("API reference " * 20, encoding="utf-8")
        self.zero = {"success": True, "data": {"isHuman": 80, "aiWords": 0, "textWords": 40}}

    def check(self, label, *args, prob="0.85", expected=0):
        out = io.StringIO()
        err = io.StringIO()

        def submit(url, *unused):
            if url == gate.ZERO_GPT["endpoint"]:
                return self.zero
            return {"event_id": "id"}

        stream = "data: " + json.dumps([label, prob])
        with patch.object(gate, "http_json", side_effect=submit) as post, \
                patch.object(gate, "http_stream", return_value=stream) as get, \
                patch("time.sleep"), redirect_stdout(out), redirect_stderr(err):
            code = gate.main([str(self.path), "--json", *args])
        self.assertEqual(code, expected, err.getvalue())
        self.post, self.get = post, get
        return json.loads(out.getvalue())[0]

    def test_routes(self):
        for lang, label, args in [("zh", "人类", []), ("en", "Human", ["--lang", "en"])]:
            record = self.check(label, "--site", "hf", *args)
            self.assertEqual(record["lang"], lang)
            url = self.post.call_args.args[0]
            self.assertTrue(url.endswith("/predict_" + lang))
            self.get.assert_called_once_with(url + "/id", 60.0)

    def test_language_mismatch(self):
        record = self.check("人类", "--lang", "en", expected=2)
        self.assertIn("error", record["hf"])

    def test_disagreement_and_uniform_failure(self):
        self.check("AI", "--lang", "en")
        self.zero["data"]["aiWords"] = 1
        self.check("Human", "--lang", "en", prob="0.84999", expected=1)
        self.check("AI", "--site", "both", expected=1)

    def test_partial_result_and_retry(self):
        self.zero = {"success": False}
        record = self.check("Human", "--lang", "en", expected=2)
        self.assertEqual(record["hf"]["label"], "Human")
        self.assertIn("error", record["zerogpt"])
        self.check("Human", "--lang", "en", "--site", "hf")

    def test_zero_words_cannot_pass_or_force_revision(self):
        self.zero["data"]["textWords"] = 0
        for score, label in [(100, "人类"), (25, "AI")]:
            self.zero["data"]["isHuman"] = score
            record = self.check(label, "--lang", "zh", "--site", "both", expected=2)
            self.assertIn("error", record["zerogpt"])
            self.assertEqual(record["zerogpt"]["isHuman"], score)
            self.assertEqual(record["hf"]["label"], label)

    def test_short(self):
        self.path.write_text("文" * 60, encoding="utf-8")
        self.check("AI", "--site", "both", expected=2)
        self.assertEqual(self.post.call_count, 1)
        self.path.write_text("short", encoding="utf-8")
        self.check("Human", "--lang", "en", expected=2)
        self.post.assert_not_called()

    def test_offline_markdown_and_line_numbers(self):
        self.path.write_text("""---
title: 本文将
---
# 本文将
本文将介绍 [导出](https://example.com)。
~~~sh
本文将
~~~
<!-- 本文将 -->
```md
本文将
```
词 | 说明
--- | ---
本文将 | 值
npm run 本文将
├── 本文将
这里讨论“本文将”和 `本文将`。
值得注意的是，保留事实。""", encoding="utf-8")
        record = self.check(None, "--site", "local")
        self.assertEqual([(h["line"], h["rule"]) for h in record["local"]], [(5, "staging"), (19, "filler")])
        self.post.assert_not_called()
        self.get.assert_not_called()

    def test_english_and_clean_prose(self):
        rows = [(1, "In this guide, we'll explain exports."), (3, "I hope this helps!"),
                (4, "Run the export again after changing the directory.")]
        self.assertEqual([h["line"] for h in gate.lint(rows, "en")], [1, 3])
        self.assertFalse(gate.lint(rows, "zh"))

    @patch.object(gate, "kyz_info", return_value={})
    def test_auto_single_advisory(self, info):
        record = self.check("AI")
        self.assertEqual(record["sites"], ["hf"])
        self.assertEqual(record["status"], "advisory")

    @patch.object(gate, "zhuque_configured", return_value=True)
    def test_zhuque(self, configured):
        self.assertEqual(gate.select_sites("auto", "zh"), ["hf", "zhuque"])
        self.assertEqual(gate.select_sites("auto", "en"), ["zerogpt", "hf"])
        for label, status in [(0, "pass"), (1, "revise"), (2, "advisory"), (4, "incomplete")]:
            response = {"status": "success", "segment_labels": [{"label": label, "text": "private"}]}
            with patch.object(gate, "zhuque_request", return_value=response):
                args = Namespace(site="zhuque", lang="zh", timeout=5)
                result = gate.inspect_file(self.path, args, ["zhuque"])
                self.assertEqual(result["status"], status)
                self.assertNotIn("private", json.dumps(result))

    @patch.object(gate, "kyz_proxy_token", return_value="mock-token")
    @patch.object(gate, "HTTPConnection")
    @patch.object(gate, "kyz_info", return_value={"unlocked": True, "proxy_listen": "127.0.0.1:8477"})
    def test_kyz_transport(self, info, connection, token):
        client = connection.return_value
        response = client.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"status":"success"}'
        gate.zhuque_request("test", 5)
        connection.assert_called_once_with("127.0.0.1", 8477, timeout=5)
        method, path, body, headers = client.request.call_args.args
        self.assertEqual((method, path), ("POST", "/v1/providers/zhuque-text/classify"))
        self.assertFalse(json.loads(body)["is_merge"])
        self.assertEqual(headers["Host"], "ai-gateway.edgeone.link")
        self.assertEqual(headers["x-kyz-proxy-token"], "mock-token")
        self.assertNotIn("Authorization", headers)
        for status in (302, 401, 429):
            response.status = status
            with self.assertRaisesRegex(RuntimeError, str(status)):
                gate.zhuque_request("test", 5)
        info.return_value["proxy_listen"] = "example.org:8477"
        with self.assertRaisesRegex(RuntimeError, "loopback"):
            gate.zhuque_request("test", 5)
        self.assertEqual(connection.call_count, 4)

    @patch.object(gate, "kyz_info", side_effect=RuntimeError("invalid config"))
    def test_kyz_error_keeps_other_results(self, info):
        record = self.check("人类", expected=2)
        self.assertTrue(record["hf"]["passed"])
        self.assertIn("local", record)
        self.assertEqual(record["zhuque"]["error"], "invalid config")

    def test_config_detection(self):
        rule = {"host": gate.ZHUQUE_HOST, "path_prefix": gate.ZHUQUE_PATH}
        with patch.object(gate, "kyz_info", return_value={"proxy": {"rules": [rule]}}):
            self.assertTrue(gate.zhuque_configured())
            rule["path_prefix"] = "/other"
            self.assertFalse(gate.zhuque_configured())

    def test_chunk_coverage(self):
        for length in (420, 421, 422, 620, 800, 1001, 2500):
            rows = [(1, "字" * length), (5, "End. " * 40)]
            parts = list(gate.chunks(rows))
            self.assertTrue(all(200 <= len(t) <= 420 for _, _, t in parts))
            self.assertEqual("".join("".join(t.split()) for _, _, t in parts), "字" * length + "End." * 40)
            self.assertEqual((parts[0][0], parts[-1][1]), (1, 5))

    def test_failed_file_does_not_hide_local_findings(self):
        self.path.write_text("本文将介绍导出功能。" * 100, encoding="utf-8")
        with patch.object(gate, "http_json", side_effect=TimeoutError("offline")) as post, \
                redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
            code = gate.main(["missing.md", str(self.path), "--site", "hf", "--json"])
        self.assertEqual(code, 2)
        records = json.loads(out.getvalue())
        self.assertEqual(records[1]["local"][0]["line"], 1)
        self.assertGreater(len(records[1]["chunks"]), 1)
        post.assert_called_once()

    def test_same_chunk_consensus_only(self):
        self.path.write_text("Text. " * 100, encoding="utf-8")
        args = Namespace(site="auto", lang="en", timeout=5)
        sites = gate.select_sites(args.site, args.lang)
        for votes, expected in [([True, False, False, True], "mixed"),
                                ([True, True, False, False], "revise"),
                                ([True] * 4, "pass")]:
            with patch.object(gate, "detect", side_effect=[{"passed": v} for v in votes]):
                result = gate.inspect_file(self.path, args, sites)
                self.assertEqual(result["status"], expected)

    def test_only_prose_sent(self):
        self.path.write_text("---\ntitle: hidden\n---\n> ~~~\n> hidden\n> ~~~\n"
                             + "Read [this](https://hidden) before starting. " * 10, encoding="utf-8")
        self.check("Human", "--lang", "en")
        for call in self.post.call_args_list:
            self.assertNotIn(b"hidden", call.args[1])
            self.assertIn(b"Read this", call.args[1])

    @patch.object(gate, "kyz_info", return_value={})
    def test_missing_key_and_empty_prose(self, info):
        self.check(None, "--site", "zhuque", expected=2)
        self.post.assert_not_called()
        self.path.write_text("~~~\nOnly code\n~~~", encoding="utf-8")
        result = self.check(None, expected=2)
        self.assertEqual(result["error"], "no prose found")
        self.post.assert_not_called()
