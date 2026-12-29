# AGENTS.md — 场地/会议室预约系统（软件开发项目实训）

> 本文件对 Pi / Codex / WorkBuddy 自动生效；Claude Code 读 `CLAUDE.md`，Trae 读 `.trae/rules/project_rules.md`，Cursor 读 `.cursorrules`——换 agent 不换规则。
> 保证强度不同：Pi 在写代码前实时拦；其他 agent 在提交时和 push 后由 `.git/hooks/pre-commit` + CI 核验。**规矩不变，别当等价控制。**

## 硬规矩（违反则提交失败）

1. **写 `app/` / `src/` / `server/` 之前，必须有本轮批准**：`docs/iter-N/gate.md` 的 A 区（AI 起草判据）与 B 区（学生逐条审核）齐全，且带 `gate-approval` 签字行。当前 `docs/iter-01/gate.md` **B 区未签字，禁止写业务代码**。
2. **AI 不许自己签字。** 签字只能由学生执行；签字后 A 区若被改动，批准自动失效。
3. **先写测试、看到红，再写实现。** 红证据贴进 `docs/iter-N/evidence.md`，只贴失败输出原文，不改写。
4. 一条验收标准对一条测试。`Then` 写可观察的结果（状态码 / 字段值 / 行数 / 页面文本），不写"更友好""更顺畅"。
5. 不发明 PRD 里没有的 `AC-n.m`，也不因为做不完就删掉 PRD 场景。要改需求回 PRD 改，不在代码里悄悄改。
6. 每个开发轮次要留 coding 轨迹：人改需求/纠偏的话、每次跑测试的红绿结果、变异结果，记进 `docs/trace/iter-N.jsonl`。
7. 三条协作底线：签字只人签；一个 AC 只有一个负责人；证据链照旧。不 `--no-verify`、不 `--force`、不删别人提交。

## 常用命令

```bash
python -m venv .venv && .venv/Scripts/activate      # Windows 建虚拟环境（首次）
python -m pip install -r requirements.txt           # 安装依赖
python -m pytest -q                                 # 全量测试（提交前必跑）
node tools/gate-check.mjs                           # 开工门禁：批准是否有效、有无未签字代码
node tools/plan-check.mjs                           # PRD ↔ 整体迭代计划一致性
uvicorn app.main:app --reload                       # 启动本地 Web（实现后）
```

> 本仓库技术栈为 **Python**，不是课程包默认的 TypeScript/pnpm；因此 `verify` 闸跑 pytest，门禁两闸复用课程包零依赖 Node 脚本（已支持 `.py` 与 `app/`）。

## 产物位置

| 路径 | 是什么 |
|---|---|
| `docs/需求文档.md` | PRD：5 个故事、17 条场景，只写"要什么" |
| `docs/整体迭代计划.md` | **4 轮**排期（半天 2/3/5/6）；排期只在这里排，PRD 不写"哪一轮做" |
| `docs/选题说明.md` | 一页 8 栏 + 四条判据自检 |
| `docs/grill/` | 盘问记录（topic + needs，含「评」列、被推翻的假设、未决） |
| `docs/iter-N/gate.md` | 本轮判据闸门：A 区 AI 起草，B 区学生审核签字 |
| `docs/iter-N/evidence.md` | 红证据、绿证据、变异验证记录 |
| `docs/iter-N/retro.md` | 每轮三行复盘：卡在哪 / 代价 / 下轮候选 |
| `docs/iter-N/acceptance-record.md` | 验收记录，评分唯一依据 |
| `docs/trace/iter-N.jsonl` | coding 轨迹，带哈希链 |
| `agent-notes.md` | 每人每轮三行：我让 agent 做了什么 / 它错在哪 / 我怎么发现的 |
| `app/` | Python 业务代码（FastAPI + Jinja2 HTML + SQLite） |
| `tests/` | pytest 验收测试与单元测试 |

## 项目补充（本项目专属，≤10 条）

> 只写这个仓库的事实：命令、路径、字段名、反直觉的约定。
> 来源：`retro.md` 里连续两轮重复且有证据的卡点，学生确认后手写进来；**agent 不得自行增删本节**。
> 与上面硬规矩冲突时，以硬规矩为准。

| # | 条目 | 首次出现 | 证据 |
|---|---|---|---|
| 1 | 本项目 4 轮迭代（非课程包默认 5 轮），落在半天 2/3/5/6；半天 4 参观不排任务 | 开题 | `docs/整体迭代计划.md` |
| 2 | 技术栈为 Python + FastAPI + Jinja2 HTML + SQLite + pytest，verify 闸用 pytest 而非 pnpm | 开题 | `docs/需求文档.md` §8 |

## 不做的事

- 不把密钥、token、个人隐私写进仓库（`.env` 已在 `.gitignore`）。
- 不改 `.git/`，不执行会删文件的命令。
- 不为了赶进度跳过闸门——没签字的产物进不了仓库，写了也白写。
