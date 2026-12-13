import io, json, os, sys, unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import flow_lint_lite as fl  # noqa: E402


def ids(wf):
    return sorted({x["id"] for x in fl.lint(wf)})


class Lite(unittest.TestCase):
    def load(self, name):
        with open(os.path.join(ROOT, "examples", name), encoding="utf-8") as fh:
            return json.load(fh)

    def test_good_workflow_passes(self):
        self.assertEqual(fl.lint(self.load("good-workflow.json")), [])

    def test_broken_workflow_finds_all_lite_checks(self):
        self.assertEqual(ids(self.load("broken-workflow.json")), ["N02", "N03", "N04", "N08", "N10"])

    def test_not_a_workflow(self):
        self.assertEqual(ids({"foo": 1}), ["N01"])

    def test_node_reference_syntax(self):
        wf = {"nodes": [{"name": "T", "type": "x.webhook", "parameters": {"a": "={{ $node['Gone'].json.x }}"}}], "connections": {}}
        self.assertIn("N08", ids(wf))

    def test_cli_exit_codes(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            bad = fl.main([os.path.join(ROOT, "examples", "broken-workflow.json")])
            good = fl.main([os.path.join(ROOT, "examples", "good-workflow.json")])
        self.assertEqual((bad, good), (1, 0))
        self.assertIn("Flow Lint Pro", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
