import json
import unittest
from unittest.mock import patch
import review as m


class Tests(unittest.TestCase):
    def setUp(self):
        self.data = m.load("spark.json")
        self.state = m.start(self.data["plan"])
        self.row = self.data["rounds"][1]

    def submit(self):
        m.submit(self.state, self.row["evidence"], "test",
                 lambda x: self.row["reviews"][x["role"]])

    def test_replays(self):
        for name, status in [("spark", "stopped"), ("healthcare", "decision")]:
            data = m.load(name+".json")
            self.assertEqual(data["plan"], m.load(name+"-plan.json"))
            self.state = m.start(data["plan"])
            for self.row in data["rounds"]:
                self.submit()
                if "action" in self.row:
                    m.decide(self.state, self.row["action"], self.row["reason"])
            self.assertEqual(self.state["status"], status)

    def test_no_skip(self):
        with self.assertRaises(ValueError):
            m.decide(self.state, "approve", "skip")
        self.submit()
        with self.assertRaises(ValueError):
            self.submit()
        m.decide(self.state, "approve", "proceed")
        self.assertEqual(self.state["i"], 1)

    def test_each_veto(self):
        role = self.row["reviews"]["Spark maintainer"]
        for field, bad in [("score", 6), ("drift", True), ("block", True)]:
            with patch.dict(role, {field: bad}):
                self.submit()
                with self.assertRaises(ValueError):
                    m.decide(self.state, "approve", "ignore")
                m.decide(self.state, "revise", "fix")
        self.assertEqual(self.state["i"], 0)

    def test_fail_closed(self):
        for field, bad in [("score", True), ("score", 11), ("quote", "made up"),
                           ("drift", "false"), ("finding", "")]:
            with patch.dict(self.row["reviews"]["Spark maintainer"], {field: bad}):
                with self.assertRaises(ValueError):
                    self.submit()
        self.assertEqual(self.state["history"], [])

    def test_stop(self):
        self.submit()
        m.decide(self.state, "stop", "enough")
        with self.assertRaises(ValueError):
            self.submit()

    @patch.dict("os.environ", OPENAI_API_KEY="a", ANTHROPIC_API_KEY="b",
                COMPAT_URL="http://localhost:8000/v1", COMPAT_KEY="")
    @patch("review.urlopen")
    def test_adapters(self, request):
        for provider in ("openai", "claude", "compat"):
            result = ({"content":[{"type":"text","text":"{}"}]} if provider == "claude"
                      else {"choices":[{"message":{"content":"{}"}}]})
            request.return_value.__enter__.return_value.read.return_value = json.dumps(result)
            self.assertEqual(m.ask(provider, "model", "instructions", {}), {})
            req = request.call_args.args[0]
            self.assertEqual(json.loads(req.data)["model"], "model")
            if provider == "compat":
                self.assertFalse(req.has_header("Authorization"))
