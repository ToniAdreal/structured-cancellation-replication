# SCP 线期刊核查 — Java 结构化取消合成场景实验

核查日期：2026-12-19（页面抓取 2026-11-11）。核查来源：ScienceDirect 期刊页与 Guide for Authors（亲读全文）、Open Access options 页。

## 选定：Science of Computer Programming（Elsevier）

- Scope 契合：期刊覆盖软件系统全生命周期方法，明确包含「design, implementation and evaluation of programming languages」；Research Papers Track 的第 3 线 Experimental software technology「open for expositions on implementations of and experiments with novel programming languages, systems and methods」。本稿为 Java 新并发 API（StructuredTaskScope，JEP 453/505 预览）的合成场景实证评估，落入该线。
- 同刊先例：Lea, D. The java.util.concurrent synchronizer framework, SCP 58 (2005) 293–309（LITERATURE_CHECK #27），Java 并发机制实证在本刊有直接先例。
- 模板：Elsevier elsarticle（LaTeX 双栏允许；Word 须单栏）。本稿用 elsarticle.cls（CTAN elsarticle 包生成）加 elsarticle-num.bst，编号引用按出现顺序。
- 摘要：不超过 250 词，自包含，避引用与生僻缩写。
- Keywords：1–7 个英文关键词。
- Highlights：投稿时必填，3–5 条，每条不超过 85 字符（含空格），单独可编辑文件提交。本稿 Highlights 已按此规格写入稿件 front matter，投稿时另拆文件。
- 图表：图须逐图在正文引用、按出现顺序编号、独立文件提交；向量图 EPS/PDF，照片类最低 300 dpi；表格可编辑文本、逐表引用、有表注、不用竖线与底纹。本稿 16 图以 PDF（矢量）与 300 dpi PNG 双格式渲染。
- 参考文献：编号制，按正文出现顺序；含 DOI 者给出 DOI；期刊名按 LTWA 缩写（录用后由期刊套版，投稿时格式一致即可）。
- CRediT：通讯作者须以 CRediT 角色声明作者贡献。单作者稿在声明节列明全部适用角色。
- 费用：混合刊。订阅路线「No publication fee charged to authors」；开放获取 APC 为 USD 3,150（Original Articles，出版方现行页）/ USD 2,670（旧页）。本稿走订阅路线，零费用。订阅文章 48 个月后进入 Open Archive 免费开放；绿色自存档 embargo 24 个月。
- 审稿：单盲（single anonymized），至少两位审稿人。
- AI 披露：须在参考文献前设节「Declaration of generative AI and AI-assisted technologies in the manuscript preparation process」声明生成式 AI 使用；图件政策允许 AI 支持解释性图（流程图、概念图）与由底层数据经可复现方法直接导出的可视化，禁止用 AI 制造或篡改代表一手观测数据的图像。本稿全部数据图由脚本自冻结数据渲染，AI 仅用于版式参考与语言编辑，声明节如实写明；图注不逐图加 AI 标注（政策要求对「用生成式 AI 工具创建的图像」在图注披露；本稿数据图为脚本渲染，框架图与逻辑图为脚本绘制的解释性图，均非 AI 生成图像，故以总声明覆盖，并在声明中说明 AI 用于图件版式设计参考）。

## 备选排序

1. Journal of Systems and Software（Elsevier）：覆盖软件工程全领域，要求结论有实证/仿真/形式化证据，欢迎复制研究与负结果；订阅路线零费用（OA APC USD 3,670）。本稿的合成场景定位与 JSS 的「独立于具体应用域的新知识」要求契合度次于 SCP 的编程语言评估线；且 JSS 线另有同批稿件在投该刊，避开同刊并发。
2. Information and Software Technology（Elsevier）：偏软件开发实践改进与实证软件工程，系统性文献研究为其强项；订阅路线零费用（OA APC USD 3,820）。本稿是编程语言机制评估而非开发实践研究，契合度弱于 SCP 与 JSS。

## 投稿前复核项（投稿时执行）

- 投稿前 7 天内复核 SCP Guide for Authors 的费用、Highlights 规格与 AI 披露措辞。
- Highlights 拆为独立文件（文件名含 highlights）。
- 竞争利益声明用出版方 declarations tool 生成 docx 上传；本稿声明节已写「无」。
- 数据可用性：Option B（鼓励寄存并引用数据集）；本稿数据寄存于 GitHub 复现仓并在 Data availability 节给出链接。
