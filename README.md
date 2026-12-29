# 场地/会议室预约系统

面向单位内部会议室场景的预约申请与审批管理系统（Python + HTML 本地 Web）。

- **选题说明**：`docs/选题说明.md`
- **PRD**：`docs/需求文档.md`（5 个故事、17 条场景）
- **整体迭代计划**：`docs/整体迭代计划.md`（4 轮开发迭代，半天 2/3/5/6）
- **盘问记录**：`docs/grill/`
- **当前进度**：半天 1 完成；`docs/iter-01/gate.md` A 区已起草，**B 区待学生签字**，签字前不写业务代码。

## 成员与分工（2 人组）

| 迭代 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 判据岗 | 甲 | 乙 | 甲 | 乙 |
| 集成+门禁岗 | 乙 | 甲 | 乙 | 甲 |

## 目录结构

```
meeting-room/
├── AGENTS.md                    # agent 规则（随仓库走）
├── README.md
├── .gitignore
├── .grill.json                  # 课程流程开关
├── .github/workflows/ci.yml     # 三道闸：gate / plan / verify
├── tools/                       # 零依赖门禁检查脚本
├── docs/
│   ├── 选题说明.md
│   ├── 需求文档.md              # PRD
│   ├── 整体迭代计划.md          # 4 轮路线
│   ├── grill/                   # 盘问记录
│   └── iter-01/gate.md          # 第 1 轮判据闸门（A 区）
├── app/                         # Python 业务代码（签字后创建）
└── tests/                       # pytest 测试（签字后创建）
```

## 本地运行（第 1 轮实现后）

```bash
python -m venv .venv && .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m pytest -q                 # 跑全部验收测试
uvicorn app.main:app --reload       # 起本地服务，浏览器打开 http://127.0.0.1:8000
```

## 提交与合并约定

- 每轮从最新 `main` 开 `iter-NN` 分支；开工前 `git pull --rebase`。
- 轮末推到 `iter-NN`，在 GitHub 开 PR：`iter-NN` → `main`。
- 等 CI 三闸 `gate` / `plan` / `verify` 全绿后**人工 Merge commit（不 squash）**；`main` 受保护，不允许直接 push。
- push 被拒先 `git pull --rebase` 再推；不 `--force`、不 `--no-verify`。
