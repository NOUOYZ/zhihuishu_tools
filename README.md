# 智慧树 / Hike 教学平台工具

> ⚠️ **免责声明**：本项目仅供学习与技术研究使用。使用本工具可能违反平台用户协议，账号风险与使用后果由使用者自行承担。请勿用于商业售卖或代刷牟利。


> **版本：2026-12-08 v57** — 修复阅读理解大题提交后 0 分（子题答案改成父题 + child 数组提交）；阅读理解子题自动展开并带材料。 — 适配阅读理解题型：自动展开大题下的子题并带出阅读材料；延续 v55 的刷课按量模式。

## 这是什么

用于 Hike 教学中心（`hike-teaching-center.polymas.com`，后端为智慧树体系）的
**课程视频推进 + 作业自动作答** 工具。

业务 API 在 `cloudapi.polymas.com`，与 zhihuishu.com 共用账号体系。

> **发布包说明**：ZIP 只包含代码和文档，不包含 `cookies/`、`data/`、答案缓存或任何账号数据；首次使用请先执行登录/导入。

---

## 快速上手

```bash
pip install requests pycryptodome   # 两个第三方依赖（后者用于选修课的 AES/RSA）
python hike.py whoami --json        # 检查环境 + 已保存账号
python hike.py sync                 # 手机：从 Via 提取当前登录账号的 cookie
python hike.py login 张三           # 电脑：弹浏览器登录后自动保存 cookie（需 Edge/Chrome）
```

### 先选对取 cookie 的方式（按环境）

| 你的环境 | 用哪个 | 说明 |
|---|---|---|
| **手机 + Via + root** | **`sync`** | 读 Via 数据库，**只能取 Via 当前登录的那个号** |
| 电脑 + Edge/Chrome | **`login`** | 弹窗登录，自动抓 HttpOnly cookie，最省事 |
| 电脑无浏览器 / 企业策略禁调试 | **`import`** | F12 → Network → 复制 Cookie 请求头 |
| 手机无 root | **`import`** | 同上（同事在自己电脑登录后把 Cookie 头发你） |

> ⚠️ **手机上通常没有 Edge/Chrome，`login` 会直接报「没找到可用的浏览器」**，请改用 `sync` 或 `import`。
> ⚠️ `sync` 读的是 Via **当前登录态**：如果 Via 里换过号，同步出来的就是新号，旧号需要它重新登录后再同步。

### 命令总览

| 命令 | 作用 |
|---|---|
| `whoami` | 列出已保存的账号 |
| `sync` | 从 Via 浏览器自动提取当前登录账号的 cookie |
| `status` | 一次查看所有账号的课程进度 |
| `info <账号>` | 查看账号身份 + **cookie 有效性检测** + 课程数（无需 URL） |
| `tree <账号> <课程URL\|课程名>` | 拉取章节树，列出未完成任务（支持课程名，自动反查参数） |
| `run <账号> <课程URL\|课程名> [--videos N]` | 一键推完视频（加 `--dry` 只预览；`--videos N` 只刷前 N 个视频） |
| `tasks <账号>` | 列出所有待完成作业 |
| `history <账号> [课程名]` | **列出全部作业（含已提交 reviewed）**，不走待办；支持任意主修作业 |
| `task <账号> <序号\|ID>` | 查看作业题目（`--all` 显示全部） |
| `hwjson <账号> <序号\|ID>` | 导出作业完整 JSON（含 `isFill`/`blankCount`） |
| `hwjson <账号> <课程名> [作业名]` | **按中文名导出作业 JSON（含已交章节）**，不用记 homeworkId |
| `template <账号> <序号\|ID> [文件]` | **生成答案模板**，填空/选择通用 |
| `answers <账号> <序号\|ID> [文件]` | 导出平台标准答案（**仅选择题有效**） |
| `scores <账号>` | 查看当前账号全部作业成绩（动态读取，不再内置课程） |
| `elect <账号> [-v]` | 查看选修课开放状态（`-v` 列出全部测试名） |
| `courses <账号> [-v]` | **列出全部已选课程**（含没有待办的课） |
| `run <账号> <课程名或URL>` | 刷一门课（**传课程名即可，自动反查参数**） |
| `runall <账号> [关键词] [--dry] [--videos N]` | **课表体检 + 一键刷完所有可刷课程**；`--videos N` 每门课只刷前 N 个视频 |
| `redo <账号> <序号\|ID>` | **申请重做（需老师批准后才解锁）** |
| `--videos N` | 按量刷：只处理前 N 个未完成视频，按量模式不处理文档 |
| `risk <账号> <课程名>` | **风控安全阀**：交卷前检查学习状态/锁定/限流/异常次数，异常即中止 |
| `exam list <账号> [课程名]` | **列出选修课（新平台）的章节测试与截止时间** |
| `exam pending <账号> <课程名>` | **分别列出未完成待办章节、已完成章节及分数** |
| `exam show <账号> <课程名> <章节>` | **查看指定章节测试的完整题目**；`第N章测试` / `第N章单元测试` 两种叫法都兼容，找不到会列出可选 |
| `exam export <账号> <课程名>` | 批量导出该课程全部章节题目 |
| `pump <账号> <课程名> [章节]` | **逐题保存答案但不交卷**。4~7秒随机节奏 + 每3~4题长停顿；**连续失败 3 次自动中止本章**（`--max-fail N` 可调），避免被风控后继续施压。`--fast` 为 2~3秒/题且不插长停，供 App 快速保存。日志按账号独立落盘 |
| `exam submit <账号> <课程名> <章节> --yes [--force] [--achieve N]` | **交卷**：现场风控；默认未答满拒绝，`--force` 才允许强行提交；`--achieve` 可显式指定已保存题数 |
| `exam redo <账号> <课程名> <章节>` | 只读查重做资格；主观题加 `--yes` 才提交重做申请 |
| `exam debug <账号> <课程名>` | 诊断加解密链路（RSA/AES 往返自校验），不打开作业、不消耗作答次数 |
| `import [标签] --from-file <文件>` | **从浏览器复制的 cookie 导入（跨平台，无需 root）** |
| `import [标签] --from-string "..."` | 直接传 Cookie 头字符串 |
| `login [标签]` | **打开临时浏览器窗口，用户登录后自动读取并保存 cookie（跨平台，Agent 首选）** |
| `save <账号> <序号\|ID> [答案JSON]` | 只保存不提交（可反复覆盖） |
| `commit <账号> <序号\|ID>` | 只提交不答题 |
| `submit <账号> <序号\|ID> [答案JSON]` | save + commit 一条龙 |

### 参数说明

| 命令 | 参数 | 作用 |
|---|---|---|
| `save` / `submit` | `--auto` | 用平台标准答案作答（仅选择题） |
| `save` / `submit` | `--wrong N` | 故意错 N 题；`--wrong 0` 强制全对；不填则按题型自动判定 |
| `save` / `submit` | `--seed N` | 错题随机种子，不同人用不同种子→答案与分数都不同 |
| `save` / `submit` | `--workers N` | 并发线程数，默认 8 |
| `save` / `submit` | `--dry` | 仅预览映射，不发请求 |
| `submit` | `--save-only` | 等同单独执行 `save` |
| `commit` / `submit` | `--force` | 未答满也强制提交（默认中止） |
| `exam submit` | `--yes` | 必须显式确认交卷 |
| `exam submit` | `--force` | 已保存题数不足时仍强行交卷（默认拒绝） |
| `exam submit` | `--achieve N` | 显式指定已保存题数（正常不需要） |
| `login` | `--browser edge\|chrome` | 指定浏览器（默认自动查找 Edge/Chrome） |
| `login` | `--browser-path <exe>` | 直接指定浏览器可执行文件路径（或设 `HIKE_BROWSER_PATH`） |
| `login` | `--timeout N` | 最长等待登录秒数（默认 300） |

> ⚠️ 答案文件（`save` / `submit` 的最后一个参数）如果**不存在、不是合法 JSON、
> 没有答案或条目缺少 `questionId`**，会**直接报错中止**，不会静默降级成空答案；
> 指定 `--auto` 时答案文件会被忽略（输出里有提示）。

### 浏览器登录自动导入（`login`，仅限有 Edge/Chrome 的电脑）
cookie 过期 / 换电脑 / 首次使用时，**不需要用户碰 F12，也不需要 root 权限**。
> `login` 默认从**考试页**进入，一次登录同时拿到老平台和选修课新平台 cookie；
> 如果只想登教学中心，可设 `HIKE_LOGIN_URL=https://hike-teaching-center.polymas.com/`。
> ⚠️ **前提：本机已安装 Edge 或 Chrome。手机上通常两者都没有，请改用 `sync`（Android + Via + root）**
> **或 `import`（F12 复制 Cookie 头）。**

```bash
# 最常用：打开临时浏览器窗口，登录后自动读取并保存（标签可省略，自动识别姓名）
python hike.py login
python hike.py login 张三            # 覆盖更新指定账号（Agent 明确知道账号时用这个）
python hike.py login --browser chrome --timeout 600 --json
```

执行流程：

1. 工具自动查找本机 Edge / Chrome，用**临时用户目录**启动一个独立浏览器窗口（不影响日常浏览器）；
2. 用户在窗口里正常登录智慧树 / Hike 教学中心；
3. 工具轮询检测登录状态，通过 Chrome DevTools Protocol（CDP）读取浏览器已解密的 cookie；
4. 自动请求待办接口验证，通过后写入 `cookies/<标签>_cookie.txt`；
5. 关闭窗口并删除临时配置；**不会打印 cookie 内容**，也不会把 cookie 写入临时文件。

给 Agent 的用法：执行 `python hike.py login <账号> --json`，同时提示用户「请在弹出的浏览器
窗口里完成登录」；返回 `ok: true`（且 `data.cookieValid: true`）即已保存并验证通过。

> Windows / macOS / Linux 均可用（本机需装有 Edge 或 Chrome）。
> **无图形界面的服务器 / 容器里没有浏览器，请直接用 `import`（F12 复制 Cookie 头）。**
> 若提示「调试端口未就绪」，通常是安全软件/企业策略禁用了浏览器远程调试，
> 退回 F12 复制 Cookie 头 + `import` 即可。
> ⚠️ 浏览器 `login` 得到的 cookie 可能不含 nid token（`info` 里 nid 显示为空是正常的）；
> `save` / `submit` 会自动从作业详情接口取 `studentId`，不影响功能。

### 差异化规则（自动判定）

`--auto` 时，工具会按题型自动决定要不要让答案与他人不同：

| 作业类型 | 判断条件 | 行为 |
|---|---|---|
| **题多 + 选择题为主**（军事理论 57~100 题） | 总题数 > 10 且选择题占一半以上 | 得分**随机落在 85~100 分**（含满分），分数和错题位置都与他人不同 |
| **题少 或 开放题为主**（英语 2 大题） | 总题数 ≤ 10，或填空占一半以上 | 全部使用标准答案，**允许与他人相同** |

想手动控制：`--wrong 0` 强制全对，`--wrong 5` 指定错 5 题。

```bash
# 军事理论：自动差异化（得分随机落在 85~100 分，种子决定具体分数和错哪几题）
hike.py submit 张三 <homeworkId> --auto --seed 1101

# 英语填空：题少，答案可以相同（但填空题本来就无 --auto，需给答案文件）
hike.py save 张三 <homeworkId> ans_en.json
```

### 性能与可靠性

```
单请求（连接池）      0.33s   （首次 0.83s 含 TLS 握手）
saveAnswer 并发 8 路  0.02s/题
80 题保存             1.9s
单章完整流程          约 4~5s
```
待办列表是**被动查询**：传 `homeworkId` 时不拉待办，只有传「序号」或执行 `tasks` 才查。

#### 序号错位防护

**序号 = 当前待办列表里的第 N 条**，不是作业的固定编号。任何一份作业被交卷后
它会从列表消失，**后面所有作业的序号整体前移**。

实测踩过：先 `tasks` 看到「第 3 条 = 第五章」，交了第一章、第二章之后，
再用 `submit 3`，这时第 3 条已经变成别的作业了。

**机制：落盘快照 + 稳定 ID 比对**

| 环节 | 行为 |
|---|---|
| 写入 | `tasks` / `task` 成功后，把「序号 → activityTaskId + 作业名」写入 `data/seq_map_<账号>.json`（每个账号一个文件，避免并发覆盖） |
| 读取 | 任何按序号解析（`_resolve_hw`）都会读该文件 |
| 判定 | 先拉**最新**待办列表，与快照逐条比对 `activityTaskId`；不同 / 无快照 / 快照超 30 分钟 → **中止** |
| 兜底 | `activityTaskId` 为空时（如共享课未开放）改用作业名完全相等比对 |

> cookie 过期时，按序号解析会提示「登录已失效（code=401）」，**不会**误报成
> 「待办列表里没有第 N 条」（后者只代表序号越界）。

快照必须落盘，因为 `task 3` 和 `submit 3` 是**两个独立进程**，内存变量会丢。
所有走序号的命令（`save` / `commit` / `submit` / `redo` / `hwjson` / `template` / `answers`）
都经过 `_resolve_hw`，因此全部受保护。

```
❌ 序号已错位：tasks 时第 1 条是「第三章测试」，现在第 1 条是「第一章测试」。
   已中止，未提交任何答案。请重新 tasks 拿最新序号，或直接传 homeworkId。
```

**作业名匹配是「完全相等」，不做子串匹配** ——
`第一章 中国国防` 与 `第一章 中国国防（补考）` 互不通过。

**`_TODO_CACHE` 只用于显示和按 `homeworkId` 查找加速，不参与安全判定**（安全判定一律用新拉的列表）。

> ⚠️ 按序号操作前必须先执行 `tasks` / `task` 建立快照，否则会被安全检查中止；
> 直接传 `homeworkId` 不受影响。

**最稳的用法仍是直接传 `homeworkId`**，完全不经过序号逻辑：

```bash
python3 hike.py submit 张三 <homeworkId> --auto --wrong 8
```

> 注意：`data/seq_map_<账号>.json` 是防护依据，**不要手动编辑**。
> 想重新建立快照，重新执行一次 `python3 hike.py tasks <账号>` 即可。
> 过期快照文件会在下次 `tasks` / `task` 时自动清理。


#### 并发丢题与自动补写

高并发下服务端会限流，导致部分题目**静默没落库**（`saveAnswer` 返回 200 但没写入）。
实测同一份 100 题作业：

| `--workers` | 实际落库 |
|---|---|
| 8 | 78 / 100 |
| 3 | 98 / 100 |
| 1 | 100 / 100 |

现在 `save` 阶段保存完会自动核验，**发现缺失题目就串行补写**（最多 `MAX_FILL_ROUNDS = 3` 轮），
全部落库后才进入提交；仍补不齐则拒绝提交并报缺失题号。

所以默认 `--workers 8` 可以放心用，不用再手工降到 1。若极端情况提示
"补写 N 轮后仍缺失"，把 `--workers` 降到 1~3 重跑即可。

---

## 两种题型（重要）

### 选择题（`questionTypeId` = 1/2/4）

```json
{ "questionId": "<questionId>", "answer": "A" }
```

`answer` 是选项字母（多选如 `"AC"`），工具自动转成 `optionId` 数组。

标准答案可用：`answers` 命令或 `--auto`。

### 填空题（`questionTypeId` = 3）

```json
{ "questionId": "<questionId>",
  "result": ["Robert", "Thank you", "pleasure", "this is", "How do you do",
             "call me", "flight", "the hotel", "kind"] }
```

**关键差异：**
- `result` 是**纯文本数组**，按空位顺序，不是 `optionId`
- 数组长度必须等于空数（不足会漏答）
- `optionList` 的 `orderNo` 只是空位标记（`【1】【2】…`），`content` 为 `null`
- **平台不提供标准答案**（`isCorrect` 恒为 0），必须自己作答

用 `template` 命令可直接生成带正确空数的空模板。

---

## 作业提交的完整流程（2026-10 实测）

```
① examInit          建立作答会话   ← 不调则答案不落库
② saveAnswer × N    逐题保存        result 为 optionId 数组
③ examAnswersQuery  验证落库        ← 必须带 studentId，否则恒返回 []
④ submitHomework    提交            ← 只需 homeworkId + classId + courseId + term
```

### 判分真假的关键

**只看 `absScore` / `itemScoreVOList`，不要信接口返回码。**

`score` 字段是**试卷满分**（恒为 100），不是得分。
`batchSaveExamAnswers` 返回 `200/data=true` 但**不写入**，是假成功，已从代码移除。

---

## 核心接口（逆向结果）

### 待办作业列表

```
GET /student-course/stu/todo/findNoFinishTaskTotal?keyword=&type=&pageNum=1&pageSize=100
```

### 作业详情

```
POST /student-homework/homeworkStudent/getStudentHomeworkDetail
Body: {"term":20271,"courseId":"...","homeworkId":"...","groupId":""}
→ stuName / classId / status / absScore / submitTime / selectQuestionVO{paperId,examId}
```

### 试卷题目

```
POST /student-homework/homeworkStudentExam/queryExamInfo
Body: {term, courseId, homeworkId, examId, paperId, groupId}
```

### 标准答案（关键）

```
POST /question-base-platform/paperSolidification/findSolidifyList
Body: {"ids":["<examId>"], "isNeedAnswer":true, "isNeedAnswerAnalysis":true,
       "courseId":"...", "term":20271}
→ paperContent.groupList[].questList[].optionList[] 中 isCorrect=1 即正确答案
```

### 单题保存

```
POST /student-homework/homeworkStudentExam/saveAnswer
Body: {"homeworkId","studentId","paperId","examId","questionId",
       "result":["<optionId>", ...], "fileList":[], "child":[],
       "courseId","term":20271}
```

`studentId` 是账号 nid。

**`result` 的含义随题型变化：**

| 题型 | `result` 内容 |
|---|---|
| 选择题 | `optionId` 数组（多选放多个） |
| 填空题 | **纯文本数组**，按空位顺序，如 `["Robert","Thank you",...]` |

这点是实测确认的（填空题的 `result` 是纯文本数组，不是 `optionId`）。

### 验证落库

```
POST /student-homework/homeworkStudentExam/examAnswersQuery
Body: {"homeworkId","studentId","paperId","examId","courseId","term"}
→ data[] 每题的 result 和 answerScore
```

**漏掉 `studentId` 会恒返回空数组**，这是之前一直验证不了的坑。

### 提交

```
POST /student-homework/homeworkReview/submitHomework
Body: {"homeworkId","classId","courseId","term":20271}
```

只有这 4 个字段。传 `paperId`/`examId` 会导致提交无效。

### 申请重做（需老师批准）

```
POST /student-homework/homeworkStudentRedo/apply/redo
Body: {"homeworkId","courseId","classId","term":20271}
→ {"code":200,"data":true}
```

服务端用 `classId` 做 split，**缺它会报 500 `Cannot invoke "String.split(String)"`**。

⚠️ **返回 `data:true` 只代表「申请已提交」，不等于已解锁。**
实测申请后 `redoStatus=repeat_pass`、`rejectedReason=自动通过`，但作业状态**并不会立刻变回 `draft`**；
老师批准前 `submitHomework` 仍返回 700007「老师已批阅，无法重新作答」。
`hike.py redo` 会检查申请后的真实状态，未变 `draft` 时明确提示需等待批准。

### 视频进度上报

```
POST /student-course/study/student/record/report
Body: courseId, resourceId, startWatchTime, endWatchTime,
      startDate, endDate, studyTotalTime, clientType
```

服务端按 `studyTotalTime` 累加。

```
GET /student-course/study/student/resource/detail
→ endWatchTime / completeRate / duration / isFinished
```

```
POST /student-course/study/student/resource/queryTree
Body: {"libraryFolderId","classId","courseId","term":20271}
```

---

## 目录结构

```
hike_tools/
├── hike.py       统一入口（单文件，标准库 + requests + pycryptodome）
├── AGENTS.md     给 AI Agent 的使用说明（Agent 只需要读这个）
├── README.md     本文件（给人看）
├── cookies/      各账号 cookie（运行 login / import / sync 后自动创建，约 24h 有效）
└── data/         运行状态（首次运行自动创建）
    ├── answers/          各课程答案（<课程名>.json，pump 的输入）
    ├── pumping/          pump 进度日志（<账号>__<课程名>.json）
    ├── questions/        exam export 导出的题目
    ├── seq_map_*.json    序号快照（每个账号一个）
    ├── exam_ckeys.json   新平台 cKey 缓存
    ├── risk_state.json   风控检查结果缓存（300 秒）
    ├── last_course.json  tree 上次用的课程
    └── exams_*.json      exam export 的原始题目导出
```

---

## 课程数据

课程、班级、章节和作业 ID 全部从平台接口动态读取，脚本不再内置任何账号相关课程信息。

---

## 已知限制
- **填空题无标准答案接口**：`findSolidifyList` 对 `questionTypeId=3` 只返回空位标记，`isCorrect` 恒为 0，`content` 为 `null`。填空题只能靠人工/AI 作答，判分也只给整题分，不告诉哪一空错了
- **选修课 / 共享课章节测试在开放前**：`tasks` 里 `homeworkId` 为 `null`、`elect` 显示未开放、`task` 提示「尚未开放」都属正常；开放后重新 `tasks` 即可
- **已提交作业不再出现在待办**：用 `history <账号>` 查全部作业，或 `hwjson <账号> <课程名> [作业名]` 按中文名直接导出；内部走课程页 `activityTask/list` 动态查询
- **cookie 过期时按序号的命令会提示「登录已失效（code=401）」**，不会误报成「待办列表里没有第 N 条」
- **共享课 / 未开放作业（`activityTaskId` 为空）按序号操作**：会提示「该作业尚未开放」，不是「找不到该作业」
- **平台返回 503 / 502 / HTML 非 JSON**：平台临时故障，不是 cookie 问题；工具提示「平台暂时不可用」，稍等重试即可，别急着重登
- **`login` 打不开浏览器 / 提示「调试端口未就绪」**：安全软件或企业策略禁用了浏览器远程调试，退回 F12 复制 Cookie 头 + `import`

---

## 共享课（选修课）与时间线

### 两套平台的区分（重要，别搞混）

这个账号下有**两套完全不同的平台**，接口、加密、域名都不一样：

| | **老平台** | **新平台** |
|---|---|---|
| **对应课程** | 主修作业（`hikeAiCourse`）<br>军事理论 / 艺术欣赏 / 高等数学 / 大学英语 / 形势与政策 | 选修课（`shareCourse`）<br>初识人工智能 / 视频拍摄与处理 / 爱情之旅 / 摄影基础 |
| **业务域名** | `cloudapi.polymas.com` | `studentexam-api.zhihuishu.com`（考试）<br>`studyservice-api.zhihuishu.com`（学习） |
| **前端域名** | `hike-teaching-center.polymas.com` | `onlineexamh5new.zhihuishu.com` |
| **加密** | 常规参数 | **RSA + AES 双层**（全部参数包在 `secretStr` 里） |
| **握手** | 无 | `c/has?uid=<RSA密文>` 换 `rt.sl` 密钥（注意是 `c/has`，不是 `hasV2`） |
| **视频进度** | ✅ 本工具已打通（122/122、90/90） | ❌ 本工具未接 |
| **章节测试** | ✅ `submit` 直接支持 | ✅ `exam` / `pump` 系列支持 |

> 记忆口诀：**主修作业＝老平台（polymas），选修课＝新平台（zhihuishu）**。

### 进度为什么读不到

`courses` 的进度有两套来源：

| 课程类型 | 数据来源 | 能否读到真实进度 |
|---|---|---|
| 主修作业（`hikeAiCourse`，老平台） | `courseStudy` 接口 | ✅ 能（如 `100% 122/122`） |
| 选修课（`shareCourse`，新平台） | 平台只返回占位 `0%` | ❌ **读不到**，真实进度在新平台 |

所以 `courses` 对选修课显示 `- 选修课`，而**不是** `0%`。
平台返回的 `0%` 是占位值，不代表没学。显示「选修课」只表示本工具取不到进度，**不代表课程未开放**。

### 开放时间线

这些课**不是随时可做**，要等学校统一开放：

| 事项 | 时间 |
|---|---|
| 选修课章节测试/考试 **开放** | 以学校通知或 `elect` 输出为准 |
| 章节测试/考试 **截止** | 以 `elect` 输出为准 |
| 主修课各章 | 以 `tasks` 输出的截止时间为准 |

**开放前的正常表现**（遇到不要当故障）：

- `elect` 里测试的 `activityTaskId` 为空
- `queryTree` 返回空数组
- 共享课进度为占位 `0%`
- `runall` 直接跳过这些课

**为什么选修课视频刷课没做**

选修课走**新平台** `studyservice-api.zhihuishu.com`，与主修作业的老平台
`cloudapi.polymas.com` 是两套体系：

- 新平台所有请求都要 `secretStr`（RSA+AES 双层加密），需先握手拿 `rt.sl`
- 视频上报走 `saveCacheIntervalTimeV2`（180 秒一次），字段含每 2 秒一个观看点位的 `ewssw`
- 本工具目前只接了新平台的**章节测试**（`exam` / `pump`），视频进度接口尚未打通

---

## 跨平台使用（Windows / macOS / Linux / 交给 Agent 调用）

### 迁移方式

整个目录直接拷贝即可；除 `sync`（仅 Android）外，没有硬编码的平台路径：

```python
_HERE = os.path.dirname(os.path.abspath(__file__))
BASE_COOKIES = os.path.join(_HERE, 'cookies')   # 跟着脚本走
BASE_DATA    = os.path.join(_HERE, 'data')
```

建议 Python 3.7+；第三方依赖两个，其余全是标准库：

```bash
pip install requests pycryptodome
```

> `requests` 用于 HTTP；`pycryptodome` 用于选修课新平台的 AES-128-CBC 与 RSA 握手，
> **不装的话 `exam` / `pump` / `risk` 等选修课命令会直接报 ImportError**（其余命令不受影响）。
> 必须用 `pycryptodome`，不能用已停止维护的 `pycrypto`（Python 3.10+ 装不上且导入名冲突）。

验证：

```bash
python3 -c "import requests; from Crypto.Cipher import AES; print('deps OK')"
python3 hike.py whoami
```

### cookie 怎么来（电脑上不需要 root）

| 方式 | 是否需要 root | 说明 |
|---|---|---|
| **`hike.py login`** | 不需要 | **最省事**：工具自动开窗口，用户登录后自动抓取；Windows/macOS/Linux 通用，Agent 首选 |
| 从手机拷贝 `cookies/*.txt` | 不需要 | 安卓手机 Via 已登录过的话，直接拷文件 |
| 浏览器 F12 复制 Cookie 头 → `import` | 不需要 | 登录后手动复制，最稳的兜底方式 |
| 读 Chrome/Edge 的 cookie 库 | 不需要但麻烦 | cookie 是 App-Bound 加密的（v20），直接读库解不开 |
| 读 Firefox 的 `cookies.sqlite` | 不需要 | 明文存储，好读 |

> 注意：`sync` 命令依赖手机 Via 浏览器数据库，**电脑上不可用**。
> 电脑上优先用 `login`（自动弹浏览器），其次用 `import`（F12 复制）。

### import 用法

```bash
# 从文件（F12 里复制出来的 Cookie 头粘到文件里）
python hike.py import 张三 --from-file cookie.txt

# 直接传字符串
python hike.py import 张三 --from-string "CASLOGC=...; zhs-jt-cas=..."

# 标签可以省略，自动取 cookie 里的真实姓名
python hike.py import --from-file cookie.txt
```

支持自动清洗这些格式：
- Cookie 头原样、`Cookie:` 前缀、`curl -H 'Cookie: ...'` 外壳
- 多行粘贴（带换行）
- 带引号的值
- HAR 导出的 JSON cookie 数组
- 自动丢弃 `Path` / `Domain` / `Expires` / `Secure` / `HttpOnly` 等属性项

导入前会**实际请求待办接口验证**，失败默认不写入（`--force` 可强制）。

### 给 Agent / harness 调用：`--json`

任何命令后加 `--json` 都会输出统一结构：

```json
{
  "ok": true,
  "cmd": "courses",
  "data": { "account": "张三", "courses": [ ... ] },
  "logs": ["张三 — 课程列表（8 门）", "..."]
}
```

- `ok` 为 `false` 时**退出码为 1**，会识别「账号不存在」「❌」「拒绝提交」「已过期」等失败特征
- **非 `--json` 模式的退出码与 `--json` 一致**（0=成功 / 1=失败），脚本可直接用 `$?` 判断，不会出现「出错却 exit 0」
- `courses` / `scores` / `info` / `tree` / `login` / `tasks` / `task` / `hwjson`
  填充结构化 `data`；其余命令把可读文本放在 `logs`
- 示例：`hike.py courses 张三 --json | jq -r '.data.courses[].courseName'`

### 安全性提醒

`cookies/*.txt` 是**账号的完全控制权**。不要提交到 Git，不要上传到任何第三方服务。
`zhs-jt-cas` 有效期仅 24 小时，过期后需重新导入。
- `login` 使用临时浏览器配置，命令结束会自动关闭窗口并删除配置；cookie 只写入 `cookies/`，不会写临时文件
- Reqable 抓包时 Python 请求会因 MITM 证书报 `SSL: CERTIFICATE_VERIFY_FAILED`，已在 `hw_post`/`hike_get` 里加 `verify=False` + `proxies=None` 规避

> **2026-11-02 补丁**：`runall`/`run` 遇到 duration=0 的文档/PPT/PDF 时调用 `report(cookie, course, nodeId, 0, 1)` 标记完成；原有视频、作业、登录逻辑未改。

> **名称说明**：界面/输出中的“主修作业”对应原来的“老平台 AI 课”；“选修作业”对应原来的“选修课 / 新平台选修”。技术文档里仍保留老平台/新平台字样。

## 讨论题命令

主修课程里的 type=7 问答讨论题：

```bash
python3 hike.py topics <账号> [课程名]
python3 hike.py topic <账号> <课程名> <topicId> [--page N] [--size N]
python3 hike.py topic-reply <账号> <课程名> <topicId> --content "回复内容" [--force]
python3 hike.py topic-reply <账号> <课程名> <topicId> --content "..." --dry
```

- `topics` 只列出 type=7 讨论题，不混入普通作业。
- `topic` 查看题目详情和回复。
- `topic-reply` 发送回复；`--dry` 只预览不发请求。
- `history` 也会带出讨论题（`type=7`，有 `topicId`，没有 `homeworkId`）。

### 重复发送保护

`topic-reply` 发送前会查 `isUserReplied`，并按 `totalPage` 翻页查找当前账号自己的回复。

已回复时默认拒绝：

```text
❌ 该讨论题你已经回复过，脚本拒绝重复发送。
```

确实要再次回复时显式加 `--force`：

```bash
python3 hike.py topic-reply <账号> <课程名> <topicId> --content "..." --force
```

`topic` 命令会显示是否已回复；不回显回复正文。

### 历史列表讨论题状态（v32）

主修作业历史列表对 type=7 讨论题会补查一次讨论详情，校正 `isUserReplied`，避免活动列表状态滞后导致已回复仍显示未回复。

### HTML 登录/验证页诊断（v32）

智慧树新平台接口如果返回 HTML 而不是 JSON，脚本会识别为登录态失效或平台验证页，并提示重新登录，不再只显示「响应不是 JSON」。登录页也会额外收集 `taurusexam-api.zhihuishu.com` 的新平台 Cookie。

### 选修课验证页参数（v32）

打开新平台具体作业页时使用：
`#/webExamList/dohomework/<recruitId>/<stuExamId>/<examId>/<courseId>/<schoolId>/<meetCourseType>`。
`schoolId` 从 AI-POLY-UINFO 提取，`meetCourseType` 取自 getStudentHomework 目标项。

### 作业验证页回退

验证入口优先打开具体答题路由；如页面空白，回退到 `#/webExamList?eid=<recruitId>`，带上 recruitId 让考试列表正常加载课程数据。

### 网络重试与登录态区分（v32）

- `cloudapi.polymas.com` 等旧平台请求连接重置/超时会自动重试 2 次
- 登录态检测超时缩短为 10 秒
- 网络失败会显示「网络连接失败，暂不能判定登录失效」，不会直接误判 cookie 过期

### 客观题重做（v32）

`exam redo --yes` 不再只处理主观题：客观题也会调用 `saveCourseTran` 提交重做申请。
平台可能仍要求老师二维码/人工批准，App 会把返回结果显示出来。

### 新平台课程目录兜底（v32）

选修课读取/重做优先用新平台 `studentExam/.../exam/listAllRecruits` 获取课程与 recruitId，
旧平台待办接口异常时不再直接把选修流程判死。


### 简答 / 主观题（形势与政策等）

`template` 会把无选项的简答、论述、主观题输出为：

```json
{"questionId": "xxx", "result": ["在 result 第 0 项填文本答案"]}
```

修改 JSON 后直接：

```bash
python3 hike.py save <账号> <序号|ID> 答案.json
python3 hike.py submit <账号> <序号|ID> 答案.json
```

`save` 已支持选择/填空/简答混合整卷；简答题不需要 `--auto`（平台无标准答案）。


## 2026-11-11 v46
- 新增 `exam_open_hw_retry(cookie, course_id, exam_title, retries=2)`：
  - 遇到 HTML/响应不是 JSON 的验证页时自动刷新 ckey 并重试
  - 滑块/安全验证是终态，不自动死循环，交给验证页或 CLI `exam verify`


## 2026-11-11 v47
- 移除脚本内置的账号相关课程/作业 ID、班级和章节 ID。
- 课程、章节、作业改为平台接口动态读取。
- `scores` 改为读取当前账号全部作业，不再默认军事理论。
- `TERM` 可用环境变量 `HIKE_TERM` 覆盖。


## 2026-11-18 v53
- 主修作业列表包含所有非共享课课程，修复形势与政策等课程遗漏。
- 课程缺少 terms 时回退使用 TERM。


## 2026-11-18 v53
- 主修作业列表遍历全部学期，修复多学期课程遗漏。
- 讨论列表返回老师姓名。


## 2026-11-18 v53
- 主修列表保留讨论题（type=7），形势与政策等纯讨论课程可正常显示。
- 还原多学期遍历假设。


## App 集成（2026-11-16）

- App 的主修作业列表使用 `_hw_all_activities` 读取课程作业，并保留 type=7 讨论题。
- App 的选修作业列表使用 `exam_new_catalog`、`exam_hw_list`、`exam_hw_history`。
- 以上为 App bridge 侧集成，脚本命令和参数没有变化。


## 2026-11-18 v53
- 主修作业列表按课程并行请求，提升加载速度。


## 2026-11-18 v53
- 刷课预览并行探测课程，提升预览速度。


## 2026-11-18 v53
- 一键刷课多课程并行；视频推进步长 2.5~5 分钟随机。

## 更多文档

| 文件 | 内容 |
|---|---|
| [docs/COMMANDS.md](docs/COMMANDS.md) | 全部命令与参数 |
| [docs/API.md](docs/API.md) | 核心接口与状态判定 |
| [docs/PITFALLS.md](docs/PITFALLS.md) | 踩坑记录与缓存 |
| [AGENTS.md](AGENTS.md) | 给 AI Agent 的调用手册 |
| [CHANGELOG.md](CHANGELOG.md) | 版本更新记录 |
