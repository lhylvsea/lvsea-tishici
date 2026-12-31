# Notice

`scripts/dspy_optimize.py` 通过可选依赖调用 [DSPy](https://github.com/stanfordnlp/dspy)（[MIT](https://github.com/stanfordnlp/dspy/blob/3.5.1/LICENSE)），不内嵌上游源码、模型或权重。DSPy 及其依赖各自适用原许可。

本包由 `lhylvsea` 独立整合，新增中文触发、Lyra“解构—诊断—开发—交付”模式、详细/基础运行路径、输出契约、模型路由、治理元数据、评测夹具和发布门禁。

Lyra 模式的四步方法、响应模板与必需欢迎消息根据维护者在 2026-10-07 提供的中文提示词材料适配实现；该材料不是外部代码镜像，已按本包的安全、事实和平台兼容边界进行改写。

`references/templates.md` 与 `references/patterns.md` 基于 [nidhinjs/prompt-master](https://github.com/nidhinjs/prompt-master) 的公开文件整理并保留其 MIT 许可要求；版权归原作者 Nidhin Joseph Nelson。其余新增内容按本仓库附带的 MIT 许可发布。

`references/prompt-library-routing.md` 基于 [Luban-Labs/pp](https://github.com/Luban-Labs/pp) 的公开索引与路由机制进行语义适配；该来源按 MIT 许可证发布，版权归 Luban Labs。未复制其第三方 Prompt 正文、插件安装器或直接执行逻辑。

`references/prompt-opt-routing.md` 基于 [wangmian0/prompt-opt](https://github.com/wangmian0/prompt-opt) 的公开场景路由与优化纪律进行语义适配；该来源按 MIT 许可证发布，版权归 wangmian0。未复制其原生插件清单、自动钩子、安装器或状态文件。
