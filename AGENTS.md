# AGENTS.md — 给 AI Agent 的使用说明

> **版本：2026-12-01 v55** — 刷课新增 `--videos N` 按量处理；延续 v54 的隐私清理与无缓存发布。

你正在操作一个**智慧树 / Hike 教学平台**的课程与作业工具。
所有操作通过命令行执行：`python hike.py <命令> [参数] [--json]`

> 人是通过 `README.md` 了解这个项目的。**你只需要读本文件**。

---

## 零、先分清两套平台（最容易搞错的地方）

同一个账号下有**两套完全不同的平台**，接口、加密、域名全都不一样：

| | **老平台** | **新平台** |
|---|---|---|
| **对应课程** | 主修作业 `courseType=hikeAiCourse`<br>军事理论 / 艺术欣赏 / 高等数学 / 大学英语 / 形势与政策 | 选修课（共享课）`courseType=shareCourse`<br>初识人工智能 / 视频拍摄与处理 / 爱情之旅 / 摄影基础 |
| **业务域名** | `cloudapi.polymas.com` | `studentexam-api.zhihuishu.com`（考试）<br>`studyservice-api.zhihuishu.com`（学习） |
| **加密** | 常规参数 | **RSA + AES 双层**，全部参数包在 `secretStr` |
| **命令** | `submit` / `scores` / `run` / `runall` | `exam` / `pump` / `elect` |
| **视频进度** | ✅ 已打通 | ❌ 未接（显示「选修课」） |

> 记忆口诀：**主修作业＝老平台（polymas），选修课＝新平台（zhihuishu）**。
> `courses` 输出里 `progressNote` 为 `选修课` 时，指的是新平台课程读不到进度，**不是课程没开放**。

---

## 一、先确认环境

```bash
pip install requests pycryptodome   # 两个第三方依赖
python hike.py whoami --json
```

> 环境要求：Python 3.7+。有图形界面的电脑可用 `login`（弹浏览器登录后自动取 cookie）；
> 服务器 / 无图形界面（没有浏览器）的环境请改用 `import`（F12 复制 Cookie 头）。
>
> **依赖说明**：`requests` 用于 HTTP；`pycryptodome` 用于选修课新平台的 AES-128-CBC 与 RSA 握手。
> 缺 `pycryptodome` 时 `exam` / `pump` / `risk` 会抛 ImportError（其余命令不受影响）。
> 必须用 `pycryptodome`，不能用 `pycrypto`（Python 3.10+ 装不上）。
>
> **取 cookie 的方式按环境选**（详见第五节）：
> - 手机 + Via + root → **`sync`**（只取 Via 当前登录的账号）
> - 电脑 + Edge/Chrome → **`login`**
> - 无浏览器 / 手机无 root → **`import`**
>
> ⚠️ **手机上通常没有 Edge/Chrome，`login` 会直接报「没找到可用的浏览器」**，不要按 `login` 引导用户。

`whoami` 成功说明环境正常。返回里能看到已保存的账号列表。

**如果 `whoami` 返回空列表**：`cookies/` 目录里没有账号文件，需要让用户导入（见第四节）。

---

## 二、命令速查

所有命令都支持 `--json`（强烈建议始终加）。

### 账号与环境

| 命令 | 作用 |
|---|---|
| `whoami` | 列出已保存账号（标签/姓名/userId/nid） |
| `login [标签]` | **打开临时浏览器窗口让用户登录，登录后自动读取并保存 cookie**（跨平台，Agent 首选） |
| `import <标签> --from-file <文件>` | 导入 cookie（用户已手动复制 Cookie 头时用这个） |
| `info <账号>` | 身份 + **cookie 有效性检测** + 课程数（无需 URL） |
| `status` | 各账号进度（**依赖 data/last_course.json**，没跑过 `tree` 时只会提示） |

> ⚠️ `sync` 是 Android 专用（读手机 Via 数据库），**电脑上不可用**。
> 电脑上刷新 cookie 优先用 `login`（自动弹浏览器让用户登录），其次用 `import`（F12 复制）。

### 课程刷课

| 命令 | 作用 |
|---|---|
| `courses <账号>` | 列出全部已选课程（含进度、类型） |
| `runall <账号> [--videos N]` | **课表体检 + 自动刷完所有可刷课程**（最常用）；N 为每门课前 N 个视频 |
| `runall <账号> <关键词> [--videos N]` | 只处理匹配的课程；N 为每门课前 N 个视频 |
| `runall <账号> --dry` | 只预览，不实际执行 |
| `run <账号> <课程名> [--videos N]` | 刷单门课（传课程名即可，无需 URL）；N 为只刷前 N 个视频 |
| `tree <账号> <课程URL\|课程名>` | 查看章节树和未完成资源（支持课程名，自动反查） |

### 作业

| 命令 | 作用 |
|---|---|
| `tasks <账号>` | 列出待完成作业 |
| `history <账号> [课程名]` | 列出全部作业（含已提交 reviewed），支持任意主修作业 |
| `task <账号> <序号\|ID>` | 查看题目（默认每组 3 题，`--all` 显示全部） |
| `hwjson <账号> <序号\|ID>` | 导出作业完整 JSON（题型/isFill/blankCount/选项），供你作答 |
| `hwjson <账号> <课程名> [作业名]` | 按中文名导出作业 JSON（含已交章节），不用记 homeworkId |
| `submit <账号> <序号\|ID> --auto` | **自动作答并提交** |
| `submit <账号> <序号\|ID> --auto --seed N` | 同上，用种子控制错题位置 |
| `save <账号> <序号\|ID> --auto` | 只保存不提交 |
| `commit <账号> <序号\|ID>` | 只提交（答案需已保存） |
| `redo <账号> <序号\|ID>` | **申请重做，需老师批准后才解锁** |
| `scores <账号>` | 查看成绩 |
| `scores <账号> all` | 查看全部作业成绩 |

> `save` / `submit` 的完整参数：`--auto` `--wrong N` `--wrong 0`（强制全对）
> `--seed N` `--workers N` `--dry` `--save-only` `--force`
> ⚠️ 按「序号」操作前必须先执行 `tasks` / `task` 建立序号快照（否则会被安全检查中止）；
> 直接传 `homeworkId` 不受影响。
> ⚠️ 答案文件不存在 / 不是合法 JSON / 没有答案 → **直接报错中止，不会静默降级**；
> `--auto` 会忽略答案文件（输出里有提示）。

### 选修课 / 考试
| 命令 | 作用 |
|---|---|
| `elect <账号>` | 查看选修课章节测试的开放状态 |
| `elect <账号> -v` | 附带每场测试的名称与截止时间 |
| `answers <账号> <序号\|ID>` | 导出标准答案（选择/判断/填空；填空返回文本数组） |
| `stdanswers <账号> <课程名> [作业名]` | 按中文名导出标准答案；选择 answer，填空 result |
| `template <账号> <序号\|ID>` | 生成答案模板 |
| `exam list <账号> [课程名]` | 列出选修课（新平台）章节测试与截止时间 |
| `exam pending <账号> <课程名>` | 分开列出未完成待办章节、已完成章节及分数（对应 App 的可选章节/已完成章节） |
| `exam show <账号> <课程名> <章节>` | 查看指定章节的完整题目（章节名找不到会报错并列出可选） |
| `exam export <账号> <课程名>` | 批量导出该课程全部章节题目到 `data/questions/` |

### 风控与提交安全
| 命令 | 作用 |
|---|---|
| `risk <账号> <课程名>` | **交卷前必跑**：查学习状态/课程锁定/答题锁定/限流/异常次数，任一异常即判定不安全 |
| `pump <账号> <课程名> [章节]` | 逐题保存答案但**不交卷**，4~7 秒随机间隔 + 每 3~4 题长停顿，供用户在 App 核对。`--fast` 为 2~3 秒/题且不插长停，供 App 快速保存。日志按「账号+课程」独立落盘，多人做同一门课互不覆盖 |
| `pump ... --dry` | 只打印计划，不发任何请求（安全预演） |
| `pump ... --max-fail N` | 连续失败 N 次即中止本章，默认 **3**（防止被风控后继续施压） |
| `exam debug <账号> <课程名>` | 诊断 RSA/AES 加解密链路（往返自校验），不打开作业、不消耗作答次数 |
| `exam submit <账号> <课程名> <章节> --yes [--force] [--achieve N]` | 交卷（必须显式 `--yes`）；提交前**现场**跑风控，不使用旧缓存；未答满默认拒绝 |
| `exam fastsubmit <账号> <课程名> [章节]` | 从答案文件逐题保存后直接交卷（跳过题数/风控/--yes，模仿 App 快速交卷） |
| `exam submit ... --fast` | 已单独保存答案后，快速交卷（跳过题数/风控/--yes） |
| `exam redo <账号> <课程名> <章节>` | 只读查重做资格（checkAnswers / getIsObject / redoNum）；主观题加 `--yes` 才申请；全部交完的课也可用 |

> `risk` 的 5 项检查全部走真实接口（`appcomm-live-api` module 9、`studyservice-api` module 11）。
> 任何一项 `data` 为空、返回缺失或未知值也判 unsafe（宁可误拦）。检查结果缓存 `RISK_SAFE_TTL=300` 秒，
> 但 `pump` 和 `exam submit` 已改为**每次现场检查（use_cache=False）**。
> ⚠️ `risk` 只能检测平台侧锁定/限流/异常，**不能检测分数错误、误提交或答案正确性**；
> 例如已提交 0 分的章节仍可能显示安全，这是预期的边界。

---

## 三、输出格式（重要）

加 `--json` 后统一返回：

```json
{
  "ok": true,
  "cmd": "courses",
  "data": { ... },
  "logs": ["人类可读的文本行", "..."]
}
```

### 判断成功的规则

1. **先看 `ok`**，为 `false` 时**退出码是 1**，表示失败
2. `ok=false` 的常见原因：账号不存在、cookie 过期、作业已提交、答案未落库
3. `data` 是结构化结果；`logs` 是给人看的文本
4. **退出码在 `--json` 与非 `--json` 模式下一致**（0=成功，1=失败），脚本可放心用 `$?` 判断；
   `runall` 有跳过课程（共享课/未开放）不算失败，跳过明细看输出

### 各命令的 data 结构

**`courses`**
```json
{"account": "张三", "shareCourseNote": "...", "courses": [
  {"courseName": "...", "courseId": "...", "courseType": "hikeAiCourse|shareCourse",
   "typeLabel": "主修|共享课",
   "progress": "100%" | null,
   "progressNote": "122/122 | 待开放 | 无资源",
   "totalResourceNum": 122, "hasStudyCount": 122,
   "origenProgress": "0%", "teachers": [...], "termName": "...", "url": "..."}
]}
```

**看 `progress` 时要区分三种情况：**

| `progress` | `progressNote` | 含义 |
|---|---|---|
| `"100%"` 等数字 | `122/122` | 真实进度，可信 |
| `null` | `选修课` | **选修课**，走新平台，本工具无数据；**不代表未开放** |
| `null` | `无资源` | 主修作业但内容未上传 / 无章节节点 |

> ⚠️ **不要把 `progress: null` 当成 0% 未学**。选修课的 0% 是平台自己返回的占位值，
> 真实进度在新平台（可选课页面）才能看到，本工具读不到。

**`scores`**
```json
{"account": "张三", "course": "军事理论", "fullMark": 500, "total": 477.0,
 "chapters": [{"name": "第一章 中国国防", "homeworkId": "...",
               "score": 94.0, "status": "reviewed", "detail": "已答 94/100"}]}
```

**`login`**
```json
{"account": "张三", "label": "张三_cookie", "cookieValid": true, "todoCount": 41,
 "saved": true, "browser": "edge", "file": ".../cookies/张三_cookie.txt"}
```

**`tasks`**
```json
{"account": "张三", "total": 20, "tasks": [
  {"seq": 1, "homeworkId": null, "courseId": "...", "courseName": "茶艺与茶文化",
   "title": "第一章测试", "startTime": "...", "endTime": "..."}]}
```

**`task`**
```json
{"account": "张三", "seqOrId": "1", "courseName": "...", "title": "...",
 "homeworkId": "...", "deadline": "...", "status": "draft",
 "fullScore": 100, "questionNum": 10, "typeNum": 1}
```

**`hwjson`**（完整作业 JSON，供 AI 作答）
```json
{"account": "张三", "courseName": "...", "title": "...", "courseId": "...",
 "homeworkId": "...", "paperId": "...", "examId": "...",
 "questions": [{"questionId": "...", "type": "单选", "typeId": 1, "score": 2,
                "content": "...", "isFill": false, "blankCount": 0,
                "options": [{"order": "A", "text": "..."}]}]}
```

**其余命令**（runall / elect / import 等）：结构化数据在 `logs` 里，`data` 可能为空。此时按文本解析或直接转述给用户。

---

## 四、进阶机制（了解这些能少踩坑）

### 差异化作答

`--auto` 会按题型自动决定是否与他人不同：

- 总题数 > 10 且选择题过半 → 得分**随机落在 85~100 分**（含满分），种子决定分数与错题位置
- 题少（≤10 题）或以填空为主 → 全用标准答案（小题量错 1 题就掉到 90 以下）

**为什么不掉到 85 以下**：旧的「错约 6%」在小题量下会崩——11 题错 3 题只有 72.7 分，
15 题错 3 题只有 80 分。现改为**枚举所有得分 ≥85 的错题档位**，再用种子挑一档，
任意题量都能保证 ≥85 分，且允许直接满分。

**为什么枚举档位而不是均匀取比例**：比例取整后档位会重复（20 题只有 85/90/95/100 四档），
多人必然撞分。枚举档位 + 种子挑选，保证不同人的分数不同；同档不同分位时
靠错题位置区分（`--seed` 不同则错题集合不同）。

故意错的题**只从单选题里挑**（标准答案是单个字母的那道题），避免多选题改错扣分过重。
⚠️ 旧实现写成「只从恰好 2 个选项的题里挑」，把 4 选项单选题全漏掉了，
`--auto` 的差异化一度完全没生效，已修正。
多人做同一份卷子时用不同 `--seed` 即可保证错题位置不同。

### 并发保存会自动补写

保存后会用 `examAnswersQuery` 逐轮核验，缺题则串行补写（最多 3 轮），
仍缺则拒绝提交。**所以默认 8 线程可以放心用**，不需要手动降。

若提示「补写 N 轮后仍缺失」，加 `--workers 1` 重试。

### 序号不是固定编号（别用序号跨命令）

`序号` = **当前待办列表里的第 N 条**。一旦某份作业被交卷，它就从列表消失，
后面所有作业的序号**整体前移**。

实测踩过：`tasks` 看到「第 3 条 = 第五章」，交完第一章、第二章后再 `submit 3`，
第 3 条已经变了（这次误做了第五章，成绩本身没问题，但做了计划外的作业）。

**防护实现**（`_resolve_hw` 序号分支，所有序号命令共用）：

1. `tasks` / `task` 成功后，把「序号 → activityTaskId + title」写入
   `data/seq_map_<账号>.json`（**必须落盘**：`task N` 和 `submit N` 是两个进程；
   每个账号一个文件，多账号/并发互不覆盖）
2. 任何按序号解析，都**先拉最新待办列表**（不省请求，安全优先）
3. 与快照比对 `activityTaskId`：
   - 相同 → 放行
   - 不同 / 无快照 / 快照超 `SEQ_TTL = 1800s` → **中止**
4. `activityTaskId` 为空（共享课未开放）时，改用作业名**完全相等**比对兜底
5. 过期的 `data/seq_map_<账号>.json` 会在下次 `tasks` / `task` 时自动清理

受保护的命令：`save` / `commit` / `submit` / `redo` / `hwjson` / `template` / `answers`
（全部走 `_resolve_hw`）。

**`_TODO_CACHE` 只用于显示和加速，不参与安全判定。**
**作业名比对是 `strip()` 后完全相等，禁止子串匹配。**

**做作业时优先传 `homeworkId`**，它不走序号逻辑，永远安全：

```bash
python3 hike.py submit <账号> <homeworkId> --auto --wrong 8 --seed 9101
```

要按序号做，就先 `tasks` 建立快照，**紧接着**执行，中间不要插入其他交卷操作。

`data/seq_map_<账号>.json` 不要手动编辑；想重建快照再跑一次 `tasks` 即可。

### 课程与作业 ID

- 课程、班级、章节、作业 ID 均由平台接口动态读取，不再内置任何账号相关 ID。
- `TERM` 默认值仅作为兼容回退，可用环境变量 `HIKE_TERM` 覆盖。
- 直接传 homeworkId 时，若待办缓存没有对应课程，脚本会提示先 `tasks` 或传课程名。

---

## 五、cookie 管理（按环境选对方式）

### 先判断跑在哪

| 环境 | 用 | 原因 |
|---|---|---|
| **手机 + Via + root** | **`sync`** | 读 Via 的 Cookies 数据库（含 HttpOnly），只能取 Via **当前登录**的那个号 |
| 电脑 + Edge/Chrome | **`login`** | 弹窗登录，CDP 读浏览器已解密 cookie，最省事 |
| 无浏览器 / 手机无 root | **`import`** | 用户 F12 复制 Cookie 头（或从别人电脑上拿） |

> ⚠️ **`login` 需要本机装有 Edge 或 Chrome。手机上一般没有**，跑了只会得到
> 「❌ 没找到可用的 Edge / Chrome 浏览器」。**在手机上不要引导用户走 `login`。**

### 方式一：`login`（仅电脑，有 Edge/Chrome 时）

**适用场景：cookie 过期 / 换电脑 / 首次使用，需要用户配合登录一次。**

```bash
python hike.py login              # 登录后自动识别姓名并保存
python hike.py login 张三       # 覆盖更新指定账号（推荐：Agent 明确知道账号时用）
python hike.py login --browser chrome --timeout 600 --json
```

执行后工具会**自动打开一个临时浏览器窗口**（Edge / Chrome，独立临时配置，不碰用户日常浏览器），默认从**考试页**进入，登录成功后同时抓取老平台和选修课新平台 cookie；然后：

1. 提示用户在弹出的窗口里登录智慧树 / Hike 教学中心；
2. 工具轮询检测登录状态，检测到后通过浏览器调试协议（CDP）读取已解密的 cookie；
3. 自动调待办接口验证，通过后写入 `cookies/<标签>_cookie.txt`（覆盖更新，不打印 cookie 内容）；
4. 关闭窗口、删除临时配置，命令返回。

参数：

| 参数 | 作用 |
|---|---|
| `--browser edge\|chrome` | 指定浏览器（默认自动查找，Windows 优先 Edge） |
| `--browser-path <exe>` | 直接指定浏览器可执行文件路径（或设环境变量 `HIKE_BROWSER_PATH`） |
| `--timeout N` | 最长等待登录秒数（默认 300） |
| `--json` | 机器可读结果：`data.cookieValid` / `data.todoCount` / `data.label` / `data.file` |

**给其他电脑上的 Agent 的标准协作话术：**

```bash
python hike.py login 张三 --json
# 同时告诉用户：「请在刚弹出的浏览器窗口里完成智慧树登录，登录成功后我会自动继续」
```

- 命令返回 `ok: true` + `data.cookieValid: true` → cookie 已保存并验证通过，可以继续刷课/作业；
- 返回 `ok: false` 且日志是「等待登录超时」→ 用户没登录，让用户再试一次；
- 返回 `ok: false` 且日志是「调试端口未就绪」→ 本机浏览器被安全策略/杀软限制，改用 `import`。

> 用户不需要懂 F12，也不需要 root 权限；临时窗口关闭后不会留下登录态。
> cookie 是会话级，服务端约 24 小时过期，过期后重新执行 `login` 即可。
> ⚠️ 浏览器 `login` 得到的 cookie 可能不含 nid token（`info` 里 nid 显示为空是正常的）；
> `save` / `submit` 会自动从作业详情接口取 `studentId`，不影响功能。

### 方式二：`sync`（Android + Via + root）

```bash
python hike.py sync                    # 自动识别姓名并保存
```

- 读 `/data/data/mark.via/app_webview/Default/Cookies`（sqlite），**含 HttpOnly cookie**（CASLOGC / AI-POLY-UINFO / polymas-token / zhs-jt-cas 等）
- 需要 root（复制数据库）；**电脑上不可用**（没有 Via 数据库）
- ⚠️ **只读 Via 当前登录的那个账号**：如果 Via 里换过号，同步出来的就是新号；
  想取回旧号，需要让旧号在 Via 里重新登录一次再 `sync`
- 文件名自动按识别出的姓名命名（`cookies/<姓名>_cookie.txt`）

> 实测（2026-10）：从 Via 库可提取 32 个有效 cookie，身份识别与 `tasks` 待办接口均正常。

### 方式三：`import`（通用兜底）

```bash
python hike.py import 张三 --from-file cookie.txt
python hike.py import 张三 --from-string "CASLOGC=...; zhs-jt-cas=..."
python hike.py import --from-file cookie.txt          # 标签可省，自动识别姓名
```

`import` 会自动清洗格式（Cookie 头、curl 外壳、多行、HAR JSON），
并在保存前**实际请求接口验证**。验证失败默认不写入。

### cookie 过期怎么办

`zhs-jt-cas` 有效期 **只有 24 小时**。过期表现：

- 命令返回 `401`
- `tasks` 返回 0 条但用户说还有作业
- 按序号的命令（`save` / `submit` / `task` 等）提示「登录已失效（code=401）」，
  **不是**「待办列表里没有第 N 条」——后者只代表序号越界
- 平台临时故障（**503 / 502 / HTML 非 JSON**）会提示「平台暂时不可用」，
  **不是 cookie 问题**：稍等几十秒重试即可，不要重复登录
- `logs` 里出现「已过期」「待办 0 条」且与预期不符

**此时必须停下来告诉用户重新提供 cookie，不要反复重试。**

---

## 六、行为准则

### 必须先问用户的事

1. **刷谁、刷哪门课** —— 多个账号时不要自己猜
2. **作业要提交时** —— 任何 `submit` / `commit` 操作前先确认
3. **cookie 过期时** —— 停下来要新的，不要循环重试

### 绝对不能做的

1. ❌ **不要删除 `cookies/` 下任何文件**
2. ❌ **不要修改 `cookies/*.txt` 的内容**（格式敏感）
3. ❌ **不要对已提交的作业直接重新作答** —— 必须先 `redo` 申请，等老师批准
4. ❌ **不要在没有用户确认时批量提交作业**
5. ❌ **不要把 cookie 内容发到任何外部服务或日志里**

### 一个作业只能答一次

已提交的作业状态会变成 `reviewed`，此时：

- `submit` 会失败（返回 700007）
- 想重做必须先 `redo` 申请重做，**等老师批准后**作业才会解锁

如果用户要求重做，先执行 `redo`，然后告诉用户「已申请，需要等老师批准」。

---

## 七、典型工作流

### 场景 A：刷完某人的所有课

```bash
python hike.py runall 张三 --dry --json     # 1. 先预览，确认要刷什么
python hike.py runall 张三 --json           # 2. 实际执行
python hike.py courses 张三 --json          # 3. 核验进度
```

判断依据：`courses` 返回里所有课程的 `progress` 应为 `100%` 或没有未完成资源。

### 场景 B：做某门课的作业

```bash
python hike.py tasks 张三 --json            # 1. 看有哪些待办
python hike.py submit 张三 <作业ID> --auto --json   # 2. 自动作答并提交
python hike.py scores 张三 --json           # 3. 确认分数
```

如果多个人做同一份卷子，用不同 `--seed` 避免答案雷同：

```bash
python hike.py submit 张三 <ID> --auto --seed 1001 --json
python hike.py submit 李四 <ID> --auto --seed 2002 --json
```

### 场景 C：检查哪些课还没开放

```bash
python hike.py elect 张三 --json
```

`activityTaskId` 为空的测试表示**尚未到开放时间**，属正常现象，不要当成错误。

---

## 八、已知限制（遇到别当成 bug）

| 现象 | 真实原因 |
|---|---|
| `elect` 里测试的 `activityTaskId` 为空 | **开放时间未到**，平台还没生成任务，不是 bug |
| 选修课（`shareCourse`）显示「选修课」 | 走新平台，本工具读不到视频进度。**这只表示取不到数据，不代表课程未开放**；章节测试用 `exam list` 查 |
| 选修课进度永远是平台返回的 `0%` | 这是占位值，**不代表没学**；真实进度只在可选课页面可见 |
| 某门课 `⚠️ 无章节节点` | 课程已建但内容未上传 |
| 填空题 `--auto` 无效 | 填空题无标准答案接口，需人工/AI 作答 |
| 作业提交后从 `tasks` 消失 | 正常，已提交的不再是待办；用 `history` 查全部，或 `hwjson <账号> <课程名> [作业名]` 按中文名导出 |
| `submit` 提示「补写 N 轮后仍缺失」 | 服务端限流，加 `--workers 1` 重试 |
| `login` 提示「调试端口未就绪」 | 浏览器被安全策略/杀软拦截远程调试，改用 `import`（F12 复制 Cookie 头） |
| 按序号操作共享课 / 未开放作业 | `activityTaskId` 为空（平台未开放），会提示「该作业尚未开放」，不是「找不到该作业」 |
| 平台返回 503 / 502 / HTML 非 JSON | 平台临时故障，**不是 cookie 问题**；工具提示「平台暂时不可用」，稍等重试即可 |
| `info` 里 nid 为空 | 浏览器 `login` 的 cookie 不含 nid token；答题时会从作业详情自动取 `studentId`，不影响功能 |

### 时间线（重要）

**选修课 / 共享课的章节测试与考试通常由学校集中开放**，同一学期可能多门课同时开、同时截止。

- 不同学校、不同学期的开放与截止时间都不一样，**一律以 `elect <账号> -v` 输出和 `tasks` 里的起止时间为准**
- 开放前：`activityTaskId` 为 `None`、`queryTree` 返回空数组、共享课进度为占位 `0%`
- **这些都是正常现象，不要反复重试，也不要报告为"故障"**

开放后用 `elect <账号> -v` 查看具体测试名与截止时间。

---

## 九、性能参考

| 操作 | 耗时 |
|---|---|
| 单次接口请求 | 0.3s |
| 100 题作业保存 | 约 5s（并发） |
| 单章完整流程（答+提交） | 4~5s |
| 122 个视频刷完 | 约 90s |

刷课和答题都很快，不需要做额外的进度提示。

---

## 十、给用户汇报时

- 刷课完成：报「N/N 完成」和耗时
- 作业完成：报各章分数和总分
- 失败：**明确说卡在哪一步**，并给出用户能做的动作（比如「需要重新登录提供 cookie」）

不要用「正在处理」「请稍等」这类空话，直接报结果。
---
## 2026-11-02 补丁
- push_resources 对 duration=0 的文档/PPT/PDF 调用 `report(cookie, course, nodeId, 0, 1)`，不再跳过文档类资源。
- 原有视频/登录/作业/风控流程未改。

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


## 2026-11-06 补丁
- 新增 `exam pending <账号> <课程名>`：用 `getStudentHomework flag=1/2` 分开列出未完成待办章节与已完成章节/分数。
- `save` 支持选择题/填空题混合整卷：逐题按 `result`/`answer` 判断，不再整卷同题型限制。
- App 的“可选章节”使用未完成待办，“已完成章节”使用历史记录；主修作业交卷后回读 `absScore/score` 显示得分。
- 状态 `draft/reviewed` 在 App 显示为“待提交/已交卷”，不再直接显示英文。


## 2026-11-06 v34
- 新增 `exam verify <账号> <课程名> [章节]`：构造 doHomework 验证页并用系统浏览器打开，随后反复调用 doHomework 探测，验证一解除就自动继续。
- 纯脚本没有“我已完成验证”按钮，使用该命令实现自动检测；App 端验证页仍保留手动返回按钮。
- `--timeout N` 控制最长等待（默认 300 秒）；`--no-open` 只打印链接，适合手机/无浏览器环境。


## 2026-11-06 v35
- `template` 对无选项的简答/论述/主观题输出 `{"questionId": "...", "result": [""]}`，填写文本后直接 save/submit。
- `hwjson` 增加 `isSubjective` 与 `answerFormat` 字段；选择/填空/简答混合整卷均可逐题写回。
- 典型场景：形势与政策的简答题先用 template 生成文本模板，再 save/submit。


## 2026-11-06 v36
- 新增 `hwstatus <账号> <序号|ID>`：返回主修作业 status/absScore/满分/itemScoreVOList，App 的交卷后得分刷新有对应 CLI。
- `hwjson` 的 `isSubjective` 会被 bridge 识别为文本题；App 对简答/主观题按 result 文本保存。


## 2026-11-08 v37
- 新增 `exam fastsubmit <账号> <课程名> [章节]`：读取答案文件逐题 `exam_save_one` 保存，成功后直接调交卷接口；不查已保存题数、不跑风控、不要 `--yes`，对应 App 的快速交卷路径。
- 新增 `exam submit ... --fast`：答案已经保存好时，跳过题数检查/风控/`--yes` 直接交卷。
- 原 `exam submit`/`pump` 安全流程未改；默认仍推荐安全模式。


## 2026-11-08 v38
- 新增 `stdanswers <账号> <课程名> [作业名]`：按中文名导出主修标准答案。
  - 选择题/判断题：`answer: "AC"`
  - 填空题：`result: ["第1空", "第2空", ...]`，按 `orderNo` 的【1】【2】数字顺序排序
- 修正 `answers` 对填空题只输出 `【1】` 空位标记的问题，现在返回 `optionList[].content`。
- 实测大学英语第三次作业：`Thank you / very helpful / I'm glad / my gratitude / my pleasure`。


## 2026-11-08 v39
- `save` 的 examAnswersQuery 核验改为逐题比对本次期望答案，而不是只检查题目是否存在。
- 旧答案残留时，保存失败/内容不一致的题会被识别并串行补写；补写后仍不一致则拒绝交卷。
- 修复主修作业重做后自动回填时，少量题保存失败但核验通过、最终混入旧 AI 答案的问题。


## 2026-11-08 v40
- 新增 `stdreplace <账号> <课程名> [作业名]`：作业状态为 draft 时，读取整份标准答案，
  逐题覆盖、逐题核验，全部一致后交卷；有任何题补写失败则拒绝交卷。
- 该命令要求先完成重做解锁，不会绕过老师审批。


## 2026-11-08 v41
- `exam show` / `exam export` 增加章节状态字段：`status` / `statusText` / `score` / `fullScore`。
- 未提交章节显示待提交；已交卷章节返回真实得分，App 不再显示“未知”。


## 2026-11-08 v42
- 新增 `exam fastsave`：读取 `data/answers/<课程>.json`，按题目并行保存，最多 3 路，保存后做一次临时保存上报；不交卷。
- 适合 App 外的脚本批量保存；交卷仍用 `exam fastsubmit` 或安全 `exam submit`。


## 2026-11-08 v43
- `exam fastsave ... --submit`：一次 `exam_open_hw` 内完成并行保存、临时保存上报和交卷，避免 fastsave 与 fastsubmit 各打开一次作业。
- App 的选修写回只写答案文件并调用这一条脚本命令。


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
