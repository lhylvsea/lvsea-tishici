import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PackageContractTests(unittest.TestCase):
    def test_root_entrypoint_and_frontmatter(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("name: lvsea-tishici", text)
        self.assertIn("/lvsea-tishici", text)
        self.assertIn("$lvsea-tishici", text)

    def test_manifest_identity_and_governance(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "lvsea-tishici")
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(manifest["maturity_tier"], "governed")
        for field in ("review_due", "review_cadence", "release_gates"):
            self.assertTrue(manifest.get(field))

    def test_prompt_master_sync_preserves_safe_local_contract(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        sync = manifest["upstream_sync"]
        self.assertEqual(sync["prompt_master_reviewed_version"], "1.8.0")
        self.assertRegex(sync["prompt_master_reviewed_commit"], r"^[0-9a-f]{40}$")

        templates = (ROOT / "references/templates.md").read_text(encoding="utf-8")
        self.assertIn("Template E — Auditable Reasoning", templates)
        self.assertIn("Template M — Current Claude Task Brief", templates)
        self.assertNotIn("Template E — Chain of Thought", templates)
        self.assertNotIn("Before answering, think through this carefully", templates)

        patterns = (ROOT / "references/patterns.md").read_text(encoding="utf-8")
        self.assertIn("No audit contract for logic task", patterns)
        self.assertIn("Context rot on long sessions", patterns)
        self.assertNotIn("/rewind", patterns)

    def test_prompt_library_and_scene_routes_preserve_local_boundaries(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        sources = {item["name"]: item for item in manifest["additional_sources"]}
        self.assertRegex(sources["Luban-Labs/pp"]["reviewed_commit"], r"^[0-9a-f]{40}$")
        self.assertRegex(sources["wangmian0/prompt-opt"]["reviewed_commit"], r"^[0-9a-f]{40}$")

        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("提示词库", skill)
        self.assertIn("prompt-opt-routing.md", skill)
        self.assertIn("不扫描本机收藏目录", skill)
        self.assertIn("不执行", skill)

        library = (ROOT / "references/prompt-library-routing.md").read_text(encoding="utf-8")
        self.assertIn("1–3", library)
        self.assertIn("正文事实源", library)
        self.assertIn("不复制", library)
        self.assertIn("/pp", library)

        routing = (ROOT / "references/prompt-opt-routing.md").read_text(encoding="utf-8")
        for scene in ("排障 / 修 bug", "加功能", "重构", "调研 / 研究", "代码审查", "数据报告", "循环任务"):
            self.assertIn(scene, routing)
        self.assertIn("不超过 3 行", routing)
        self.assertIn("prompt-level", routing)

    def test_only_root_discoverable_skill_entrypoint(self):
        entrypoints = sorted(
            path.relative_to(ROOT).as_posix()
            for path in ROOT.rglob("SKILL.md")
            if ".git" not in path.parts and "__pycache__" not in path.parts
        )
        self.assertEqual(entrypoints, ["SKILL.md"])

    def test_dspy_is_a_routed_optional_dependency(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        source = next(item for item in manifest["additional_sources"] if item["name"] == "stanfordnlp/dspy")
        self.assertRegex(source["reviewed_commit"], r"^[0-9a-f]{40}$")
        requirement = (ROOT / "requirements-dspy.txt").read_text(encoding="utf-8")
        self.assertIn("dspy==" + source["reviewed_version"], requirement.splitlines())
        route = "references/dspy-optimization.md"
        self.assertIn(route, (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        guide = (ROOT / route).read_text(encoding="utf-8")
        for path in ("scripts/dspy_optimize.py", "evals/dspy-example.json"):
            self.assertIn(path, guide)
            self.assertTrue((ROOT / path).is_file())
        self.assertIn("--allow-lm", guide)
        self.assertIn("none by default", manifest["permissions"]["network"])

    def test_references_and_evaluation_fixtures_exist(self):
        for relative in (
            "USAGE.zh-CN.md",
            "references/templates.md",
            "references/patterns.md",
            "references/model-routing.md",
            "references/output-contract.md",
            "references/prompt-library-routing.md",
            "references/prompt-opt-routing.md",
            "references/lyra-method.md",
            "references/video-prompt-routing.md",
            "references/web-prompt-routing.md",
            "evals/trigger_cases.json",
            "reports/prior-art-research.md",
            "reports/creation-handoff.md",
        ):
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_video_prompt_route_preserves_layered_sources(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        usage = (ROOT / "USAGE.zh-CN.md").read_text(encoding="utf-8")
        route = (ROOT / "references/video-prompt-routing.md").read_text(encoding="utf-8")
        self.assertIn("video-prompt-routing.md", skill)
        self.assertIn("seedance-prompt", route)
        self.assertIn("realistic-video-prompting", route)
        self.assertIn("Seedance 2.0 的平台镜头语法优先", route)
        self.assertIn("zhouwei713/seedance-prompt", usage)
        self.assertIn("不代表已连接", usage)

        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        sources = {item["name"]: item for item in manifest["additional_sources"]}
        self.assertRegex(sources["Emily2040/seedance-2.0"]["reviewed_commit"], r"^[0-9a-f]{40}$")
        self.assertRegex(sources["zhouwei713/seedance-prompt"]["reviewed_commit"], r"^[0-9a-f]{40}$")

    def test_video_route_has_stability_budgets(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        route = (ROOT / "references/video-prompt-routing.md").read_text(encoding="utf-8")
        interface = (ROOT / "agents/interface.yaml").read_text(encoding="utf-8")
        for phrase in (
            "视频任务的减法门",
            "状态预算",
            "动作预算",
            "缺陷预算",
            "事件钉点",
            "未成年人主体与陪同者画面关系",
            "物理与时间门",
        ):
            self.assertIn(phrase, skill)
        for phrase in (
            "视频稳定性预算",
            "复制或瞬移",
            "主动作",
            "最多使用其中一个",
            "事件钉点预算",
            "画外陪同、不入镜",
            "WorkBuddy 或未知平台",
        ):
            self.assertIn(phrase, route)
        self.assertIn("stability-first budgets", interface)

    def test_web_html_preference_route(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        usage = (ROOT / "USAGE.zh-CN.md").read_text(encoding="utf-8")
        route = (ROOT / "references/web-prompt-routing.md").read_text(encoding="utf-8")
        interface = (ROOT / "agents/interface.yaml").read_text(encoding="utf-8")
        for phrase in ("Web/HTML", "web", "HTML", "网页", "网站"):
            self.assertIn(phrase, skill)
        for phrase in (
            "$CODEX_HOME/HTML/海洋哥web偏好提示词.md",
            "源码真源",
            "正式数据",
            "响应式",
            "静态",
            "浏览器",
            "不执行 Prompt",
        ):
            self.assertIn(phrase, route)
        self.assertIn("Web/HTML", usage)
        self.assertIn("Web/HTML", interface)

    def test_lyra_method_contract(self):
        text = (ROOT / "references/lyra-method.md").read_text(encoding="utf-8")
        for phrase in (
            "解构",
            "诊断",
            "开发",
            "交付",
            "详细模式",
            "基础模式",
            "你好！我是Lyra，你的AI提示优化师。",
        ):
            self.assertIn(phrase, text)

    def test_no_private_absolute_paths_in_runtime_files(self):
        pattern = re.compile(r"(?:C:\\Users\\|/Users/|/home/|-----BEGIN .*PRIVATE KEY-----)", re.I)
        for path in (ROOT / "SKILL.md", ROOT / "README.md", ROOT / "manifest.json"):
            self.assertIsNone(pattern.search(path.read_text(encoding="utf-8")), path.name)


if __name__ == "__main__":
    unittest.main()
