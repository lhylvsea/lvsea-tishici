# lvsea-tishici

> 把一段粗略目标、需求或已有 Prompt，生成可直接复制给目标 AI 的工程化提示词。

`lvsea-tishici` 是中文优先的 Agent Skill。它吸收了 [nidhinjs/prompt-master](https://github.com/nidhinjs/prompt-master) 的目标工具路由、9 维意图抽取、失败模式诊断、上下文记忆块和代理停止条件，并结合 Lyra 的“解构—诊断—开发—交付”超级顾问流程、详细/基础模式、[Luban-Labs/pp](https://github.com/Luban-Labs/pp) 的手动 Prompt 库索引路由、[wangmian0/prompt-opt](https://github.com/wangmian0/prompt-opt) 的场景化 Prompt 优化，以及 `lvsea-zao-skill` 的可评测、可移植、可治理发布流程交付。涉及视频生成时，它还通过联合路由补充 Seedance 2.0 的镜头结构与真实视频素材设计规则。

## 安装

```bash
npx skills add lhylvsea/lvsea-tishici --skill lvsea-tishici --global --copy -y
```

安装后重新加载 Agent 客户端，再使用 `/lvsea-tishici` 或 `$lvsea-tishici` 显式触发。

## 用 DSPy 自动优化提示词（可选）

日常改写仍走 Lyra，不安装 DSPy 也能使用。要反复处理同类文本，可以提供一条原始指令和一组带标准答案的样例：

> $lvsea-tishici 用 DSPy 离线编排包内工单分类样例，给我可复制的提示词，不调用模型。

使用独立的 Python 3.10–3.15 环境，在 Skill 根目录运行：

```bash
python -m pip install -r requirements-dspy.txt
python scripts/dspy_optimize.py evals/dspy-example.json --json
```

默认用 **LabeledFewShot** 选取最多 3 个示例，返回带 `{{input}}` 的提示词，不调用模型、不宣称提分。需要自动改写并验证时，按[样例优化说明](references/dspy-optimization.md)准备独立验证集，明确授权模型、发送范围和预算后使用 **COPRO**。只有候选多答对至少一条、且原来答对的全都保留时才替换基线，否则保留原稿。支持文本精确匹配和 JSON 比较。

脚本只输出到终端。使用前先脱敏；离线稿会包含训练示例，模型评测会向指定服务发送指令和样例输入并可能计费。不要把凭据写进文件、命令行或提示词。

## 你可以这样说

- “/lvsea-tishici 把下面的制造现场安全培训想法，生成适合 Claude 的中文工程化提示词。”
- “$lvsea-tishici 把这个需求改成 Cursor 可执行的提示词，只允许修改 `src/auth.ts`。”
- “/lvsea-tishici 为 Midjourney 生成一张非金属矿工厂夜景图的提示词，保留工业真实感。”
- “$lvsea-tishici 优化这段已有 Prompt，保留原意，修复输出格式不稳定和事实臆造问题。”
- “$lvsea-tishici 从提示词库里帮我挑 1–3 个适合做代码审查的场景，再输出可复制 Prompt，不要执行。”
- “/lvsea-tishici 把这个排障草稿按场景模板打磨成正式任务书，只列出最多 3 行改动说明。”
- “详细，使用 ChatGPT — 把下面的研究目标改成可执行的提示词，并先问我关键问题。”
- “基础，使用 Claude — 快速优化这段客服回复 Prompt，直接给我可复制版本。”
- “$lvsea-tishici 使用 Seedance 生成 15 秒海滩视频提示词，加入镜头、现场声音和真实手机随拍感。”
- “/lvsea-tishici 把人物参考图改成 Seedance I2V Prompt，只改变动作和光线，保持身份与服装一致。”
- “$lvsea-tishici 为 Kling 生成纪录片感视频提示词，保留设备缺陷和非完美事件，不虚构平台参数。”

没有指定工具时，会优先生成平台中立的通用大模型 Prompt；只有工具语法或能力会明显改变结果时才追问关键缺口。只激活 Skill 而不提供任务时，会显示 Lyra 的固定欢迎消息。

## Lyra 工作方式

1. **解构**：抽取任务、目标 AI、输入、上下文、输出、约束、受众、成功标准和示例。
2. **诊断**：检查歧义、完整性、复杂度、平台能力和事实边界。
3. **开发**：按创意、技术、教育或专业任务选择角色、模板、示例和限制。
4. **交付**：输出可直接复制的 Prompt；详细模式可附有限的改进说明，基础模式快速交付。

详细模式只会围绕会改变结果的缺口集中提出 2 至 3 个问题；基础模式使用安全默认值或占位符，不为小细节停顿。完整规则见 [`references/lyra-method.md`](references/lyra-method.md)。

## 输出特点

1. 从任务、工具、输入、上下文、格式、约束、受众、成功标准和示例九个维度收敛需求。
2. 根据任务类型选择最小充分结构，不把框架名称暴露给最终 Prompt。
3. 将“专业”“高质量”“做得好”等模糊词改成可执行、可检查的要求。
4. 对代码代理增加文件范围、禁止动作、停止条件和验收标准。
5. 对事实、引用、图像、视频、推理原生模型和敏感凭据使用相应安全边界。
6. 默认只交付一份带标题的可复制 Markdown Prompt，不附加无关解释；详细模式按任务复杂度补充有限的变更说明、应用技术和使用建议。
7. 对显式优化请求先判定排障、加功能、重构、调研、审查、数据报告或循环任务场景；对提示词库请求先做手动索引路由，再处理用户提供的正文。
8. 对 ChatGPT、Claude、Gemini、推理原生模型和其他工具分别适配，不把“展示思维链”写入不兼容的目标 Prompt。
9. 视频任务由 `references/video-prompt-routing.md` 统一协调：Seedance 专项规则与真实感素材规则分层加载，默认先执行道具状态、动作数量、主体尺度、镜头路径、设备缺陷、事件时间钉点和物理因果的稳定性预算，冲突时优先目标平台语法、用户原意和安全边界。

## 本地验证

维护者验证 DSPy 分支时须在同一个 Python 环境安装 `requirements-dspy.txt`。未安装时普通 Skill 可独立使用，但模型适配测试会标为跳过，不能据此宣称通过 DSPy 验收。在仓库根目录执行：

```bash
python scripts/validate_skill.py .
python scripts/trigger_eval.py . --cases evals/trigger_cases.json --output reports/trigger-eval.json
python scripts/export_skill_ir.py . --output reports/skill-ir.json
python scripts/context_sizer.py . --output reports/context-budget.json
python scripts/release_check.py . --phase local --run-tests --output reports/release-local.json
```

发布前先做只读检查：

```bash
python scripts/publish_skill.py . --dry-run --github-user lhylvsea --repo-name lvsea-tishici
```

完整发布使用功能分支、Pull Request、版本化 Release、公开发现和干净安装门禁：

```bash
python scripts/publish_skill.py . --github-user lhylvsea --repo-name lvsea-tishici
```

## 前置条件

- [ ] Python 3.9+：`python --version`
- [ ] Node.js 与 npx：`node --version && npx --version`
- [ ] Git：`git --version`
- [ ] 发布到 GitHub 时已登录：`gh auth status`
- [ ] 允许访问公开 GitHub、skills.sh 和 SkillsMP（仅用于先例研究或发布验证）
- [ ] 需要真实模型实跑或人工盲评时，已单独准备目标平台和审批；本 Skill 不生成凭据

## 重要边界

- 包结构、触发 fixture、Skill IR 和本地门禁不能证明任何模型上的实际输出质量；没有 provider 实跑或人工评审时，报告保留 `missing evidence`。
- 上游仓库的安装量、stars 和维护时间不是质量评分，不会合并成“最佳 Skill”结论。
- 远程材料只做元数据和公开源码审阅；不执行未经审查的第三方安装器、hook 或脚本。
- 不内置 `pp` 的 `/pp` 插件入口、`prompt-opt` 的 `prompt-level` 被动钩子、安装器、状态文件或第三方 Prompt 正文；本 Skill 继续只在显式触发后生成 Prompt，不直接执行。
- 发布、PR、Release、`npx skills add` 和本地安装同步会改变外部状态，只在用户明确要求时执行。
- 公开仓库不应包含 Token、Cookie、私有附件、原始私人对话、内部源材料或本机绝对路径。
- `zhouwei713/seedance-prompt` 的 frontmatter 名称是 `realistic-video-prompting`，它作为真实感补充层使用，不覆盖 `Emily2040/seedance-2.0` 的 `seedance-prompt`。
- 联合路由只生成 Prompt，不连接视频 Provider、不消耗额度，也不证明 WorkBuddy 或其他平台的实际生成效果；真实效果需要单独实跑和人工复核。
- 视频真实感不是设备缺陷越多越好：未明确要求时，10–15 秒单镜头默认不加道具，确有主题价值时才保留一个简单道具；同时只保留一个主动作、最多两个轻微设备缺陷，并把主动设备事件绑定到具体时间阶段。输出前会删除超预算的并列事件、主体过小却要求脸部细节的冲突、矛盾光线和无因果物理变化。

## Troubleshooting

| 问题 | 处理 |
|---|---|
| Skill 不触发 | 确认使用 `/lvsea-tishici` 或 `$lvsea-tishici`，并重启 Agent 客户端。 |
| 想先澄清再优化 | 使用 `详细，使用[目标 AI] — [原始请求]`；只会询问会改变结果的 2 至 3 个问题。 |
| 想快速拿结果 | 使用 `基础，使用[目标 AI] — [原始请求]`；缺失信息会用安全占位符或默认值处理。 |
| 目标工具不明确 | 直接补充“目标工具：Claude / GPT / Cursor / Midjourney”等；通用任务会默认平台中立。 |
| `No valid skills found` | 运行 `python scripts/validate_skill.py .`，检查根目录只有一个 `SKILL.md` 且 frontmatter 完整。 |
| 触发过宽或过窄 | 修改 `SKILL.md` 的 description 和 `evals/trigger_cases.json`，重新运行 `trigger_eval.py`。 |
| 发布门禁失败 | 读取对应 gate；修复后提升版本号，不要直接推送默认分支或复用已发布版本。 |
| 本地通过但安装失败 | 发布后运行 `npx skills add lhylvsea/lvsea-tishici --list`，再用全新临时目录验证。 |

## 来源与致谢

这是独立整合实现，不是上游仓库的整库镜像：

- [nidhinjs/prompt-master](https://github.com/nidhinjs/prompt-master)：目标工具路由、模板库、失败模式和安全提示词原则；其公开代码按 MIT 许可证保留必要声明。
- [stanfordnlp/dspy](https://github.com/stanfordnlp/dspy)：通过 Python 包调用 LabeledFewShot 和 COPRO，不复制框架源码。
- [Luban-Labs/pp](https://github.com/Luban-Labs/pp)：手动 Prompt 库索引、候选路由、正文事实源和不代编空白模板的机制；仅作语义适配。
- [wangmian0/prompt-opt](https://github.com/wangmian0/prompt-opt)：场景判定、字段骨架、意图保真和显式优化后的停机边界；仅作语义适配。
- [Emily2040/seedance-2.0](https://github.com/Emily2040/seedance-2.0)：Seedance 2.0 的模式、镜头、参考素材角色、连续性和反 Slop 规则；仅作视频专项路由来源。
- [zhouwei713/seedance-prompt](https://github.com/zhouwei713/seedance-prompt)：真实素材来源身份、设备缺陷、非完美事件、现场音频和一致性结构；运行时名称为 `realistic-video-prompting`。
- [getsentry/skills prompt-optimizer](https://github.com/getsentry/skills/tree/main/skills/prompt-optimizer)：合约优先、评测集、上下文清单和残余风险记录的设计启发。
- [joeseesun/qiaomu-meta-skill](https://github.com/joeseesun/qiaomu-meta-skill) 与 [yaojingang/yao-meta-skill](https://github.com/yaojingang/yao-meta-skill)：`lvsea-zao-skill` 的上游方法来源。
- 维护者提供的 Lyra 中文提示词材料：四步方法、详细/基础模式、平台适配、响应格式和固定欢迎消息；已按本 Skill 的安全与平台边界适配，不是外部代码镜像。

## Web/HTML 条件分支

显式调用 `/lvsea-tishici` 或 `$lvsea-tishici` 时，如果同一请求出现 `web`、`html`、`网页` 或 `网站`，会在既有 Lyra 和提示词工程规则上叠加 `references/web-prompt-routing.md`。该分支优先要求目标 Agent 锁定源码真源、正式数据和运行实例，并补齐响应式 UI、持久化、权限、备份、缓存、浏览器渲染和分层验收；输出仍是 Prompt-only，不执行网页任务。

本地若可读，可选加载 `$CODEX_HOME/HTML/海洋哥web偏好提示词.md` 作为只读个人偏好层。它不覆盖当前项目现场，不会把临时地址、端口、凭据或私人路径带入公开 Prompt；没有该文件时使用包内 Web 基线。

Web 示例：

- `$lvsea-tishici 为本地网页管理系统生成提示词，先锁定源码真源、正式数据和响应式验收`
- `/lvsea-tishici 把单文件 HTML 仪表盘改成手机和桌面都能操作的 Prompt`
- `$lvsea-tishici 修复本地 Web 系统的正式数据持久化提示词，加入备份、审计和未知值不等于零`
- `/lvsea-tishici 为网站部署验收生成提示词，区分 file://、HTTP、缓存、后端重启和真实浏览器证据`

## License

MIT。上游 Prompt Master 的版权与许可说明见 [LICENSE](LICENSE)，本包的整合与新增内容见 [NOTICE.md](NOTICE.md)。
