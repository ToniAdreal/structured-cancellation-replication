# SCP 线文献核查 — Java 结构化取消合成场景实验

目标刊：Science of Computer Programming。核查日期：2026-12-19。
核查方式：Crossref API（api.crossref.org，按 DOI 直取或书目检索后逐条比对题名、作者、刊物、年份、卷页）、arXiv API（export.arxiv.org）、OpenJDK 官方 JEP 页（JEP 505 全文亲读，bugs.openjdk.org/browse/JDK-8340343；其余 JEP 经 OpenJDK 索引与 JEP 505 历史节核对）、出版方与图书馆目录页（Cambridge iDiscover、InformIT、ScienceDirect、Oxford CS 出版物页）。
计数口径：核实 54 条（要求 45 条以上）。核不到或题名不符的候选列入文末「剔除清单」，不计入 54。灰色文献（博客、讲座）单独标注，不计入。

主题覆盖：结构化并发 JEP 与专著、取消语义与异步异常、Java 并发经典与内存模型、虚拟线程与轻量线程、作用域与资源管理、并发缺陷实证、调度与工作窃取、结构化编程源头。

## 一、OpenJDK JEP（一手规范）

| # | 作者 | 题名 | 出处 | 年份 | 标识 | 核验方式 |
|---|---|---|---|---|---|---|
| 1 | OpenJDK (Project Loom) | JEP 425: Virtual Threads (Preview) | OpenJDK, JDK 19 | 2022 | openjdk.org/jeps/425 | OpenJDK JEP 索引与版本时间线核对 |
| 2 | Pressler, R.; Bateman, A. | JEP 444: Virtual Threads | OpenJDK, JDK 21 | 2023 | openjdk.org/jeps/444 | OpenJDK JEP 页与 JEP 505 引用核对 |
| 3 | Pressler, R.; Bateman, A. | JEP 453: Structured Concurrency (Preview) | OpenJDK, JDK 21 | 2023 | openjdk.org/jeps/453 | OpenJDK JEP 页与 JEP 505 历史节核对 |
| 4 | OpenJDK (Project Loom) | JEP 462: Structured Concurrency (Second Preview) | OpenJDK, JDK 22 | 2024 | openjdk.org/jeps/462 | JEP 505 历史节核对 |
| 5 | OpenJDK (Project Loom) | JEP 480: Structured Concurrency (Third Preview) | OpenJDK, JDK 23 | 2024 | openjdk.org/jeps/480 | JEP 505 历史节核对 |
| 6 | OpenJDK (Project Loom) | JEP 499: Structured Concurrency (Fourth Preview) | OpenJDK, JDK 24 | 2025 | openjdk.org/jeps/499 | JEP 505 历史节核对 |
| 7 | Pressler, R.; Bateman, A. | JEP 505: Structured Concurrency (Fifth Preview) | OpenJDK, JDK 25 | 2025 | openjdk.org/jeps/505 | 全文亲读（JDK-8340343），含 Joiner 语义与 open 工厂方法 |
| 8 | OpenJDK (Project Loom) | JEP 491: Synchronize Virtual Threads without Pinning | OpenJDK, JDK 24 | 2025 | openjdk.org/jeps/491 | OpenJDK JEP 索引核对 |
| 9 | OpenJDK (Project Loom) | JEP 506: Scoped Values | OpenJDK, JDK 25 | 2025 | openjdk.org/jeps/506 | OpenJDK JEP 索引核对（JDK 25 转正） |

## 二、专著

| # | 作者 | 题名 | 出版方 | 年份 | 标识 | 核验方式 |
|---|---|---|---|---|---|---|
| 10 | Goetz, B.; Peierls, T.; Bloch, J.; Bowbeer, J.; Holmes, D.; Lea, D. | Java Concurrency in Practice | Addison-Wesley Professional | 2006 | ISBN 9780321349606 | Cambridge iDiscover 目录与出版方元数据核对（Crossref 无此书 DOI，候选 DOI 10.5555/2382505 返回 404，已剔除该 DOI） |
| 11 | Lea, D. | Concurrent Programming in Java: Design Principles and Patterns, 2nd ed. | Addison-Wesley | 1999 | ISBN 9780201310092 | InformIT（Pearson 出版方店）页核对；含 Cancellation 覆盖 |
| 12 | Herlihy, M.; Shavit, N.; Luchangco, V.; Spear, M. | The Art of Multiprocessor Programming, 2nd ed. | Morgan Kaufmann (Elsevier) | 2020 | DOI 10.1016/c2011-0-06993-4; ISBN 9780124159501 | Crossref API 直取加 ScienceDirect 出版方页核对作者与版次 |
| 13 | Hoare, C. A. R. | Communicating Sequential Processes | Prentice-Hall | 1985 | ISBN 9780131532892 | Oxford CS 出版物页核对 |
| 14 | Dahl, O.-J.; Dijkstra, E. W.; Hoare, C. A. R. | Structured Programming | Academic Press | 1972 | ISBN 978-0-12-200550-3 | Crossref 书评记录（10.1002/spe.4380050313，Wiley）核对作者、出版方与年份 |
| 15 | Veen, R.; Vlijmincx, D. | Virtual Threads, Structured Concurrency, and Scoped Values | Apress Pocket Guides | 2024 | DOI 10.1007/979-8-8688-0500-4 | Crossref API 直取 |
| 16 | Veen, R.; Vlijmincx, D. | Virtual Threads in Java | Apress | 2024 | DOI 10.1007/979-8-8688-0181-5 | Crossref API 直取 |

## 三、书章

| # | 作者 | 题名 | 出处 | 年份 | 页码 | DOI | 核验方式 |
|---|---|---|---|---|---|---|---|
| 17 | Veen, R.; Vlijmincx, D. | Structured Concurrency | Virtual Threads, Structured Concurrency, and Scoped Values (Apress) | 2024 | 27-46 | 10.1007/979-8-8688-0500-4_2 | Crossref API |
| 18 | Veen, R.; Vlijmincx, D. | Scoped Values | Virtual Threads, Structured Concurrency, and Scoped Values (Apress) | 2024 | 47-64 | 10.1007/979-8-8688-0500-4_3 | Crossref API |
| 19 | Kautsch, A. I. | Structured Concurrency | Modern Concurrency on Apple Platforms (Apress) | 2022 | 73-88 | 10.1007/978-1-4842-8695-1_4 | Crossref API（Swift 结构化并发，他语言对照） |
| 20 | Issarny, V. | Concurrent Exception Handling | Lecture Notes in Computer Science | 2001 | 111-127 | 10.1007/3-540-45407-1_7 | Crossref API |
| 21 | Koomen, C. J. | Calculus of Communicating Systems | The Design of Communicating Systems (Springer) | 1991 | 11-26 | 10.1007/978-1-4615-4020-5_2 | Crossref API |
| 22 | Uselton, A. C. | Structured operational semantics for concurrency and hierarchy | Lecture Notes in Computer Science | 1993 | 418-427 | 10.1007/3-540-56503-5_42 | Crossref API |

## 四、期刊与会议论文

| # | 作者 | 题名 | 刊物/会议 | 年份 | 卷:页 | DOI | 核验方式 |
|---|---|---|---|---|---|---|---|
| 23 | Hoare, C. A. R. | Communicating sequential processes | Communications of the ACM | 1978 | 21:666-677 | 10.1145/359576.359585 | Crossref API 直取 |
| 24 | Dijkstra, E. W. | Letters to the editor: go to statement considered harmful | Communications of the ACM | 1968 | 11:147-148 | 10.1145/362929.362947 | Crossref API 直取 |
| 25 | Paprzycki, M. | Structured development of parallel programs | IEEE Concurrency | 1999 | 7:88-89 | 10.1109/mcc.1999.806989 | Crossref API |
| 26 | Lea, D. | A Java fork/join framework | ACM Java Grande Conference | 2000 | 36-43 | 10.1145/337449.337465 | Crossref API 直取 |
| 27 | Lea, D. | The java.util.concurrent synchronizer framework | Science of Computer Programming | 2005 | 58:293-309 | 10.1016/j.scico.2005.03.007 | Crossref API（目标刊同刊先例） |
| 28 | Flanagan, C.; Qadeer, S. | A type and effect system for atomicity | ACM SIGPLAN Notices (PLDI'03) | 2003 | 38:338-349 | 10.1145/780822.781169 | Crossref API |
| 29 | Boyapati, C.; Lee, R.; Rinard, M. | Ownership types for safe programming | OOPSLA'02 | 2002 | 211- | 10.1145/582419.582440 | Crossref API（页码按 Crossref 记录） |
| 30 | Bank, J. A.; Myers, A. C.; Liskov, B. | Parameterized types for Java | POPL'97 | 1997 | 132-145 | 10.1145/263699.263714 | Crossref API |
| 31 | Felber, P.; Reiter, M. K. | Advanced concurrency control in Java | Concurrency and Computation: Practice and Experience | 2002 | 14:261-285 | 10.1002/cpe.635 | Crossref API |
| 32 | Marlow, S.; Jones, S. P.; Moran, A.; Reppy, J. | Asynchronous exceptions in Haskell | ACM SIGPLAN Notices | 2001 | 36:274-285 | 10.1145/381694.378858 | Crossref API（取消语义经典；候选 DOI 10.1145/1133981.1134015 实为 Eventrons，已纠正） |
| 33 | Manson, J.; Pugh, W.; Adve, S. V. | The Java memory model | POPL'05 | 2005 | 378-391 | 10.1145/1040305.1040336 | Crossref API 直取 |
| 34 | Boehm, H.-J. | Threads cannot be implemented as a library | PLDI'05 | 2005 | 261-268 | 10.1145/1065010.1065042 | Crossref API 直取 |
| 35 | Lee, E. A. | The Problem with Threads | Computer | 2006 | 39:33-42 | 10.1109/mc.2006.180 | Crossref API 直取 |
| 36 | Chase, D.; Lev, Y. | Dynamic circular work-stealing deque | SPAA'05 | 2005 | 21-28 | 10.1145/1073970.1073974 | Crossref API 直取 |
| 37 | Blumofe, R. D.; Leiserson, C. E. | Scheduling multithreaded computations by work stealing | Journal of the ACM | 1999 | 46:720-748 | 10.1145/324133.324234 | Crossref API 直取（SFCS'94 版 10.1109/sfcs.1994.365680 同核） |
| 38 | Arora, N. S.; Blumofe, R. D.; Plaxton, C. G. | Thread Scheduling for Multiprogrammed Multiprocessors | Theory of Computing Systems | 2001 | 34:115-144 | 10.1007/s00224-001-0004-z | Crossref API |
| 39 | Lu, S.; Park, S.; Seo, E.; Zhou, Y. | Learning from mistakes: a comprehensive study on real world concurrency bug characteristics | ASPLOS'08 | 2008 | 329-339 | 10.1145/1346281.1346323 | Crossref API 直取（Crossref 题名字段为主标题，作者与 ASPLOS'08 出处一致） |
| 40 | Fonseca, P.; Li, C.; Rodrigues, R. | Finding complex concurrency bugs in large multi-threaded applications | EuroSys'11 | 2011 | 215-228 | 10.1145/1966445.1966465 | Crossref API |
| 41 | Jin, G.; Song, L.; Shi, X.; Scherpelz, J.; Lu, S. | Understanding and detecting real-world performance bugs | ACM SIGPLAN Notices (PLDI'12) | 2012 | 47:77-88 | 10.1145/2345156.2254075 | Crossref API |
| 42 | Nguyen, T. T.; Vu, P. M.; Nguyen, T. T. | An Empirical Study of Exception Handling Bugs and Fixes | ACM Southeast Conference | 2019 | 257-260 | 10.1145/3299815.3314472 | Crossref API |
| 43 | Romanovsky, A. | Practical exception handling and resolution in concurrent programs | Computer Languages | 1997 | 23:43-58 | 10.1016/s0096-0551(97)00006-4 | Crossref API |
| 44 | Elizarov, R.; Belyaev, M.; Akhin, M.; Usmanov, I. | Kotlin coroutines: design and implementation | Onward! 2021 | 2021 | 68-84 | 10.1145/3486607.3486751 | Crossref API（Kotlin 结构化并发设计） |
| 45 | de Vries, E.; Francalanza, A.; Hennessy, M. | Uniqueness Typing for Resource Management in Message-Passing Concurrency | EPTCS | 2010 | 22:26-37 | 10.4204/eptcs.22.3 | Crossref API |
| 46 | Sui, Y.; Ye, D.; Xue, J. | Static memory leak detection using full-sparse value-flow analysis | ISSTA'12 | 2012 | 254-264 | 10.1145/2338965.2336784 | Crossref API |
| 47 | Oikawa, S.; Tokuda, H. | User-level real-time threads | IEEE Workshop on Real-Time Operating Systems and Software | 1994 | 7-11 | 10.1109/rtoss.1994.292570 | Crossref API |
| 48 | Li, C.; Chen, R.; Wang, B.; Wang, Z.; Yu, T.; Jiang, Y. | An Empirical Study on Concurrency Bugs in Interrupt-Driven Embedded Software | ISSTA'23 | 2023 | 1345-1356 | 10.1145/3597926.3598140 | Crossref API |
| 49 | Wang, J.; Dou, W.; Gao, Y.; Gao, C.; Qin, F.; Yin, K. | A comprehensive study on real world concurrency bugs in Node.js | ASE'17 | 2017 | 520-531 | 10.1109/ase.2017.8115663 | Crossref API |
| 50 | Luo, Z. D.; Hillis, L.; Das, R.; Qi, Y. | Effective Static Analysis to Find Concurrency Bugs in Java | SCAM'10 | 2010 | 135-144 | 10.1109/scam.2010.20 | Crossref API |
| 51 | Zhang, Y.; Hao, S.; Dong, C.; Xue, Y.; Meredith, G. | Bridging traditional try-catch-finally and modern try-with-resources via automatic refactoring for Java exception handling | Automated Software Engineering | 2026 | 33 | 10.1007/s10515-026-00689-8 | Crossref API（资源管理近作） |

## 五、预印本与技术报告

| # | 作者 | 题名 | 出处 | 年份 | 标识 | 核验方式 |
|---|---|---|---|---|---|---|
| 52 | Gangamreddypalli, N.; Enea, C.; Qadeer, S. | Reduction for Structured Concurrent Programs | arXiv | 2026 | arXiv:2601.13341 | arXiv API（结构化并发形式化近作） |
| 53 | Ding, W. | Towards Runtime-Aware Observability for Java Virtual Threads | arXiv | 2026 | arXiv:2611.14999 | arXiv API |
| 54 | Wheeler, K. | Hierarchical resilience with lightweight threads | OSTI 技术报告 | 2011 | DOI 10.2172/1029809 | Crossref API（层级轻量线程，与嵌套作用域相关） |

## 六、灰色文献（不计入 54）

- Smith, N. J. Notes on structured concurrency, or: Go statement considered harmful（博客，2018）。结构化并发术语由 Sústrik 提出、Smith 推广（JEP 505 明文记载）；无 DOI，正文引用时以 JEP 505 的记载为据，不单独计入核实数。
- Goetz, B. Java theory and practice: Dealing with InterruptedException（IBM developerWorks 专栏）。无 DOI，不计入；中断语义以 JCIP（#10）与 JEP 444/453 为据。

## 七、剔除清单（核查未通过或不相关，不计入）

| 候选 | 处置 | 理由 |
|---|---|---|
| DOI 10.5555/2382505（拟作 JCIP） | 剔除该 DOI，书目以 ISBN 核实（#10） | Crossref 返回 404 |
| DOI 10.1016/j.scico.2005.07.006（拟作 Lea synchronizer） | 纠正为 10.1016/j.scico.2005.03.007（#27） | 前者实为 Puder 的 XML11 论文 |
| DOI 10.1145/1133981.1134015（拟作异步异常） | 纠正为 10.1145/381694.378858（#32） | 前者实为 Eventrons（PLDI'06） |
| Presupposition cancellation（10.1007/s11050-016-9122-7） | 剔除 | 语言学取消义，与并发取消无关 |
| Interference Cancellation RAKE Receiver（10.4028/www.scientific.net/amm.644-650.4152） | 剔除 | 通信信号处理，与任务取消无关 |
| TIMEOUT FROM CONCURRENT SCHEDULES（10.1901/jeab.1990.53-163） | 剔除 | 行为分析期刊，与系统超时无关 |
| Land Acquisition and Resource Development in India 等资源管理误配条目 | 剔除 | 题名关键词误配 |
| SpringerReference structured programming 条目（10.1007/springerreference_25828） | 剔除 | 百科条目，无作者卷页，不作学术引用 |
| arXiv 检索噪声（光子晶体、蛋白折叠等 6 条） | 剔除 | 检索误配 |
| Messing Around with Timeouts（10.3233/978-1-61499-886-0-567） | 剔除 | 合同法语境，非系统超时机制 |

## 八、与本文主张的对应

- 结构化并发定义与取消语义：#2、#3、#7、#15、#17、#44、#52。
- 显式取消与中断语义基线：#10、#11、#27、#32、#43。
- 虚拟线程执行底座：#1、#2、#8、#16、#53。
- 作用域与资源管理：#9、#18、#20、#45、#51。
- 完整性与泄漏的实证背景：#39、#40、#42、#46、#48、#49、#50。
- 调度与工作窃取（虚拟线程调度背景）：#26、#36、#37、#38。
- 结构化编程源头：#14、#23、#24、#25、#22。
