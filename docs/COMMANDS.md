# 命令与参数

> zhihuishu_tools · 完整命令参考

[← 返回 README](../README.md) · [命令](COMMANDS.md) · [接口](API.md) · [踩坑](PITFALLS.md)

## 目录

- [先选对取 cookie 的方式（按环境）](#先选对取-cookie-的方式按环境)
- [命令总览](#命令总览)
- [参数说明](#参数说明)
- [浏览器登录自动导入（`login`，仅限有 Edge/Chrome 的电脑）](#浏览器登录自动导入login仅限有-edgechrome-的电脑)
- [差异化规则（自动判定）](#差异化规则自动判定)
- [跨平台使用（Windows / macOS / Linux / 交给 Agent 调用）](#跨平台使用windows-macos-linux-交给-agent-调用)
- [迁移方式](#迁移方式)
- [cookie 怎么来（电脑上不需要 root）](#cookie-怎么来电脑上不需要-root)
- [import 用法](#import-用法)
- [给 Agent / harness 调用：`--json`](#给-agent-harness-调用--json)
- [安全性提醒](#安全性提醒)
- [讨论题命令](#讨论题命令)
- [重复发送保护](#重复发送保护)
- [历史列表讨论题状态（v32）](#历史列表讨论题状态v32)
- [HTML 登录/验证页诊断（v32）](#html-登录验证页诊断v32)
- [选修课验证页参数（v32）](#选修课验证页参数v32)
- [作业验证页回退](#作业验证页回退)
- [网络重试与登录态区分（v32）](#网络重试与登录态区分v32)
- [客观题重做（v32）](#客观题重做v32)
- [新平台课程目录兜底（v32）](#新平台课程目录兜底v32)
- [简答 / 主观题（形势与政策等）](#简答-主观题形势与政策等)
- [App 集成（2026-11-16）](#app-集成2026-11-16)

## 先选对取 cookie 的方式（按环境）

| 你的环境 | 用哪个 | 说明 |
|---|---|---|
| **手机 + Via + root** | **`sync`** | 读 Via 数据库，**只能取 Via 当前登录的那个号** |
| 电脑 + Edge/Chrome | **`login`** | 弹窗登录，自动抓 HttpOnly cookie，最省事 |
| 电脑无浏览器 / 企业策略禁调试 | **`import`** | F12 → Network → 复制 Cookie 请求头 |
| 手机无 root | **`import`** | 同上（同事在自己电脑登录后把 Cookie 头发你） |

> [!WARNING]
> **手机上通常没有 Edge/Chrome，`login` 会直接报「没找到可用的浏览器」**，请改用 `sync` 或 `import`。
> `sync` 读的是 Via **当前登录态**：如果 Via 里换过号，同步出来的就是新号，旧号需要它重新登录后再同步。

## 命令总览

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

## 参数说明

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

> [!WARNING]
> 答案文件（`save` / `submit` 的最后一个参数）如果**不存在、不是合法 JSON、
> 没有答案或条目缺少 `questionId`**，会**直接报错中止**，不会静默降级成空答案；
> 指定 `--auto` 时答案文件会被忽略（输出里有提示）。

## 浏览器登录自动导入（`login`，仅限有 Edge/Chrome 的电脑）

cookie 过期 / 换电脑 / 首次使用时，**不需要用户碰 F12，也不需要 root 权限**。
> `login` 默认从**考试页**进入，一次登录同时拿到老平台和选修课新平台 cookie；
> 如果只想登教学中心，可设 `HIKE_LOGIN_URL=https://hike-teaching-center.polymas.com/`。
> [!WARNING]
> **前提：本机已安装 Edge 或 Chrome。手机上通常两者都没有，请改用 `sync`（Android + Via + root）**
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
> [!WARNING]
> 浏览器 `login` 得到的 cookie 可能不含 nid token（`info` 里 nid 显示为空是正常的）；
> `save` / `submit` 会自动从作业详情接口取 `studentId`，不影响功能。

## 差异化规则（自动判定）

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

## 跨平台使用（Windows / macOS / Linux / 交给 Agent 调用）


## 迁移方式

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

## cookie 怎么来（电脑上不需要 root）

| 方式 | 是否需要 root | 说明 |
|---|---|---|
| **`hike.py login`** | 不需要 | **最省事**：工具自动开窗口，用户登录后自动抓取；Windows/macOS/Linux 通用，Agent 首选 |
| 从手机拷贝 `cookies/*.txt` | 不需要 | 安卓手机 Via 已登录过的话，直接拷文件 |
| 浏览器 F12 复制 Cookie 头 → `import` | 不需要 | 登录后手动复制，最稳的兜底方式 |
| 读 Chrome/Edge 的 cookie 库 | 不需要但麻烦 | cookie 是 App-Bound 加密的（v20），直接读库解不开 |
| 读 Firefox 的 `cookies.sqlite` | 不需要 | 明文存储，好读 |

> 注意：`sync` 命令依赖手机 Via 浏览器数据库，**电脑上不可用**。
> 电脑上优先用 `login`（自动弹浏览器），其次用 `import`（F12 复制）。

## import 用法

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

## 给 Agent / harness 调用：`--json`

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

## 安全性提醒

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

## 重复发送保护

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

## 历史列表讨论题状态（v32）

主修作业历史列表对 type=7 讨论题会补查一次讨论详情，校正 `isUserReplied`，避免活动列表状态滞后导致已回复仍显示未回复。

## HTML 登录/验证页诊断（v32）

智慧树新平台接口如果返回 HTML 而不是 JSON，脚本会识别为登录态失效或平台验证页，并提示重新登录，不再只显示「响应不是 JSON」。登录页也会额外收集 `taurusexam-api.zhihuishu.com` 的新平台 Cookie。

## 选修课验证页参数（v32）

打开新平台具体作业页时使用：
`#/webExamList/dohomework/<recruitId>/<stuExamId>/<examId>/<courseId>/<schoolId>/<meetCourseType>`。
`schoolId` 从 AI-POLY-UINFO 提取，`meetCourseType` 取自 getStudentHomework 目标项。

## 作业验证页回退

验证入口优先打开具体答题路由；如页面空白，回退到 `#/webExamList?eid=<recruitId>`，带上 recruitId 让考试列表正常加载课程数据。

## 网络重试与登录态区分（v32）

- `cloudapi.polymas.com` 等旧平台请求连接重置/超时会自动重试 2 次
- 登录态检测超时缩短为 10 秒
- 网络失败会显示「网络连接失败，暂不能判定登录失效」，不会直接误判 cookie 过期

## 客观题重做（v32）

`exam redo --yes` 不再只处理主观题：客观题也会调用 `saveCourseTran` 提交重做申请。
平台可能仍要求老师二维码/人工批准，App 会把返回结果显示出来。

## 新平台课程目录兜底（v32）

选修课读取/重做优先用新平台 `studentExam/.../exam/listAllRecruits` 获取课程与 recruitId，
旧平台待办接口异常时不再直接把选修流程判死。

## 简答 / 主观题（形势与政策等）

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

## App 集成（2026-11-16）

- App 的主修作业列表使用 `_hw_all_activities` 读取课程作业，并保留 type=7 讨论题。
- App 的选修作业列表使用 `exam_new_catalog`、`exam_hw_list`、`exam_hw_history`。
- 以上为 App bridge 侧集成，脚本命令和参数没有变化。
