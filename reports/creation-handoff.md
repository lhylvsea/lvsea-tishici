# Creation Handoff

## Result

- skill: `lvsea-tishici`
- version: `0.4.0`
- owner: `海洋哥 / lhylvsea`
- one-line job: 用 Lyra 的“解构—诊断—开发—交付”流程，把粗略目标或已有 Prompt 变成可复制、可适配、可验收的工程化提示词。
- entrypoint: `SKILL.md`
- publication status: release candidate; GitHub publication is a separate governed gate.

## Reference skills studied

- [stanfordnlp/dspy](https://github.com/stanfordnlp/dspy/tree/3.5.1): optional Python library for compiling examples and searching instructions, not a second Skill.

- `https://github.com/nidhinjs/prompt-master` — target routing, templates, failure patterns, memory and credential safety.
- `https://github.com/getsentry/skills/tree/main/skills/prompt-optimizer` — contract-first prompt optimization, context inventory, eval and residual-risk discipline.
- `https://github.com/joeseesun/qiaomu-meta-skill` — prior-art and governed skill publication patterns used by `lvsea-zao-skill`.
- `https://github.com/yaojingang/yao-meta-skill` — IR, portability and lifecycle patterns used by `lvsea-zao-skill`.
- `https://github.com/Luban-Labs/pp` — manual Prompt-library indexing and source-of-truth body routing; plugin and third-party Prompt bodies excluded.
- `https://github.com/wangmian0/prompt-opt` — seven-scene routing, explicit assumptions and prompt-plus-change-list optimization; passive hooks and plugin packaging excluded.
- `https://github.com/Emily2040/seedance-2.0` — Seedance 2.0 mode, Director's Read, reference roles, shot order and continuous/storyboard rules; root package and direct execution excluded.
- `https://github.com/zhouwei713/seedance-prompt` — realistic-video-prompting capture-source, device, non-perfect-event and audio layer; runtime name retained and not used to shadow `seedance-prompt`.
- User-provided Lyra prompt (2026-10-07) — four-step method, detailed/basic modes, platform guidance, response formats and required welcome message.

## Absorbed and rejected

- local revision 0.4.0: added `references/dspy-optimization.md` and `scripts/dspy_optimize.py`. Ordinary requests remain prompt-only. Explicit DSPy requests can compile examples offline; COPRO requires separate approval and an independent validation set.

- keep: 9-dimension intent extraction; tool-specific routing; compact prompt structures; failure-pattern repair; memory/context carry-forward; secret stripping; agent scope and stop conditions.
- adapt: English natural activation → Chinese explicit command and trigger description; user prompt-only output → model-aware routing with a platform-neutral default; large upstream runtime → concise root entrypoint plus references; “chain of thought” → internal checks without exposing hidden reasoning; Lyra's two response modes → explicit mode routing with legacy output compatibility.
- reject: visible framework names, token counting in user output, fabricated certainty, unbounded autonomy and chain-of-thought requests for reasoning-native models.
- invent: Chinese output contract; explicit `/lvsea-tishici` and `$lvsea-tishici` activation; governed package metadata; trigger families; local generic validator; maintainer publication and Codex install handoff.
- keep/adapt: `pp` manual 1–3 candidate Prompt-library routing and `prompt-opt` seven-scene draft optimization, both mapped into the existing Prompt-only runtime.
- reject: third-party `/pp`, `prompt-level` hooks, installers, local collection scanning and direct execution.
- keep/adapt: the two complementary video sources through `references/video-prompt-routing.md`; Seedance platform grammar has precedence over cross-model realism timecodes when both apply.
- reject: concatenating two root `SKILL.md` files, creating a duplicate `seedance-prompt` entrypoint, inventing provider syntax or claiming provider output evidence.
- invent: Chinese output contract; explicit `/lvsea-tishici` and `$lvsea-tishici` activation; governed package metadata; trigger families; local generic validator; maintainer publication and Codex install handoff; Lyra activation welcome, mode parser, four-step runtime layer and mode-specific response contract.
- local revision 0.3.1: added stability-first budgets for prop state, visible actions, camera path, device artifacts, and physical/time continuity after review of a 15-second beach-video Prompt.
- local revision 0.3.2: bound deliberate device events to timeline stages, added subject-scale and off-camera guardian rules, made one simple prop optional rather than default, and added a compliant fallback for photorealistic child-content restrictions.
- local revision 0.3.3: added the conditional Web/HTML route; explicit `/lvsea-tishici` or `$lvsea-tishici` plus `web`/`html`/`网页`/`网站` now loads source-of-truth, formal-data, runtime, responsive, persistence, security and browser-acceptance preferences, with an optional read-only local overlay.
- keep/adapt: `pp` manual 1–3 candidate Prompt-library routing and `prompt-opt` seven-scene draft optimization, both mapped into the existing Prompt-only runtime.
- reject: third-party `/pp`, `prompt-level` hooks, installers, local collection scanning and direct execution.

## Advantages and evidence

- [design advantage] The root entrypoint is short and routes long details to focused references, reducing unnecessary context load.
- [design advantage] The output lock matches the user's stated need for a ready-to-paste prompt instead of a prompt-engineering lecture.
- [design advantage] The Lyra layer makes clarification and explanation density explicit while retaining a fast basic path and the existing prompt-only default.
- [validated advantage] Package structure, trigger cases, IR and context reports are generated by deterministic local checks.
- [hypothesis] Tool-aware routing, Chinese field labels and mode selection should reduce re-prompting; provider-backed and human evidence is still missing.

## Verification and limits

- package: `scripts/validate_skill.py` passed after this local change
- trigger: `evals/trigger_cases.json` passed 27/27, including DSPy and previous Web/HTML and video cases
- IR: `reports/skill-ir.json`
- context: `reports/context-budget.json`
- optimizer tests: run with `requirements-dspy.txt` installed. The in-process LM engine simulates provider responses, not DSPy compilation or evaluation.
- output/provider evidence: `missing evidence` by design until a real model run and human review
- deliberately excluded: automatic model calls, tool execution, credential storage, implicit uploads and runtime report writes
- publication evidence: to be added after the feature branch, PR, Release, discovery and clean-install gates complete
- source evidence: public repositories reviewed at pinned commits; external Prompt bodies and provider output remain `missing evidence`
