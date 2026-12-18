# SCP 线实验合同 — Java 结构化取消合成场景实验

目标刊：Science of Computer Programming（Elsevier）。
冻结时间：2026-12-19 01:01 CST（2026-12-18 09:01 PST）。本文件在任何正式运行之前冻结；运行中如需改动，须以 Amendments 形式追加并注明时点，正式数据只认冻结口径。

## 背景与重建依据

Instinct 交接先导（登记于 HANDOFF_ACTION_REGISTER_2026-12-15.md SCP 节）：Java 21 合成单场景 600 次，结构化取消与显式取消加等待清理各 100/100，只收集错误对照 0/100。先导原始数据与归档（SCP_Java_cancellation_controls）未在华硕机与本机找到（协调协议材料定位结论，2026-12-18），本轮走重建路线：先导数字只作背景，不作论文结论；本轮新跑全部矩阵，先导单场景以 S0 复刻作对照。

## 论文主张边界（冻结）

- 主张限于合成场景下的取消完整性与时间分解（取消延迟 vs 清理时间）。
- 不声称结构化取消更快；不声称代表真实应用；JDK 对照只作描述性报告，差异解释须过预注册门槛（见判定门槛 H4）。

## 研究问题

- RQ1（完整性）：在普通合成场景中，结构化取消（A）与显式取消加等待清理（B）能否在失败后完整终止全部兄弟任务？只收集错误对照（C）与之差距多大？
- RQ2（时间分解）：失败到作用域关闭的总时间可分解为取消延迟（失败发生到全部子任务进入清理）与清理时间（进入清理到作用域关闭）；两段在不同场景下的相对量级如何？慢清理场景中哪一段主导？
- RQ3（不可取消任务）：子任务忽略中断时，A 与 B 的取消延迟是否同样受限于任务自然结束（机制差异消失）？
- RQ4（JDK 对照）：JDK 21 与 JDK 25 之间，完整性与时间分解是否存在可解释差异？（StructuredTaskScope 在 21 为预览 API（JEP 453，需 --enable-preview），在 25 为第五预览（JEP 505，API 形态实测记录）。

## 机制对照（三组，冻结）

- A 结构化取消：StructuredTaskScope。JDK 21 用 StructuredTaskScope.ShutdownOnFailure（--enable-preview 编译与运行）；JDK 25 用 StructuredTaskScope.open(Joiner.awaitAllSuccessfulOrThrow())（--enable-preview，实测记录实际 API 与语义，冒烟测试须验证失败后兄弟任务收到中断）。
- B 显式取消加等待清理：虚拟线程执行器（Executors.newVirtualThreadPerTaskExecutor）提交全部子任务；检测到任一子任务异常完成后，对全部 Future 调用 cancel(true)，再 awaitTermination 等待清理完成。失败检测用 CompletionService 轮询（1 ms 粒度上限，实际检测延迟单独记录 detect_latency_ms，不计入取消延迟）。
- C 只收集错误对照：同 B 的执行器与提交方式，但检测到失败后不取消任何兄弟任务，只收集结果；观察窗 2000 ms 后记录指标，再由实验框架强制 cancel(true) 清理以便下一重复（框架清理不计入任何指标，CSV 中 cleanup_cancel 字段标记）。

三组共用同一子任务实现与同一计时探针；差异只在取消机制。

## 场景（5 个，冻结参数）

公共参数：固定随机种子 20261219（每重复 rep 用 seed+rep 派生抖动，抖动只影响失败时点 ±10 ms 与工作量 ±5%，参数写入 CSV）；虚拟线程；失败由一个 failer 子任务在启动后 50 ms（±抖动）抛出 RuntimeException；failer 抛出前记录 t_fail（System.nanoTime）。

- S0 先导复刻：1 failer + 3 兄弟任务。兄弟任务可中断工作：循环 sleep(10 ms) 共自然时长 4000 ms；捕获 InterruptedException 或检测到中断标志后进入清理（清理时长 5 ms）并终止。
- S1 快速失败加长时可中断工作（宽扇出）：1 failer + 15 兄弟任务，兄弟任务同 S0（自然时长 4000 ms，清理 5 ms），启动错峰 0–30 ms（种子派生）。
- S2 忽略中断：1 failer + 5 兄弟任务。兄弟任务忙循环 1500 ms（不查中断标志、不调用可中断方法），结束后进入清理（5 ms）并终止。中断请求在忙循环期间被记录（线程中断标志在循环后检查并记 interrupt_pending），但任务不提前终止。
- S3 清理阶段阻塞：1 failer + 5 兄弟任务。兄弟任务可中断工作同 S0（自然时长 4000 ms），但清理阶段为慢清理 300 ms（finally 中以不可中断方式 sleep 300 ms，循环吞中断直至满 300 ms），然后终止。
- S4 深层嵌套作用域：外层 3 个分支，每分支内层 3 个子任务（共 9 个叶任务，其中分支 2 的一个叶任务为 failer，失败时点为其启动后 50 ms）。A 组内外层均用 StructuredTaskScope；B 组内外层均用执行器加显式取消，取消须逐层传播（外层 cancel 中断分支线程，分支线程在中断处理中 cancel 其内层 Future 并 awaitTermination）；C 组内外层均只收集。叶任务可中断工作同 S0（自然时长 4000 ms，清理 5 ms）。兄弟任务口径：除 failer 外的全部 8 个叶任务。

## 指标（逐次运行记录，冻结定义）

计时探针（每兄弟任务一条）：cleanup_entry（进入清理的 nanoTime）、terminated_at（终止 nanoTime）、interrupt_observed（是否因中断进入清理）、interrupt_pending（S2 专用：自然结束时中断标志是否曾被置位）。

- 取消完整性（主指标 term_in_window）：观察窗 = t_fail + 2000 ms。窗内 terminated_at 非空的兄弟任务数 / 兄弟任务总数，逐次记 x/N，汇总记达标重复数（x=N 的重复数 / 总重复数）。
- cancel_effective：因中断进入清理（interrupt_observed=true）且窗内终止的兄弟任务数 / 总数。区分自然结束与取消生效（S2 的预期区分项）。
- 取消延迟 cancel_latency_ms = max(cleanup_entry) − t_fail（全部兄弟任务进入清理的时点减失败时点）；若有兄弟任务从未进入清理（窗内），记为 NaN 并在汇总中单独计数。
- 清理时间 cleanup_time_ms = t_close − max(cleanup_entry)，t_close 为机制自身关闭返回时点：A 为 scope.close() 返回（try-with-resources 退出且 join 已返回）；B 为 awaitTermination 返回；C 为观察窗结束时点（t_fail+2000 ms）。
- 总关闭时间 total_close_ms = t_close − t_fail。
- 泄漏线程数 leaked：t_close + 500 ms 时仍未终止（terminated_at 为空）的兄弟任务数。C 组在该时点之后才执行框架强制清理。
- detect_latency_ms（仅 B/C）：机制检测到失败的时点 − t_fail。

## 样本与运行口径（冻结）

- 矩阵：5 场景 × 3 机制 × 2 JDK × 100 重复 = 3000 次正式运行。
- 每（场景，机制，JDK）单元一个 JVM 进程，进程内顺序执行 5 次预热（丢弃）加 100 次正式重复；重复之间不重建 JVM，子任务线程每重复新建。
- JDK：华硕机 /home/instinct/sqj-work/tools/jdk21 与 jdk25（Temurin），版本以运行前 java -version 实测记录进 data/versions.txt 与 PHASE1_REPORT.md。编译与运行均带 --enable-preview（两 JDK 同口径）。
- 运行隔离：华硕机 sqj-job systemd 瞬时服务（AllowedCPUs=0-3，MemoryMax 6 GiB，PrivateNetwork=yes），重活锁 HEAVY_LOCK 一次只跑一个单元进程；顺序跑完 30 个单元。
- 单次运行看门狗：单重复超过 15000 ms 未返回记 timeout 行（指标记 NaN，notes 记 watchdog_timeout），框架强制清理后继续下一重复。
- 原始记录：data/raw_runs.csv（逐次一行）；汇总 data/summary.json 由 scripts/analyze.py 从 raw_runs.csv 计算（中位数、四分位距、bootstrap 95% CI，种子 20261219，10000 次重抽样）。论文数字只来自该脚本对冻结数据的计算。

## 判定门槛（跑前冻结）

- H1 完整性：S0、S1、S3、S4 中，A 与 B 的 term_in_window 达标重复（x=N）≥99/100，且 C 的达标重复 ≤1/100，则 RQ1 回答为「两机制均完整、对照不完整」；任一机制未达门槛，如实报该机制在该场景的实际达标数与失败模式，不调整门槛。
- H2 时间分解：S3 中 A、B 的 cleanup_time 中位数 ≥250 ms 且 cancel_latency 中位数 ≤50 ms，判定「慢清理场景总关闭时间由清理段主导，取消段可忽略」；S1 中 cleanup_time 中位数 ≤50 ms 为对照。两条同时成立则 RQ2 分解结构成立；不成立则报实际分解数值并讨论。
- H3 不可取消任务：S2 中 A、B 的 cancel_latency 中位数均 ≥1000 ms，且两机制中位数之比落在 [0.8, 1.25]，判定「忽略中断时取消机制差异消失，延迟由任务自然剩余时长决定」；同时 cancel_effective 预期为 0（任务非因中断进入清理），term_in_window 因自然结束（1500 ms < 窗 2000 ms）预期达标，两指标并报以区分「窗内终止」与「取消生效」。
- H4 JDK 对照：完整性以 H1 门槛逐 JDK 判定；时间指标只报中位数与 bootstrap 95% CI。JDK 间差异仅当 CI 不含 0 且中位数差 >10 ms 时才作解释性讨论，且不写「更快」结论，只写合成场景内的量级差与可能来源（调度、预览 API 形态），并标注效度威胁。
- 嵌套传播（S4 附带判定）：A 与 B 在 S4 的 H1 达标情况单独报告；B 若出现跨层传播失败（某分支叶任务未被取消），记为 B 的传播完整性负结果，逐重复定位分支。

## 退出条件

- 若某 JDK 上 StructuredTaskScope 经文档化尝试仍无法编译或冒烟测试不通过（失败后兄弟任务未收到中断且 API 语义与预期不符），该 JDK 只跑 B、C，A 记为 API 不可用，论文主张相应收窄，PHASE1_REPORT.md 写明尝试记录。
- 若某场景在某机制下系统性超时（>5/100 重复 watchdog_timeout），该单元停跑并记录，汇总中标注，不以部分数据冒充完整矩阵。
- 无可解释信号（H1–H3 均不成立且分解无结构）则 PHASE1_REPORT.md 诚实写阴性结论与去向建议（负结果短文或搁置），不凑数。

## 交付物

~/workspace/papers-publication/handoff_lines/scp/ 下：EXPERIMENT_CONTRACT.md（本文件）、src/（Java 源码）、scripts/（运行与分析脚本）、data/（raw_runs.csv、summary.json、versions.txt）、PHASE1_REPORT.md、FIGURE_BRIEF.md、LITERATURE_CHECK.md。纪律：EDQUOT 写入后回读验数；不投稿。

## Amendments

### Amendment 1（2026-12-19 01:18 CST，冒烟测试后、正式运行前）

冒烟测试（每单元 2 重复）发现 S4 嵌套场景框架 bug：分支任务在内层机制返回后吞掉注入失败并正常返回，外层作用域/执行器看不到失败，跨分支取消不触发（S4 A JDK21 冒烟 term_in_window 2/8、总关闭时间约 4000 ms 即自然时长）。修复：机制运行器增加 propagate 参数，嵌套分支在内层清理完成后重抛子任务失败（A 重抛作用域失败、B/C 重抛 ExecutionException），顶层仍吞掉注入失败（实验触发器）。指标定义、场景参数、判定门槛不变；冒烟数据不计入正式数据。修复后 S4 三机制冒烟复测通过才启动正式矩阵。
