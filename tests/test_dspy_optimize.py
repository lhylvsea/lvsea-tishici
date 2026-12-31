import importlib.util
import io
import json
import sys
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
HAS_DSPY = importlib.util.find_spec("dspy") is not None
if HAS_DSPY:
    from dspy.lm15 import Message, Response, Usage

    sys.path.insert(0, str(ROOT / "scripts"))
    import dspy_optimize as optimizer


class LocalEngine:
    """Replace only the provider. DSPy still proposes, compiles and scores programs."""

    def __init__(self, original, revised):
        self.outputs = {"原始指令": original, "候选指令": revised}
        self.prompts = []

    def complete(self, request):
        prompt = request.messages[-1].parts[0].text
        self.prompts.append(prompt)
        if prompt.startswith("# 文本处理任务"):
            instruction = next(name for name in self.outputs if name in prompt)
            text = prompt.split("## 输入\n")[-1]
            result = self.outputs[instruction][text]
        else:
            result = ("[[ ## proposed_instruction ## ]]\n候选指令\n"
                      "[[ ## proposed_prefix_for_output_field ## ]]\nAnswer:\n"
                      "[[ ## completed ## ]]")
        return Response(id=None, model=request.model, message=Message.assistant(result),
                        finish_reason="stop", usage=Usage(input_tokens=0, output_tokens=0, total_tokens=0))


@unittest.skipUnless(HAS_DSPY, "Optional optimizer: install requirements-dspy.txt")
class DSPyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        optimizer.dspy.disable_logging()
        cls.addClassCleanup(optimizer.dspy.enable_logging)

    def setUp(self):
        self.data = {
            "instruction": "原始指令", "constraints": "只输出标签",
            "train": [{"input": "search", "expected": "训练答案"}],
            "validation": [{"input": name, "expected": "保留答案"} for name in ("a", "b", "c")],
        }

    def test_offline_compiles_examples_only(self):
        data = json.loads((ROOT / "evals/dspy-example.json").read_text(encoding="utf-8"))
        with patch.object(optimizer, "BudgetLM", side_effect=AssertionError("unexpected model")):
            result = optimizer.run(data)
        self.assertEqual(result["lm_calls"], 0)
        self.assertIsNone(result["validation"])
        self.assertEqual(result["prompt"].count("{{input}}"), 1)
        for row in data["train"]:
            self.assertIn(row["input"], result["prompt"])
        for row in data["validation"]:
            self.assertNotIn(row["input"], result["prompt"])

    def test_refuse_unauthorized_over_budget_and_overlapping_inputs(self):
        with patch.object(optimizer, "BudgetLM", side_effect=AssertionError("unexpected model")):
            for options in ({"allow_lm": True}, {"model": "local/test"},
                            {"model": "unqualified", "allow_lm": True},
                            {"model": "https://example.invalid", "allow_lm": True},
                            {"model": "local/test", "allow_lm": True, "max_calls": 12}):
                with self.assertRaises(optimizer.TaskError):
                    optimizer.run(self.data, **options)
            with self.assertRaisesRegex(optimizer.TaskError, "validation"):
                optimizer.run(dict(self.data, validation=[]), "local/test", allow_lm=True)
            self.data["validation"][0]["input"] = " search "
            with self.assertRaisesRegex(optimizer.TaskError, "重复"):
                optimizer.run(self.data, "local/test", allow_lm=True)

    def test_reject_invalid_fields_before_any_requests(self):
        for changes in ({"train": []}, {"model": "local/test"}, {"metric": "other"},
                        {"instruction": "{{input}}"}, {"instruction": "sk-" + "x" * 30},
                        {"metric": "json"}, {"train": [{"input": "missing label"}]}):
            with self.subTest(changes=changes), self.assertRaises(optimizer.TaskError):
                optimizer.run(dict(self.data, **changes))

    def search(self, original, revised):
        engine = LocalEngine(original, revised)
        with patch.object(optimizer, "BudgetLM", partial(optimizer.BudgetLM, engine=engine)):
            result = optimizer.run(self.data, "local/test", allow_lm=True, max_calls=13)
        self.assertEqual(result["lm_calls"], len(engine.prompts))
        self.assertEqual(len(engine.prompts), 13)
        for prompt in engine.prompts:
            self.assertNotIn("训练答案", prompt)
            self.assertNotIn("保留答案", prompt)
        self.assertEqual(sum("## 输入\na" in p for p in engine.prompts), 2)
        self.assertIn("只输出标签", result["prompt"])
        return result, engine

    def test_copro_exports_only_a_strict_holdout_improvement(self):
        original = dict.fromkeys(("search", "a", "b", "c"), "错")
        revised = dict(search="训练答案", a="保留答案", b="错", c="错")
        result, engine = self.search(original, revised)
        self.assertEqual(result["selected"], "candidate")
        self.assertEqual(result["validation"], {"total": 3, "baseline": 0, "candidate": 1, "regressions": 0})
        self.assertIn(result["prompt"].replace("{{input}}", "a"), engine.prompts)

    def test_model_failure_aborts_instead_of_scoring_as_incorrect(self):
        # DSPy's executor wraps the original error. Check the public failure contract.
        engine = LocalEngine({}, {"search": ""})
        source = io.TextIOWrapper(io.BytesIO(json.dumps(self.data).encode()))
        argv = ["dspy_optimize.py", "-", "--model", "local/test", "--allow-lm"]
        with patch.object(optimizer, "BudgetLM", partial(optimizer.BudgetLM, engine=engine)):
            with patch.object(sys, "argv", argv), patch.object(sys, "stdin", source):
                with patch("sys.stderr", new_callable=io.StringIO) as err, patch("sys.stdout", new_callable=io.StringIO) as out:
                    with self.assertRaises(SystemExit) as stopped:
                        optimizer.main()
        self.assertEqual(stopped.exception.code, 2)
        self.assertIn("未选用候选稿", err.getvalue())
        self.assertNotIn("训练答案", err.getvalue())
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(len(engine.prompts), 2)

    def test_no_promotion_on_tie_or_regression_even_if_total_increases(self):
        original = dict(search="错", a="保留答案", b="错", c="错")
        for revised in (dict(original, search="训练答案"),
                        dict(search="训练答案", a="错", b="保留答案", c="保留答案")):
            result, engine = self.search(original, revised)
            self.assertEqual(result["selected"], "baseline")
            self.assertIn("原始指令", result["prompt"])
            self.assertIn(result["prompt"].replace("{{input}}", "c"), engine.prompts)

    def test_json_metric_ignores_key_order_not_types_or_malformed_output(self):
        for row in self.data["train"] + self.data["validation"]:
            row["expected"] = '{"count":1,"ok":true}'
        original = dict.fromkeys(("search", "a", "b", "c"), "not-json")
        revised = dict.fromkeys(original, '{"ok":true, "count":1}')
        revised["b"] = '{"count":1,"ok":1}'
        self.data["metric"] = "json"
        result, _ = self.search(original, revised)
        self.assertEqual(result["validation"]["candidate"], 2)


if __name__ == "__main__":
    unittest.main()
