# SCP 线图件简报 — Java 结构化取消合成场景实验

目标刊：Science of Computer Programming。共 16 张图（前 2 张为系统框架图与研究逻辑图）。
数据源统一为冻结数据 data/raw_runs.csv（逐次运行原始记录）与 data/summary.json（scripts/analyze.py 计算：中位数、bootstrap 95% CI、种子 20261219）。每张图注须写数据来源文件与字段。

图件流程（用户定版）：每张 figure 先让 ChatGPT 调用「图片生成器」出参考图（指令必须明确提到「图片生成器」一词、逐张输出、High 档位），再按参考图版式用脚本自冻结数据渲染实现；「图片生成器」参考图只定版式与视觉风格，数据只许来自冻结实验结果，绝不从生成图取数。渲染脚本放 scripts/figs/，输出 PNG（300 dpi）与 PDF 双格式。

矩阵口径：5 场景（S0 先导复刻、S1 宽扇出快速失败、S2 忽略中断、S3 慢清理、S4 嵌套作用域）× 3 机制（A 结构化取消、B 显式取消加等待清理、C 只收集错误对照）× 2 JDK（21、25）× 100 重复。

---

## Fig. 1 系统框架图（框架图）

- 图型：系统结构示意图（盒线图）。
- 内容：实验系统三层：场景层（S0–S4 子任务拓扑：failer 与兄弟任务、嵌套分支）、机制层（A StructuredTaskScope、B ExecutorService 加 cancel(true) 加 awaitTermination、C 只收集）、探针层（t_fail、cleanup_entry、terminated_at、t_close、泄漏检查时点）与数据层（raw_runs.csv → analyze.py → summary.json）。
- 数据源：无数值数据；结构来自 EXPERIMENT_CONTRACT.md 与 src/Harness.java。图注注明「结构示意，无实测数据」。
- 要表达的结论：三机制共用同一子任务与探针，差异只在取消机制；指标定义可追溯到探针时点。
- 正文引用位置：实验设计节开头（系统总览）。

## Fig. 2 研究逻辑图（逻辑图）

- 图型：研究逻辑流程图（问题到判定门槛的映射）。
- 内容：RQ1 完整性、RQ2 时间分解、RQ3 不可取消任务、RQ4 JDK 对照 → 各自的场景与指标 → 预注册判定门槛 H1–H4 → 结论分支（支持 / 不支持 / 负结果）。
- 数据源：EXPERIMENT_CONTRACT.md 的研究问题与判定门槛。图注注明「预注册逻辑，门槛跑前冻结」。
- 要表达的结论：每个结论都有跑前冻结的判定标准，负结果有明确出口。
- 正文引用位置：实验设计节（研究问题之后、场景定义之前）。

## Fig. 3 取消完整性总览（term_in_window 达标重复数）

- 图型：分组柱状图（场景 × 机制，两 JDK 分面）。
- 数据源：summary.json 各 cell 的 complete_reps_term_in_window / valid_reps。
- 要表达的结论：H1 判定全景：A、B 在 S0/S1/S3/S4 是否达标（≥99/100），C 是否不完整（≤1/100）。
- 正文引用位置：结果节 RQ1 开头。

## Fig. 4 逐次完整性分布（x/N 热图）

- 图型：热图（行 = 场景×机制×JDK 单元，列 = 重复序号 1–100，色 = term_in_window_n / n_siblings）。
- 数据源：raw_runs.csv 的 term_in_window_n、term_in_window_d、rep。
- 要表达的结论：完整性失败是系统性还是偶发；偶发失败的重复位置与模式。
- 正文引用位置：结果节 RQ1（Fig. 3 之后）。

## Fig. 5 取消生效与窗内终止的区分（cancel_effective 对比）

- 图型：分组柱状图（每单元两根柱：term_in_window 达标数与 cancel_effective 达标数）。
- 数据源：summary.json 的 complete_reps_term_in_window 与 complete_reps_cancel_effective。
- 要表达的结论：S2 中「窗内终止」由自然结束达成而非取消生效（H3 的区分项）；其余场景两指标一致。实测注记：S2 B JDK25 有 2/100 重复 term_in_window 为 4/5（Future.cancel 在任务启动前生效、函数体未运行），本图须标注该两重复与 A 的 100/100 对照。
- 正文引用位置：结果节 RQ3。

## Fig. 6 时间分解堆叠图（取消延迟 + 清理时间 = 总关闭时间）

- 图型：堆叠柱状图（每单元取消延迟中位数与清理时间中位数堆叠，误差线为各自 bootstrap 95% CI）。
- 数据源：summary.json 的 cancel_latency_ms.median、cleanup_time_ms.median 及 ci95_lo/ci95_hi；C 组取消延迟被观察窗删失（censored 计数标注，柱体以删失标记呈现不画数值柱）。
- 要表达的结论：RQ2 分解结构：S3 清理段主导、S1 取消段与清理段均小、S2 取消段主导。
- 正文引用位置：结果节 RQ2 开头。

## Fig. 7 取消延迟分布（逐场景小提琴图）

- 图型：小提琴图加散点（A、B 两机制，5 场景分面，两 JDK 并列）。
- 数据源：raw_runs.csv 的 cancel_latency_ms（非 NaN 行）。
- 要表达的结论：取消延迟的量级与尾部：可中断场景的毫秒级延迟对 S2 的千毫秒级延迟。
- 正文引用位置：结果节 RQ2。

## Fig. 8 清理时间分布（S1 对 S3 对照）

- 图型：箱线图（S1 与 S3，A、B，JDK 21/25）。
- 数据源：raw_runs.csv 的 cleanup_time_ms；summary.json 的 q1/q3/median。
- 要表达的结论：H2 判定：S3 清理时间中位数是否 ≥250 ms 且 S1 是否 ≤50 ms。
- 正文引用位置：结果节 RQ2。

## Fig. 9 总关闭时间与 H2 门槛线

- 图型：点图加门槛参考线（每单元总关闭时间中位数与 95% CI，横线标 250 ms 与 50 ms 参考）。
- 数据源：summary.json 的 total_close_ms。
- 要表达的结论：总关闭时间的场景排序与门槛对照。
- 正文引用位置：结果节 RQ2 末尾。

## Fig. 10 S2 忽略中断的延迟结构

- 图型：直方图加中位数线（S2 的 cancel_latency_ms，A 与 B 叠加，两 JDK 分面；竖线标忙循环时长 1500 ms 与失败时点偏移）。
- 数据源：raw_runs.csv 中 scenario=S2 的 cancel_latency_ms、max_cleanup_offset_ms。
- 要表达的结论：H3：A、B 延迟均由任务自然剩余时长决定，比值落在 [0.8, 1.25]。
- 正文引用位置：结果节 RQ3。

## Fig. 11 嵌套作用域 S4 的跨层传播

- 图型：分组柱状图（S4 每机制每 JDK 的 term_in_window 达标数与 cancel_effective 达标数，附泄漏计数标注）。
- 数据源：summary.json 中 S4 各 cell；raw_runs.csv 中 S4 的 leaked。
- 要表达的结论：嵌套下 A 的自动传播与 B 的逐层显式传播是否同样完整；B 若有传播失败在此定位。实测注记：A、B 均 100/100 完整传播（8/8），无跨层传播失败；取消延迟中位数约 5.9–6.2 ms，为单层场景的 12–20 倍。
- 正文引用位置：结果节 RQ1 的嵌套小节。

## Fig. 12 泄漏线程数

- 图型：柱状图（每单元 leaked_total 与 leaked_reps，C 组单列）。
- 数据源：summary.json 的 leaked_total、leaked_reps。
- 要表达的结论：作用域关闭后 500 ms 的泄漏：A、B 是否为零，C 的泄漏量级。
- 正文引用位置：结果节 RQ1 末尾。

## Fig. 13 JDK 21 与 25 的时间指标差（森林图）

- 图型：森林图（每场景每机制的 JDK25 减 JDK21 中位数差与 bootstrap 95% CI 差区间，零线与 ±10 ms 参考带）。
- 数据源：summary.json 两 JDK 的 cancel_latency_ms、cleanup_time_ms、total_close_ms 中位数与 CI（差区间由 analyze.py 同种子重抽样计算，图注注明）。
- 要表达的结论：H4：哪些差异 CI 不含 0 且超过 10 ms，哪些不可解释；不作「更快」结论。实测注记：全部中位数差绝对值 ≤0.121 ms，无一越过 10 ms 门槛，本图呈现为零线附近的密集点列，结论为无可解释 JDK 差异。
- 正文引用位置：结果节 RQ4。

## Fig. 14 B 机制的失败检测延迟

- 图型：箱线图（B 与 C 的 detect_latency_ms，5 场景）。
- 数据源：raw_runs.csv 的 detect_latency_ms。
- 要表达的结论：显式机制的检测环节量级，及其与取消延迟的相对关系（检测延迟不计入取消延迟的口径说明）。
- 正文引用位置：讨论节（机制差异来源）。

## Fig. 15 单次运行时间线示例（S3 一次重复）

- 图型：时间线图（一次 S3 重复中 failer 失败、5 个兄弟任务的 cleanup_entry 与 terminated_at、t_close 的相对时点，A 与 B 各一条）。
- 数据源：raw_runs.csv 中选定 rep 的 max_cleanup_offset_ms、cancel_latency_ms、cleanup_time_ms、total_close_ms（逐任务探针明细由 Harness 日志复核，图注注明 rep 号）。
- 要表达的结论：时间分解在单次运行层面的可读性：取消段短、清理段长。
- 正文引用位置：结果节 RQ2（Fig. 6 之后作个案说明）。

## Fig. 16 效度与删失总览

- 图型：条形图（每单元 censored 计数、timeout 计数、valid_reps）。
- 数据源：summary.json 各 cell 的 timeouts、valid_reps 与各时间字段的 censored。
- 要表达的结论：数据完整性与删失结构：C 组取消延迟删失是设计预期（观察窗），timeout 若有则逐单元说明。
- 正文引用位置：效度威胁节。

---

## 渲染与核验

- 渲染脚本：scripts/figs/make_figs.py，输入 data/raw_runs.csv 与 data/summary.json，输出 figs/fig01.png 至 fig16.png（300 dpi）与同名 PDF。
- 每图渲染后回读核验：图中数值与 summary.json 逐项对数（脚本打印核验表），图注含数据源文件与字段名。
- 「图片生成器」参考图只定版式：参考图存 figs/reference/，与渲染图并排存档，正文只用渲染图。
