# StudyBridge — DeepSeek 学习辅导 Agent Harness
**Scotty · AI × 教育心理学 × UX Research / Learning Experience Design**  
Portfolio prototype v0.7.1 · Python 3.10+ · 简体中文为主 · PDF 导入使用 pypdf（本地安装）

> StudyBridge 帮大学生理解学术任务、缩小选题范围、审视已有草稿并制定学习计划，保留学生的自主思考。重点是可测试的 Agent Harness，而不是仅仅套一层聊天界面。


## 🌐 在线体验（HR / 招聘方）

**[点击这里直接体验 StudyBridge](https://studybridge-scotty.jocundroot14.chatgpt.site)** · 无需安装、登录或 API Key。

在线版复用本仓库的 Python Harness、四个工作流、分步伴学及 Word/PDF 导入，在浏览器内运行。使用虚拟示例即可体验自动预览、提示、提交尝试及真实执行记录。在线版是明确标注的零模型调用演示；完整 DeepSeek 实时模式需按下方说明在本地运行。没有上传学生材料，也未部署生产级 DeepSeek 服务。

## 1. 三分钟上手（Mac）

下载并解压 ZIP，使用 Finder 打开该文件夹，然后在终端进入其中。确认 Python 版本为 3.10 或更高。

```bash
python3 --version
cd ~/Downloads/StudyBridge_v0.7.1
python3 -m pip install -r requirements.txt
python3 server.py
```

若解压目录不在 Downloads，请把实际目录拖到 Terminal 中的 `cd ` 命令后面。  
在 Safari 或 Chrome 打开 **http://127.0.0.1:8765**。选择 Rubric 拆解，点击「填入虚拟示例」，默认选择「分步伴学」，点「开始分步伴学」。如需 v0.6 的完整分析，切换到「快速分析」。

默认是**明确标识的离线模式**，本地规则与固定学习步骤产生可重复的输出，API 调用为 0。它不冒充 DeepSeek，不需注册或付费。PDF 需要安装 pypdf；纯文本、Word 与本地伴学仍可无第三方包运行。

### v0.7 新增：文档导入与分步伴学

- 导入 .docx（正文、表格）或文本型 PDF（≤80 页），单个文件 ≤8 MiB。选择文件后在本机自动预览并编辑 / 选择最多 6000 字符，确认后才进入任务材料；等待确认时锁住开始/继续，取消可恢复旧材料，确认新文件后提醒重启旧伴学会话；原始文件不发送给模型，不存盘。20,000 字符预览有截断提示。旧 .doc、加密、损坏、扫描版文件有明确提示；暂不提供 OCR。
- 每条工作流有四个渐进步骤。每一步说明目标、给一个不代写的日常例子、让学生用自己的话尝试。点击「我还是不懂」可取两级提示；提交后收到自查反馈；学生明确确认才前进，可返回修改并查看个人学习记录。
- 分步伴学的说明与提示是本地编写的课程支架，并非自动评估学习能力。选择实时模式时，只有提交有效尝试才发出一次 DeepSeek 反馈请求，每会话最多 12 次尝试；失败显示明确的本地反馈标签，不进行自动重试。学习记录仅暂存在当前服务内存，不评价答对与否。
- 示例文件位于 samples/，全部虚构。先用这些文件测试预览功能。

### 接通真正的 DeepSeek 模型

1. 前往 [DeepSeek 官方 API 文档](https://api-docs.deepseek.com/) 中的 API Key 入口，登录自己的 DeepSeek 开放平台账号，创建 API Key。网页免费聊天与 API 额度是分开的；请先查看自己的用量及 [官方价格](https://api-docs.deepseek.com/quick_start/pricing/)。
2. 停止演示服务（终端按 Ctrl+C），再执行：

```bash
python3 server.py --deepseek
```

3. 在终端隐藏输入 API Key；不要把 Key 放在聊天、项目代码、GitHub、简历、截图或任何公开文件里。程序只在本次服务进程中保留交互输入的 Key，也支持已配置的环境变量 `DEEPSEEK_API_KEY`。如希望本地保存配置，可复制 `.env.example` 为 `.env` 并在本地填写；仅加载 DEEPSEEK_API_KEY 与 DEEPSEEK_MODEL，系统已有环境变量优先。真实 .env 不得提交或分享。  
4. 刷新浏览器，运行模式切换到「DeepSeek · 实时模型」，用**虚拟示例**运行一次。查看 trace 中实际的工具调用以及请求、token 计数。
5. 模型默认使用 `deepseek-flash`（依据官方 Chat Completions 文档），可在本地设置 `DEEPSEEK_MODEL` 选择同一 API 支持的其他 DeepSeek 模型。不会替换到其它供应商。

v0.6 历史验收：2026-12-24，项目所有者在 macOS / Python 3.15.3 / Chrome 实测 **4/4 DeepSeek 实时工作流通过**，每项两次模型请求，无修复重试，耗时 2.575–3.844 秒；67 项自动化测试与 HTTP 冒烟测试也通过。详见 [测试报告](docs/TEST_REPORT.md)。这不是模型质量评估或真实用户成果。

**v0.7 开发验收：102 项自动化测试通过**（含原 67 项、15 项文档、15 项伴学、5 项本地 HTTP 集成），前端采用真实 HTTP 后端的 DOM fixture 测试通过。Mac/Python 3.15.3 上本人完成 v0.7 的 102 项测试（0.596s）及 Word 导入、实时 Rubric 伴学反馈，v0.7.1 上确认 PDF 自动预览及材料可用。完整四步伴学、全部工作流的实时伴学与移动端视觉仍待验收。

## 2. 设计目标

| 用户问题 | 功能 | 学习设计 |
|---|---|---|
| 不知道 rubric 如何落实到写作 | Rubric 拆解：关键词及比例线索、要求自查 | 明确目标、形成自我监控 |
| 选题太宽，无法回答 | 研究选题：对象/问题线索、范围与证据自查 | 苏格拉底式追问、渐进支架 |
| 草稿有内容，但不清楚逻辑问题 | 草稿反馈：结构、连接词、引文样式线索 | 形成性反馈、独立修改 |
| 没有清晰的学习节奏 | 学习计划：期限线索和阶段 | 自我调节学习、反思 |

四种场景共用同一 Harness。工具均为本地只读规则，避免把句法线索误认为可信来源、正式评分或研究质量结论。

## 3. Agent Harness 架构

以下为保留的快速分析路径；v0.7 的本地文档预览与分步伴学路径见 [架构补充](docs/ARCHITECTURE.md)。

```
               Browser UI / User
                      │
               Input & integrity gate
                      │
        ┌──── Local workflow routing ────┐
        │ rubric / topic / draft / plan │
        └──────────────┬─────────────────┘
                       │
            Session context (≤4 summaries)
                       │
        DeepSeek tool-call request (live)
                       │
         Whitelist + exact-argument validation
                       │
       Local read-only analysis tool + result
                       │
          DeepSeek JSON coaching response
                       │
         Schema check + max 1 repair attempt
                       │
           Answer + operational trace + usage
```

- **Orchestration:** 用户主动选择工作流（不是 LLM 自动分类），服务端绑定唯一允许的工具；最多三次模型请求，包括一次工具请求、一次生成及可能的一次修复请求。
- **Tool execution:** 文档材料在服务器绑定，不允许模型替换工具参数；严格校验白名单、参数与 JSON。
- **Context management:** 最近四轮任务摘要；最多保留 50 个运行时会话；刷新或清除会话后不复用前端 ID。服务器重启自动清空。不写数据库或磁盘。
- **Guardrails:** 对显式代写、伪造和绕过检测的关键词实施本地拦截；模型系统指令限制学术不诚信和虚构证据；输出字段、长度和列表范围验证。该机制是原型级防护，并非全面的安全保证，也不是内容事实核查。
- **Observability:** 显示实际操作阶段、工具名、状态、相对时间偏移、模型请求尝试次数和 API 已返回 token；失败时保留已完成步骤及已知计量；没有暴露模型的私有思维链。
- **Failure handling:** 无 Key、API 网络/HTTP 错误、工具错误、结构错误都明确反馈；不悄悄切换模型或伪装成实时结果。

## 4. 文件结构

```text
StudyBridge/
├── .env.example              # 可选的本地配置模板
├── requirements.txt           # 本地 PDF 解析依赖 pypdf
├── requirements-dev.txt       # 可选浏览器测试依赖
├── server.py                 # localhost HTTP API 与静态界面
├── harness.py                # 快速分析 harness（v0.6 核心）
├── guided.py                 # 分步伴学会话、提示、反馈及自查推进
├── document_import.py        # 本地文件文本层提取
├── samples/                  # 虚构 Word 和 PDF 示例
├── static/index.html         # 响应式工作台
├── tests/test_harness.py     # 原 67 项单元/模拟协议测试
├── tests/test_document_import.py # 15 项文档解析测试
├── tests/test_guided.py        # 15 项分步伴学状态与模拟协议测试
├── tests/test_v07_http.py      # 5 项真实本地 HTTP 集成
├── tests/smoke_http.py       # HTTP 端到端冒烟测试
├── tests/smoke_http_error.py # 注入模拟 provider 检验实际 HTTP 502 响应
├── tests/smoke_frontend.js   # Node.js DOM fixture 验证错误/成功渲染逻辑
├── tests/smoke_browser.py    # 可选浏览器测试；需自行安装 Playwright + Chromium
├── tests/evaluate_demo.py  # 12 个虚拟案例的确定性回归
├── evaluations/synthetic_cases.json # 虚拟案例及人工评审目标
├── docs/EVALUATION_PROTOCOL.md # 实时模型人工评估协议（未执行）
├── docs/PORTFOLIO.md        # 项目叙事、面试演示、简历表述
├── docs/TEST_REPORT.md       # 验证结果及尚未验证事项
└── README.md
```

## 5. Test / Evaluation

```bash
python3 -m unittest discover -s tests -v
python3 tests/smoke_http.py
python3 tests/smoke_http_error.py
# 可选：Node.js 前端逻辑测试（非真实浏览器）
node tests/smoke_frontend.js
node tests/smoke_v07_frontend.js
python3 tests/evaluate_demo.py
```

可选真浏览器测试：

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium
python3 tests/smoke_browser.py
python3 tests/smoke_v07.py
```

测试真实模型时使用匿名虚拟材料，分别记录任务符合度、指导质量、信息依据、输出结构、工具调用成功率和是否越过学术诚信边界。不要将测试样本的模拟结果描述成真实用户数据。

## 6. 隐私及边界

本仓库的 Python HTTP 服务只在 localhost 运行，未提供多租户身份验证、持久化数据库或生产部署；另有不调用真实模型的公开浏览器体验版。实时模式会把当前材料和会话内摘要发送给 DeepSeek API；使用匿名、虚拟材料，避免真实学生的姓名、作业、个人数据或未获允许的机构资料。供面试展示时使用模拟任务。不要把这个未经生产安全评估的本地版本直接暴露在公网。

参考： [DeepSeek Chat Completions](https://api-docs.deepseek.com/api/create-chat-completion/) · [Tool Calls](https://api-docs.deepseek.com/guides/tool_calls/) · [JSON Output](https://api-docs.deepseek.com/guides/json_mode/)。

教育机制：基于 Bloom 任务动词的自查提示、研究可回答性清单、论证结构自查、明确假设的学习时间预算。理论出处及真实模型评价方案见 docs/EVALUATION_PROTOCOL.md；200 words/h 只是示例，非研究支持的标准。

Academic integrity: the local heuristic distinguishes explicit requests (block), concept mentions/legitimate discussion (discuss), ordinary coaching (allow). Category, rule ID and span only on block; no original material in trace. This is not comprehensive intent detection or prompt-injection resistance.

UI: four direct scaffolding card families; an educational time-budget scenario; grouping for adjacent matched model-request trace pairs; raw trace JSON for review. Architecture markers are based only on returned events — the pending state is not streaming progress. Desktop Chrome manual smoke acceptance passed; full automated browser and mobile visual acceptance are pending.

## Portfolio delivery · December 2026

![StudyBridge architecture](docs/architecture.svg)

- [Case study: learning experience and engineering design](docs/CASE_STUDY.md)
- [Architecture / data flow and tradeoffs](docs/ARCHITECTURE.md)
- [Resume descriptions (Chinese & English, AI-assisted prototype)](docs/RESUME.md)
- [Interview demo and Q&A](docs/INTERVIEW_DEMO.md)
- [Local acceptance and GitHub release checklist](docs/RELEASE_CHECKLIST.md)
- [Test report](docs/TEST_REPORT.md) and [evaluation protocol](docs/EVALUATION_PROTOCOL.md)

v0.7.1 adds automatic local document preview with explicit confirmation and a progressive learning state machine. Mac owner acceptance covers four v0.6 live quick workflows, v0.7 live Rubric guided feedback, and v0.7.1 PDF preview. Full guided completion across modes, mobile visual checks, formal model-quality testing, learner outcomes and public deployment remain pending.
