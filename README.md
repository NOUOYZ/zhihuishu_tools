# 智慧树 / Hike 教学平台工具

![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.8%2B-3776AB)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-4B5563)
![Stars](https://img.shields.io/github/stars/NOUOYZ/zhihuishu_tools?style=flat)
![Last commit](https://img.shields.io/github/last-commit/NOUOYZ/zhihuishu_tools)

用命令行推进智慧树 / Hike 课程视频、导出与提交作业、完成选修课章节测试。纯 cookie 驱动，不需要抓包，也不需要 root。

> [!WARNING]
> **免责声明**：本项目仅供学习与技术研究使用。使用本工具可能违反平台用户协议，账号风险与使用后果由使用者自行承担。请勿用于商业售卖或代刷牟利。

## 特性

- **课程视频**：一键推进全部未完成视频；`--videos N` 按量只刷前 N 个
- **作业**：读题、导出 JSON、保存、交卷、申请重做
- **选修课**：章节测试读题、逐题保存、交卷
- **登录**：`login` 弹浏览器自动抓 cookie；支持 `import` 手动导入、Android `sync`
- **给 Agent 用**：`--json` 结构化输出，便于自动化调用

## 快速开始

```bash
# 1. 安装依赖
pip install requests pycryptodome

# 2. 登录（弹出浏览器，登录完成后自动保存 cookie）
python hike.py login

# 3. 查看课程与进度
python hike.py courses <账号>

# 4. 先预览要刷什么
python hike.py runall <账号> --dry

# 5. 实际执行
python hike.py runall <账号>
```

## 常用命令

| 命令 | 作用 |
|---|---|
| `whoami` | 列出已保存的账号 |
| `courses <账号>` | 列出全部课程与进度 |
| `tree <账号> <课程>` | 列出章节树与未完成任务 |
| `run <账号> <课程> [--videos N]` | 刷单门课 |
| `runall <账号> [--dry] [--videos N]` | 一键刷全部可刷课程 |
| `tasks <账号>` | 列出待完成作业 |
| `hwjson <账号> <课程>` | 导出作业 JSON |
| `submit <账号> <序号>` | 保存并交卷 |
| `exam list <账号>` | 选修课章节测试列表 |

完整命令与参数见 [docs/COMMANDS.md](docs/COMMANDS.md)。

## 文档

| 文件 | 内容 |
|---|---|
| [docs/COMMANDS.md](docs/COMMANDS.md) | 全部命令、参数、登录方式、讨论题 |
| [docs/API.md](docs/API.md) | 逆向接口与作业提交流程 |
| [docs/PITFALLS.md](docs/PITFALLS.md) | 已知限制、两类平台差异、常见坑 |
| [AGENTS.md](AGENTS.md) | 给 AI Agent 的调用手册 |
| [CHANGELOG.md](CHANGELOG.md) | 版本更新记录 |

## 目录结构

```text
zhihuishu_tools/
├── hike.py
├── README.md
├── AGENTS.md
├── CHANGELOG.md
├── VERSION.txt
└── docs/
    ├── COMMANDS.md
    ├── API.md
    └── PITFALLS.md
```

发布包只包含代码和文档，不含 `cookies/`、`data/`、答案缓存或任何账号数据。

## 安全提醒

- cookie 等同账号登录态，不要提交到仓库或发给他人
- 仓库 `.gitignore` 已忽略 `cookies/`、`data/`、`*.log`
- 建议先用测试账号验证

## License

[MIT](LICENSE)
