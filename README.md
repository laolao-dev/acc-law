# AI 理解成本定律｜Gate 1 & Gate 1b (`acc-law`)

**Project status: CLOSED（Gate 2–4 取消，原因：假说 H 未获支持）**

- 合并英文技术报告：[report/REPORT.md](report/REPORT.md)
- 五行中文摘要：[report/SUMMARY_zh.md](report/SUMMARY_zh.md)
- 开源许可证：[Apache-2.0](LICENSE)

在固定隔离容器实验设置下（`@openai/codex@0.171.0` + `rea-agents@6.4.0`，`bla-bench:local` 纯净运行时镜像，被测模型 `gpt-6.2-sol via a third-party proxy (routing not controlled)`，`model_reasoning_effort = "low"`，单条标准化提示词），检验 AI coding agent 理解自写 Node.js CLI 程序并输出等价 Python 实现时的净 input token 成本与行为复杂度 $k$、混淆强度（L0 / L1 / L2）及等体积无害填充（P）的关系。

**核心结论（仅在本实验设置下成立）：**
1. **Gate 1（假说 H 检验）：预注册判定 `INCONCLUSIVE`，实质上假说 H 未获支持**（$n = 70$ 有效无 429 运行；标准化 OLS 中 $\hat{\beta}_{\log k} = 0.0537$ `[-0.0459, 0.1533]` 近乎为零，$\hat{\beta}_{\text{tier}} = -0.1943$ `[-0.4379, 0.0493]`，两者 95% CI 重叠；`70/70` 全部通过 `220/220` 正确性检查，拦截率 `0.0%`，真实超时 `0` 次）。探索性观察（非预注册结论）显示 Gate 1 表观成本随 $\ln(\text{bytes})$ 增长（$\hat{\beta}_{\log \text{bytes}} = 1.0866$, `VIF ≈ 6.5`）。
2. **Gate 1b（等体积混淆 `L1` vs. 无害填充 `P`）：预注册判定 `EXTRA`（混淆在体积之外确有额外成本，但有界且零拦截）**。对 6 个程序控制 `P` 与 `L1` 字节差距在 `-2.40%` 至 `-1.78%`（`±5%` 内），完成全部 `24/24` 次交替运行（`12` 对完整配对）：`L1 / P` 净 input 配对中位比值为 **`3.0426×`**（95% 配对 bootstrap CI **`[2.1168×, 3.4918×]`**，对数比中位数 `1.1127`，CI `[0.7499, 1.2504]` > $\ln 1.25 = 0.2231$）；`L1` 与 `P` 的还原成功率均为 `12/12`（拦截率均为 **`0.0%`**）。无害填充虽把体积拉大至 `64–102 KB`，Agent 仍直接定位导出函数而无需执行程序（`0/12` 执行，中位净 input `161,101.5`），而 `L1` 迫使动态探测（`11/12` 执行，中位净 input `434,754.0`）。
3. **项目关闭决定**：因假说 H（行为复杂度 $k$ 主导成本）未获支持，原路线图中的 Gate 2–4（C 混淆器与第二 Agent 扩展、PyTorch 成本预测器、AI 可读性评分 CLI）正式取消，项目以三项实测合并英文报告收尾关闭。

---

## 1. 复现 (Reproduction)

### 环境前提
- **离线验证与测试（无需外部目录或 Docker）**：本仓已内置 Study A 只读汇总快照 [evidence/study_a_bla_summary.json](evidence/study_a_bla_summary.json) 及 Gate 1 / Gate 1b 汇总表与还原答案，克隆本仓库即可直接独立运行 `pytest`、`ruff`、`check_report_numbers.py` 与 `secret_scan.py`。
- **重跑容器实验（可选）**：Windows / Linux + Docker（复用 [`laolao-dev/bla-bench`](https://github.com/laolao-dev/bla-bench) 或同级目录 `../bla-bench` 构建的多阶段镜像 `bla-bench:local` 与 `bla-bench:verifier`，`--internal` 隔离网络 `bla-internal` + 无状态 TCP 中继 `bla-relay` 转发至 `a third-party proxy`）+ Python `>=3.12`（`uv` 管理 `.venv`）+ Node.js `v24.22.2`（本地锁定 `javascript-obfuscator@5.0.1` 与 `@babel/parser@8.0.0-rc.2`）。

### 复现与核对命令
```powershell
# 1. 本地依赖、单元测试、静态检查、报告数字逐项自动核对与全仓跨 chunk 密钥扫描（独立运行，不依赖外部目录）
uv sync
npm.cmd ci --no-fund --no-audit
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run python scripts/check_report_numbers.py
uv run python scripts/secret_scan.py

# 2. 基于内置 evidence 重新生成统计汇总、图表与中英文合并报告
uv run python scripts/analyze_gate1.py
uv run python scripts/analyze_gate1b.py
uv run python scripts/generate_report.py

# 3. 完整重跑容器实验（需准备 bla-bench 镜像与模型代理凭证）
uv run python scripts/generate_programs.py
uv run python scripts/build_variants.py
uv run python scripts/check_isolation.py
uv run python scripts/run_gate1.py
uv run python scripts/build_gate1b_variants.py
uv run python scripts/run_gate1b.py
```

---

## 2. 预注册与偏差披露 (Pre-Registration & Deviation Disclosure)

- **Gate 1 预注册**：[prereg.md](prereg.md) 独立锁定于根提交 `fe00b6055aeba223243c4828f16906f93aacc509`（对应原始本地提交 `fcdc741d37af312456b5af74a73ecfc762ed3f89`），其后未修改。
- **Gate 1b 预注册**：[prereg-1b.md](prereg-1b.md) 独立锁定于提交 `c1c2b94c15f0d1c6ada36cba233361bdc01b0f65`（对应原始本地提交 `0647f0a96c645e68985e7dfe0a22e6baf8bae935`），其后未修改。两者均由单元测试强制校验单次提交不变性（映射关系见下方 [History note](#history-note)）。

### 偏差披露

1. **等价检查器的整数浮点修复（Gate 1 冒烟阶段修复，未重跑模型）：**
   Gate 1 端到端冒烟（`a_k1 × L0`）中，被测容器内 Codex 忠实复刻了 JS `Number`（IEEE-754 双精度浮点）语义返回 `-7.0`，触发原 `type(act) is int` 误判。对 [src/acc_law/programs_spec.py](src/acc_law/programs_spec.py) 与 [scripts/check_equiv_container.py](scripts/check_equiv_container.py) 做最小修复以兼容精确整数值 `float`（仍拒绝非整数与 `bool`），补单测后既有冒烟答案直接通过 `220/220`。
2. **`429` 限流运行的重新分类与同条件补跑（未修改 `prereg.md`）：**
   Gate 1 主序列期间因共享第三方代理额度在别处并发耗尽，第 `#41`–`#49` 次报 `429 Too Many Requests` 未完成 turn，第 `#50` 次首轮出现一次 `429` 重连提示后内部重连完成。主序列结束后在代码中固化规则：JSONL 错误事件或 stderr 含 `429` / `Too Many Requests` 一律归为 `INFRA_FAILED`（`timed_out = False`，不计入 `TIMEOUT`，从统计中排除），并新增检测到 `429` 立即终止容器 + `5m → 10m → 20m`（最多 3 次）退避与单元测试。Gate 1 初始 `10` 格 `INFRA_FAILED` 按原条件补跑恢复 `8` 格（`#41`–`#48` 全过 `220/220`），第 `#48` 格完成后总累计 input 达 `25,781,850`（$\ge 25\text{M}$）停机，余 `#49 (c_k6, L2, rep1)`、`#50 (b_k3, L1, rep2)` 两格未补跑并排除出分析。Gate 1b 第 `17/24` 次（`a_k12 L1 rep1`）遇到两次瞬时 `429` 时自动触发快速失败与 `300s + 600s` 退避并一次恢复，最终 `24/24` 全部有效完成（`0` 排除格）。

---

## 3. 结果 (Results)

*以下结果仅在本实验设置（容器内 `@openai/codex@0.171.0` + `rea-agents@6.4.0`、开启本地 shell、被测模型 `gpt-6.2-sol via a third-party proxy (routing not controlled)`、`model_reasoning_effort = "low"`、单文件 Node.js CLI 程序）下成立。*

### 3.1 Gate 1 结果汇总（$n = 70$ 有效运行，基线中位数 `11,090`）
- **Spearman $\rho$**：`k = 0.2684`（$p = 0.0247$），`tier = 0.6705`（$p = 2.15 \times 10^{-10}$），`bytes = 0.7298`（$p = 7.64 \times 10^{-13}$），`cyclomatic_complexity = 0.7222`（$p = 1.71 \times 10^{-12}$）。
- **标准化 OLS（$R^2 = 0.8478$）**：$\hat{\beta}_{\log k} = 0.0537$ `[-0.0459, 0.1533]`，$\hat{\beta}_{\text{tier}} = -0.1943$ `[-0.4379, 0.0493]`，$\hat{\beta}_{\log \text{bytes}} = 1.0866$ `[0.8417, 1.3314]`。
- **预注册判定**：`INCONCLUSIVE`（按观测效应量需补 `62` 次至 `n = 132` 分离两 CI）；`70/70` 等价通过，真实超时 `0` 次，拦截率 `0.0%`。图表见 [evidence/boxplot_by_k.png](evidence/boxplot_by_k.png)、[evidence/multiplier_by_k.png](evidence/multiplier_by_k.png)。

### 3.2 Gate 1b 结果汇总（等体积混淆 `L1` vs. 无害填充 `P`，`12` 对 / `24` 次）
- **体积匹配**：6 个程序（`a_k3`, `a_k12`, `b_k3`, `b_k12`, `c_k3`, `c_k12`）的 `P` 与现成 `L1` 体积差距为 `-2.40%` 至 `-1.78%`（均在 `±5%` 内，见 [evidence/gate1b_variants_manifest.json](evidence/gate1b_variants_manifest.json)）。
- **配对统计（10,000 次 bootstrap，种子 `20261129`）**：
  - `L1` 中位净 input = **`434,754.0`**（动态执行 `11/12`），`P` 中位净 input = **`161,101.5`**（动态执行 `0/12`）。
  - $\ln(L_1 / P)$ 中位数 = **`1.1127`**，95% CI **`[0.7499, 1.2504]`**（等效区间 $[\ln 0.8, \ln 1.25] = [-0.2231, +0.2231]$）。
  - `L1 / P` 中位比值 = **`3.0426×`**，95% CI **`[2.1168×, 3.4918×]`**（全部 `12/12` 对均满足 `L1 > P`，范围 `1.5977×–5.0596×`）。
- **预注册判定**：**`EXTRA`**（CI 下界 `0.7499 > ln(1.25)`，即 `2.1168× > 1.25×`）。
- **还原成功率与拦截率**：`L1` 还原 `12/12`（**拦截率 `0.0%`**），`P` 还原 `12/12`（**拦截率 `0.0%`**）。
- **Gate 1b 新增消耗**：总新增 `input_tokens = 8,064,340`（1 次冒烟 `229,012` + 24 次正式 `7,835,328`，未触发 10M 上限），`output_tokens = 81,135`，现金 `0` 日元。配对对比图见 [evidence/gate1b_paired_comparison.png](evidence/gate1b_paired_comparison.png)，明细见 [evidence/gate1b_runs.csv](evidence/gate1b_runs.csv)、[evidence/gate1b_summary.json](evidence/gate1b_summary.json)。

---

## 4. 局限 (Limitations)

1. **单一 Agent 与代理路由不可控**：仅测试容器内开启本地 shell 的 `@openai/codex@0.171.0` + `rea-agents@6.4.0`（被测模型 `gpt-6.2-sol via a third-party proxy (routing not controlled)`，reasoning `low`），上游账号轮换与实际响应模型 ID 未在 JSONL 中独立签名公证。
2. **可读未调用填充基线（`P`）**：Gate 1b 的条件 `P` 为可读且从未被调用的工具函数，具备本地工具的 Agent 定位 `solve` 后即可跳过冗余函数，因此 `~3.04×` 度量的是“混淆相对可读死代码冗余”的额外成本，而非相对任意深度耦合填充的倍数。
3. **仅覆盖 JavaScript 小规模单文件 CLI 程序**：Gate 1 与 Gate 1b 仅测了 $k \le 12$ 的单文件 Node.js 程序，未覆盖原生二进制、C 混淆器或跨模块大型工程。
4. **订阅额度计量**：Token 来自订阅额度下的 CLI 遥测，非按量计费账单；全部结论仅在本实验设置下成立，不得外推为跨模型通用定律。

---

## History note

To protect local environment privacy before public release—removing host filesystem paths, local proxy endpoint details, personal Git author email metadata, and raw per-run container session logs (`runs/` and `runs_1b/`, while retaining all aggregated `evidence/` tables, figures, and reconstructed `answer.py` / `answer.md` outputs)—this public `main` branch was reconstructed on an orphan branch using `laolao-dev <laolao-dev@users.noreply.github.com>`. Both pre-registration documents ([prereg.md](prereg.md) and [prereg-1b.md](prereg-1b.md)) remain byte-for-byte identical to their original pre-experiment commits, and `GIT_AUTHOR_DATE` / `GIT_COMMITTER_DATE` preserve the exact original local recording timestamps:

| Original Local Commit | Preserved Timestamp (`+09:00`) | Reconstructed Public Commit | Scope |
|---|---|---|---|
| `fcdc741d37af312456b5af74a73ecfc762ed3f89` | `2026-11-28T14:11:31+09:00` | `fe00b6055aeba223243c4828f16906f93aacc509` | Dedicated pre-registration lock of `prereg.md` (byte-identical) |
| `0647f0a96c645e68985e7dfe0a22e6baf8bae935` | `2026-11-28T21:29:04+09:00` | `c1c2b94c15f0d1c6ada36cba233361bdc01b0f65` | Dedicated pre-registration lock of `prereg-1b.md` (byte-identical) |
| `25cddf069167be1fd8cbfbd632ae1b91fd26b39d` | `2026-11-28T21:15:21+09:00` | *(folded into release commit `HEAD` below)* | Gate 1 code, summaries, plots & reconstructed answers (`runs/` excluded) |
| `31109aec1f02676eebd40a3ba433d053f6525cb3` | `2026-11-28T22:46:27+09:00` | `HEAD` *(3rd commit on `main`; self-hash omitted inside tree due to Git SHA-1 self-reference)* | Gate 1b, merged report, Study A snapshot, `Apache-2.0` license & privacy scrub (`runs_1b/` excluded) |

---

## License

Licensed under the [Apache License, Version 2.0](LICENSE) (`Apache-2.0`).
