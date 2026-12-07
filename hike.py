#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hike（智慧树）教学平台工具 - 统一入口
用法:
  python3 hike.py status                     查看所有账号进度
  python3 hike.py sync                       从 Via 提取当前登录账号 cookie
  python3 hike.py info <账号>                 查看账号身份 + cookie 有效性 + 课程数（无需 URL）
  python3 hike.py tree <账号> <课程URL|课程名>    拉取章节树，列出未完成任务
  python3 hike.py run <账号> <courseURL|课程名> [--videos N]   一键推完未完成资源
          URL  完整课程链接（含 courseId/libraryFolderId/classId）
          课程名 如「示例课程」，自动反查参数，无需 URL
          --videos N  只处理前 N 个未完成视频（按视频条目计数，不处理文档）
  python3 hike.py runall <账号> [课程名关键词] [--dry] [--videos N]  课表体检 + 一键刷全部
          --videos N  每门课只处理前 N 个未完成视频
          先列出所有课程及完成度，再逐门刷完；共享课暂不支持。
  python3 hike.py whoami                      列出已保存的所有账号
  python3 hike.py tasks <账号>                列出所有待完成作业
  python3 hike.py history <账号> [课程名]     列出全部作业（含已交，支持其他 AI 课）
  python3 hike.py task <账号> <序号|ID>       查看某条作业的题目
  python3 hike.py task <账号> <序号> --all    显示全部题目
  python3 hike.py hwjson <账号> <序号|ID>     导出作业完整 JSON（供 AI 作答）
  python3 hike.py hwjson <账号> <课程名> [作业名]  按中文名导出（含已交章节）
  python3 hike.py template <账号> <序号|ID> [输出文件]  生成答案模板（填空/选择通用）
  python3 hike.py answers <账号> <序号|ID> [输出文件]  导出标准答案（选择/判断/填空）\n  python3 hike.py stdanswers <账号> <课程名> [作业名] [输出文件]  按中文名导出标准答案（含填空文本）
  python3 hike.py scores <账号> [all]         查看成绩（默认示例课程五章，all=全部作业）
  python3 hike.py hwstatus <账号> <序号|ID>    查看主修作业真实状态与得分
  python3 hike.py courses <账号> [-v]         列出全部已选课程（含无待办的课）
          -v            显示学期、状态与学习链接
          进度来源：优先用 courseStudy 接口算真实完成度（显示 100% 122/122）。
          共享课无本平台数据时显示「- 选修课」（仅表示取不到进度，不代表未开放），AI 课无内容时显示「- 无资源」。
          ⚠️ 共享课＝选修课，走新平台（studentexam-api / studyservice-api），章节测试/考试按学校时间线开放
             （具体时间以 elect 输出为准），开放前无任务实例属正常，不是 0% 没学。
          与 tasks 的区别：tasks 只列有未完成作业的课，courses 列所有课程。
  python3 hike.py elect <账号> [-v]           查看选修课（章节测试/考试）开放状态
          -v            同时列出每门课的所有测试名与截止时间
          说明：选修课在 examStartTime 之前 activityTaskId 为空、queryTree 返回空数组，
                属正常现象；本命令用于开放后快速核对哪些课已可刷。
  python3 hike.py import [账号标签] --from-file <文件>    从浏览器复制的 cookie 导入（跨平台，无需 root）
  python3 hike.py import [账号标签] --from-string "..."  直接传 Cookie 头字符串
          支持：Cookie 头原样、curl -H 外壳、多行粘贴、HAR 导出的 JSON cookie 数组。
          导入前会实际请求待办接口验证；验证失败默认不写入，加 --force 强制保存。
          电脑上用它替代 sync（sync 依赖手机的 Via 数据库）。
  python3 hike.py login [账号标签]            打开临时浏览器窗口，用户登录后自动读取并保存 cookie
          推荐给其他电脑上的 Agent：由 Agent 执行本命令，用户在弹出的窗口里登录，
          Agent 检测到登录成功后自动抓取 cookie 并写入 cookies/<标签>_cookie.txt。
          跨平台自动查找 Edge / Chrome；窗口与临时配置用后即删，不打印 cookie 内容。
          --browser edge|chrome   指定浏览器（默认自动找）
          --browser-path <exe>    直接指定浏览器可执行文件路径
          --timeout N             最长等待登录秒数（默认 300）
          --json                  以 JSON 报告结果（包含 cookieValid / todoCount 等）
  python3 hike.py redo <账号> <序号|ID>       申请重做
          返回 data=true 仅代表申请已提交；老师批准后作业状态才会变回 draft，
          批准前不要重复 submit（会返回 700007）。
  python3 hike.py risk <账号> <课程名>        风控安全阀：交卷前检查（学习状态/锁定/限流/异常次数）
          任一异常即判定不安全，应中止提交。结果缓存 300 秒。
  python3 hike.py exam list <账号> [课程名]   列出选修课（新平台）的章节测试与截止时间
  python3 hike.py exam pending <账号> <课程名> 列出未完成待办章节与已完成章节/分数
  python3 hike.py exam fastsubmit <账号> <课程名> [章节]  快速保存后直接交卷（模仿 App，不查题数/风控）
  python3 hike.py exam verify <账号> <课程名> [章节] 打开验证页并自动检测验证完成
  python3 hike.py exam show <账号> <课程名> <章节>  查看指定章节的完整题目
          章节名精确匹配优先，匹配不到会报错并列出可选章节，不会静默打开别的章。
  python3 hike.py exam export <账号> <课程名>      批量导出该课程全部章节题目
          同时生成 answers/<课程名>.json 骨架（含 eid + 选项文本 all_texts），
          这是 pump 做「选项乱序校验」的数据来源；已有答案会被保留不覆盖。
  python3 hike.py exam debug <账号> <课程名>       诊断加解密链路（不消耗作答次数）
  python3 hike.py pump <账号> <课程名> [章节]      逐题保存答案但不交卷（便于先核对）
          节奏：单题 4~7 秒随机，每 3~4 题插一次 15~40 秒长停顿
          安全：保存前过风控闸门；连续失败 3 次即中止本章（--max-fail N 可调）
  python3 hike.py save <账号> <序号|ID> [答案JSON]  只保存不提交（examInit+saveAnswer+验证）
         --auto        用平台标准答案作答（仅选择题）
         --wrong N     故意错 N 题（--wrong 0 强制全对；不填则按题型自动判定）
         --seed N      错题选择的随机种子，不同人用不同种子可保证答案不同
         --workers N   并发保存线程数，默认 8（太高易被服务端限流）
         --dry         仅预览映射
  python3 hike.py commit <账号> <序号|ID>     只提交不答题（要求答案已保存）
         --force       未答满也强制提交（默认中止）
  python3 hike.py submit <账号> <序号|ID> [答案JSON]  = save + commit 完整流程
         --auto        用平台标准答案作答（忽略答案文件）
         --wrong N     故意错 N 题（需配合 --auto）
         --seed N      随机种子
         --workers N   并发线程数，默认 8
         --save-only   只保存不提交（等同 save）
         --dry         仅预览映射，不发请求

  【差异化规则（自动）】
    --auto 时是否需要让答案与他人不同，由题型自动判定：
      题多 + 以选择题为主（如题量 57~100 题）→ 得分随机落在 85~100 分之间（可满分），不同人的分数与错题位置都不同
      题少 或 以填空/开放题为主（如英语 2 大题）→ 全部使用标准答案，允许与他人相同
    想强制全对用 --wrong 0；想指定错题数用 --wrong N。

  【性能与可靠性】
    保存是并发执行的（--workers 控制，默认 8 路），100 题约 5 秒完成。
    并发过高时服务端会限流，导致部分题目静默没落库；保存后会自动核验，
    发现有缺失题目会用串行方式补写（最多 MAX_FILL_ROUNDS=3 轮），全部落库后才提交。
    如果某次仍提示"补写 N 轮后仍缺失"，把 --workers 降到 1~3 再跑即可。
    待办列表是被动查询：传 homeworkId 时不拉待办；只有传「序号」或执行 tasks 才查。

  【序号与作业ID（重要）】
    序号 = 当前待办列表里的第 N 条，交卷后序号会前移。
    按序号执行 save/commit/submit/redo/hwjson/template/answers 前，
    必须先执行 tasks 或 task 建立序号快照（data/seq_map_<账号>.json），
    否则会被安全检查中止；直接传 homeworkId 不走序号逻辑，永远安全。
    cookie 过期时会明确提示「登录已失效（code=401）」，不会误报成序号越界。

  【机器可读输出 --json】
    任意命令后加 --json，输出统一 JSON（供 Agent / 脚本调用）：
      {"ok": true|false, "cmd": "courses", "data": {...}, "logs": ["..."]}
    成功退出码 0，失败退出码 1（会识别「账号不存在」「❌」「拒绝提交」等错误）。
    退出码在 --json 与非 --json 模式下一致，脚本可直接用 $? 判断成败。
    目前 courses / scores / info / tree / tasks / task / hwjson 会填充结构化 data；
    其余命令的文本在 logs 里。
    例：hike.py courses 张三 --json | jq '.data.courses[].courseName'

  【同一份作业多人作答】
    用 --auto --wrong N --seed M 即可让每人分数与错题位置都不同，无需手工构造答案：
      hike.py submit 张三 <hw> --auto --wrong 5 --seed 1101
      hike.py submit 李四 <hw> --auto --wrong 6 --seed 2202

  【作业提交流程（2026-10 实测正确）】
   ① examInit        建立作答会话（不调则答案不落库）
   ② saveAnswer × N  逐题保存
   ③ examAnswersQuery 必须带 studentId 才能读回，用于验证落库
   ④ submitHomework  只需 homeworkId + classId + courseId + term

  【两种题型】
   选择题 (questionTypeId=1/2/4)
      答案格式  {'questionId':.., 'answer':'AC'}   → 自动转 optionId 数组
      标准答案  findSolidifyList 的 optionList[].isCorrect=1 可用
   填空题 (questionTypeId=3)
      答案格式  {'questionId':.., 'result':['文本1','文本2',...]}  按空位顺序
      optionList 的 orderNo 是【1】【2】...（空位标记），content 为 null
      平台不提供标准答案（isCorrect 恒 0），需人工/AI 作答

  【真实得分只看 absScore / itemScoreVOList，score 是试卷满分不是得分】
"""
import base64
import io
from contextlib import redirect_stdout
import hashlib
import html
import json
import os
import platform
import random
import shutil
import socket
import sqlite3
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
import re as _re
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import requests
except ImportError:
    print('缺少 requests，请先 pip install requests')
    sys.exit(1)

try:
    import urllib3.util.connection as _u3_conn
    _u3_conn.HAS_IPV6 = False  # 部分手机网络 IPv6 会连接超时，强制 IPv4
except Exception:
    pass

# 抓包代理（Reqable/MITM）会破坏证书链，禁用校验与代理继承
try:
    import urllib3
    urllib3.disable_warnings()
except Exception:
    pass
os.environ['NO_PROXY'] = '*'
os.environ['no_proxy'] = '*'

BASE = 'https://cloudapi.polymas.com'
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
BASE_COOKIES = _os.path.join(_HERE, 'cookies')
BASE_DATA = _os.path.join(_HERE, 'data')
UA = ('Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
TERM = int(os.environ.get('HIKE_TERM', '20271') or '20271')  # 学期可由 HIKE_TERM 覆盖

# ============ 选修课新平台（共享课考试系统） ============
# 2026-10 起，选修课（共享课 courseType=shareCourse）的章节测试/考试走新平台：
#   studyservice-api / studentexam-api / taurusexam-api .zhihuishu.com
# 接口与老平台完全不同，加密方式也不同。
# 两套平台对照（别搞混）：
#   老平台 = AI 课（courseType=hikeAiCourse，示例课程A/示例课程B/示例课程C…）
#            业务域名 cloudapi.polymas.com，前端 hike-teaching-center.polymas.com
#   新平台 = 选修课（courseType=shareCourse，示例课程A/示例课程B…）
#            考试 studentexam-api.zhihuishu.com，学习 studyservice-api.zhihuishu.com
EXAM_HOST = 'https://studentexam-api.zhihuishu.com'
EXAM_HAS_HOST = 'https://appcomm-user.zhihuishu.com'
EXAM_AES_IV = b'1g3qqdh4jvbskb9x'
# 服务器公钥：前端 genKeyPair() 返回的其实就是它
EXAM_PUB_KEY_B64 = (
    'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCgfZmpLpPEpEFRKBe+ZjWJUjPe+'
    '7qg7pGqcfN3j2egJ8H2mrKwaEqZEnPnpi2O3hN8HRyaFozDOp8gwZiYfiIZjWy0'
    'Jr/FNAiiKYh5bq0GsEn+ieMmRyJg/+i1rqizhvCXvFdrdGhFTw5EBwTpsGdwe1ut'
    'dlrvIJUAFWj9Yh4qbQIDAQAB'
)
# c/has 的 module 编号（不同 module 下发不同 cKey）
EXAM_MODULE = 3  # 考试/作业相关统一用 3

# ---------------- JSON 输出支持（供 Agent / 程序调用） ----------------
# 用 --json 时，所有 print 被收集到 _JSON_LOGS，最后统一序列化输出：
#   {"ok": true/false, "cmd": "...", "data": {...}, "logs": [...]}
JSON_MODE = False

# 供「未知命令」提示使用，与 main() 里的分支保持一致
KNOWN_CMDS = {
    'status', 'sync', 'info', 'tree', 'run', 'runall', 'whoami',
    'tasks', 'task', 'hwjson', 'template', 'answers', 'scores',
    'courses', 'elect', 'import', 'login', 'redo', 'history',
    'topics', 'topic', 'topic-reply',
    'save', 'commit', 'submit', 'risk', 'pump', 'exam',
}
_JSON_LOGS = []
_real_print = print
# 结构化结果：命令可以把机器可读的数据放这里
JSON_DATA = {}


def jprint(*args, **kw):
    """在 JSON 模式下把人类可读输出收进 logs，否则照常打印"""
    if JSON_MODE:
        _JSON_LOGS.append(' '.join(str(x) for x in args))
    else:
        _real_print(*args, **kw)


def json_emit(ok=True):
    """JSON 模式下输出最终结果并退出

    ok 会结合 logs 进一步判定：出现 ❌ 或明确的中止/失败字样时视为失败，
    避免 Agent 把"账号不存在"这类错误当成成功。
    """
    if ok and JSON_MODE:
        blob = '\n'.join(_JSON_LOGS)
        # 只识别明确的错误标记；不能用「失败」「找不到」做关键词：
        # 正常汇总会输出「失败 0」，列表提示也可能包含「找不到」，
        # 否则成功命令会被误判成 ok:false。
        bad = ('❌' in blob or '账号不存在' in blob or '未通过验证' in blob
               or '登录已失效' in blob or '已过期' in blob
               or '平台暂时不可用' in blob)
        if bad:
            ok = False
    payload = {'ok': bool(ok), 'cmd': _JSON_CMD[0], 'data': JSON_DATA, 'logs': _JSON_LOGS}
    _real_print(json.dumps(payload, ensure_ascii=False, indent=2))
    sys.exit(0 if ok else 1)


_JSON_CMD = ['']



# ---------------- 课程常量 ----------------
# 不内置任何账号相关课程/作业 ID；课程、章节、作业均从平台接口动态发现。
KNOWN_HW_COURSE = {}

# ---------------- 基础工具 ----------------

def hdrs(cookie):
    return {
        'User-Agent': UA,
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Origin': 'https://hike-teaching-center.polymas.com',
        'Referer': 'https://hike-teaching-center.polymas.com/',
        'Cookie': cookie,
        'Content-Type': 'application/json;charset=UTF-8',
    }


# 连接池：复用 TCP/TLS，并发时省掉大量握手开销
_SESSIONS = threading.local()
_SESSION_LOCK = threading.Lock()

# 并发保存的默认线程数（快，但服务端限流下可能静默丢题，由 MAX_FILL_ROUNDS 兜底）
SAVE_WORKERS = 8
# 保存后"查缺补写"的最大轮数；每轮串行补写缺失题目再复验
MAX_FILL_ROUNDS = 3

# 待办列表被动缓存：只用于「显示 / 按 homeworkId 查找」加速。
# 值 = 待办项 list；⚠️ 绝不参与序号安全判定（序号判定必须用新拉的列表）
_TODO_CACHE = {}

# 运行状态目录（序号快照等）；cookies/ 与 data/ 都不随分发包携带
SEQ_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')

# 序号快照有效期（秒）。超过则认为太旧、不可信，直接中止。
SEQ_TTL = 1800


def _hw_title(it):
    """待办列表项里的作业名

    实测 hw_todo_list 返回的字段是 title（homeworkName/name 都是 None），
    但作业详情接口用的是 homeworkName，所以三个都兜一遍。
    """
    if not it:
        return ''
    return (it.get('homeworkName') or it.get('title') or it.get('name') or '').strip()


def _hw_not_open(todo):
    """待办项存在但 activityTaskId 为空 → 作业尚未开放（共享课/选修课常见）"""
    return todo is not None and not todo.get('activityTaskId')


def _print_hw_not_open(todo):
    """打印「作业尚未开放」的提示，避免误报成「找不到该作业」"""
    print('❌ 该作业尚未开放（activityTaskId 为空），当前无法作答。')
    print('   作业: %s / %s' % (todo.get('courseName') or '?', _hw_title(todo) or '?'))
    print('   共享课 / 选修课通常按学校时间线开放，请等平台上线后再试。')
    print('   用 python3 hike.py elect <账号> 查看开放状态。')


def _todo_key(info):
    return info.get('nid') or info.get('name') or ''


def _cache_todo(info, lst):
    key = _todo_key(info)
    if key:
        _TODO_CACHE[key] = lst


# ---------- 序号快照（落盘，每个账号一个文件） ----------

_SAFE_FN_CHARS = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_')


def _seq_file(info):
    """快照文件路径：data/seq_map_<账号标识>.json

    每个账号单独一个文件，避免两个进程同时写同一个文件时互相覆盖。
    账号标识优先用 nid（通常为字母数字）；含中文/特殊字符时加哈希，
    保证文件名只含 ASCII 安全字符（跨 Windows / macOS / Linux 都适用）。
    """
    key = _todo_key(info)
    if not key:
        return None
    safe = ''.join(ch for ch in key if ch in _SAFE_FN_CHARS)
    if safe != key:
        safe = '%s_%s' % (safe[:16], hashlib.md5(key.encode('utf-8')).hexdigest()[:10])
    return os.path.join(SEQ_DIR, 'seq_map_%s.json' % safe)


def _seq_load(info):
    """读某个账号的快照，返回 dict；无文件/损坏返回 {}"""
    path = _seq_file(info)
    if not path:
        return {}
    try:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (IOError, OSError, ValueError):
        return {}


def _seq_save_snapshot(info, lst):
    """把当前待办列表的「序号 → 作业」快照写盘（覆盖该账号的旧快照）

    在 tasks / task 成功后调用。写入失败不影响主流程（只告警）。
    """
    key = _todo_key(info)
    path = _seq_file(info)
    if not key or not path or not lst:
        return
    items = []
    for i, it in enumerate(lst, 1):
        items.append({
            'seq': i,
            'hw': it.get('activityTaskId'),
            'title': _hw_title(it),
            'course': it.get('courseName') or it.get('courseId'),
        })
    try:
        if not os.path.isdir(SEQ_DIR):
            os.makedirs(SEQ_DIR)
        tmp = path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'nid': key, 'ts': time.time(), 'items': items},
                      f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
        _seq_purge_expired()
    except (IOError, OSError) as e:
        print('⚠️ 序号快照写入失败（不影响作答，但跨命令防护会失效）: %s' % e)


def _seq_get(info, seq):
    """从快照里取第 seq 条记录；无快照/过期返回 (None, 原因)"""
    key = _todo_key(info)
    if not key or not str(seq).isdigit():
        return None, '无快照'
    snap = _seq_load(info)
    if not snap:
        return None, '无快照'
    age = time.time() - float(snap.get('ts') or 0)
    if age > SEQ_TTL:
        return None, '快照过期（%.0f 分钟前）' % (age / 60.0)
    for it in snap.get('items') or []:
        if int(it.get('seq') or 0) == int(seq):
            return it, ''
    return None, '快照里没有第 %d 条' % int(seq)


def _seq_purge_expired():
    """清理过期/残留的序号快照文件（tasks / task 成功后顺带执行）

    快照超过 SEQ_TTL 即失效，文件继续留着只是占地方；这里一并清掉过期文件
    和崩溃残留的 .json.tmp，避免 data/ 长期累积。
    """
    now = time.time()
    try:
        names = os.listdir(SEQ_DIR)
    except OSError:
        return
    for name in names:
        if not name.startswith('seq_map_'):
            continue
        path = os.path.join(SEQ_DIR, name)
        try:
            if name.endswith('.json.tmp'):
                if now - os.path.getmtime(path) > 600:
                    os.remove(path)
                continue
            if not name.endswith('.json'):
                continue
            with open(path, encoding='utf-8') as f:
                ts = float((json.load(f) or {}).get('ts') or 0)
            if now - ts > SEQ_TTL:
                os.remove(path)
        except (IOError, OSError, ValueError):
            continue


def _session(cookie):
    """按 cookie + 线程复用 Session，避免并行课程查询共用同一连接池。"""
    key = cookie[-32:] if cookie else ''
    pools = getattr(_SESSIONS, 'pools', None)
    if pools is None:
        pools = {}
        _SESSIONS.pools = pools
    with _SESSION_LOCK:
        s = pools.get(key)
        if s is None:
            s = requests.Session()
            s.verify = False
            s.trust_env = False
            adapter = requests.adapters.HTTPAdapter(
                pool_connections=SAVE_WORKERS + 2,
                pool_maxsize=SAVE_WORKERS + 2,
                max_retries=0)
            s.mount('https://', adapter)
            s.mount('http://', adapter)
            pools[key] = s
        return s


def parse_course_url(url):
    """从课程 URL 解析 courseId / libraryFolderId / classId"""
    parts = [p for p in urllib.parse.urlparse(url).path.split('/') if p]
    out = {'courseId': None, 'libraryFolderId': None, 'classId': None}
    if 'agent-course-full' in parts:
        i = parts.index('agent-course-full')
        if len(parts) > i + 1:
            out['courseId'] = parts[i + 1]
        # 完整格式: agent-course-full/{courseId}/{lib}/{node}/{classId}/stu/study
        if len(parts) > i + 2:
            out['libraryFolderId'] = parts[i + 2]
        if len(parts) > i + 4:
            out['classId'] = parts[i + 4]
    return out


def cookie_identity(cookie):
    """从 cookie 串解析身份"""
    kv = {}
    for seg in cookie.split(';'):
        seg = seg.strip()
        if '=' in seg:
            k, v = seg.split('=', 1)
            kv[k.strip()] = v.strip()
    name, uid, nid, uuid = None, None, None, None
    raw = kv.get('CASLOGC')
    if raw:
        try:
            d = json.loads(urllib.parse.unquote(raw))
            name = d.get('realName') or d.get('username')
            uid = d.get('userId')
            uuid = d.get('uuid')
        except Exception as e:
            # 不阻断流程，但要说出来：身份解析异常会让 whoami 显示「未知」
            jprint('⚠️ CASLOGC 解析异常（姓名/uid 可能显示为未知）: %s' % e)
    for tk in ('polymas-token', 'ai-poly'):
        if kv.get(tk):
            try:
                p = kv[tk].split('.')[1]
                p += '=' * (-len(p) % 4)
                d = json.loads(base64.urlsafe_b64decode(p))
                nid = d.get('loginId') or d.get('userNid')
                break
            except Exception as e:
                jprint('⚠️ %s 里的 nid 解析异常（save/submit 可能缺 studentId）: %s' % (tk, e))
    return {'name': name or '未知', 'userId': uid, 'nid': nid, 'uuid': uuid}


def account_nid(info):
    """账号 nid；部分旧索引没有 nid 时从 cookie 再解析一次。"""
    info = info or {}
    nid = info.get("nid")
    if nid:
        return nid
    try:
        return (cookie_identity(info.get("cookie") or "") or {}).get("nid") or ""
    except Exception:
        return ""


def load_cookies():
    """加载所有已保存的 cookie"""
    out = {}
    if not os.path.isdir(BASE_COOKIES):
        return out
    for f in sorted(os.listdir(BASE_COOKIES)):
        if not f.endswith('.txt'):
            continue
        path = os.path.join(BASE_COOKIES, f)
        try:
            with open(path, encoding='utf-8') as fh:
                ck = fh.read().strip()
        except Exception:
            continue
        if not ck:
            continue
        ident = cookie_identity(ck)
        label = f[:-4]  # 去掉 .txt
        out[label] = {'file': path, 'cookie': ck, **ident}
    return out


def find_account(key):
    """按关键词模糊匹配账号"""
    allc = load_cookies()
    if not allc:
        return None, allc
    if key in allc:
        return key, allc
    for label, info in allc.items():
        if key in label or (info.get('name') and key in info['name']) \
                or (info.get('userId') and key == str(info['userId'])):
            return label, allc
    return None, allc


# ---------------- API ----------------

def _retry_request(fn, attempts=3, base_delay=0.8):
    """对连接重置/超时做有限重试；业务 JSON 错误不重试。"""
    last = None
    for i in range(max(1, attempts)):
        try:
            return fn()
        except requests.exceptions.RequestException as e:
            last = e
            if i + 1 < attempts:
                time.sleep(base_delay * (i + 1))
    raise last


def api_post(cookie, path, body, timeout=25):
    r = _retry_request(
        lambda: _session(cookie).post(BASE + path, headers=hdrs(cookie), json=body, timeout=timeout)
    )
    return r.json()


def api_get(cookie, path, params, timeout=20):
    r = _retry_request(
        lambda: _session(cookie).get(BASE + path, headers=hdrs(cookie), params=params, timeout=timeout)
    )
    return r.json()


# ================= 选修课新平台：加解密 + 请求 =================
# 加密链路（2026-10 实测，65/65 请求可解密）：
#   1) GET  {EXAM_HAS_HOST}/app-commserv-user/c/has?uid=RSA({"module":3})
#   2) 返回 rt.sl（172字符）；用公钥做模幂 → {"cKey":"...","key":"...","module":3}
#   3) cKey(16字符) 作为 AES-128 密钥
#   4) AES-128-CBC + IV='1g3qqdh4jvbskb9x' + PKCS7 + Base64 → secretStr


def exam_pubkey():
    from Crypto.PublicKey import RSA
    return RSA.import_key(base64.b64decode(EXAM_PUB_KEY_B64))


def exam_unpub(sl):
    """用公钥做模幂解出 sl 里的 JSON（等价 rsaUtil.decrypt(sl, publicKey)）"""
    raw = base64.b64decode(sl)
    k = exam_pubkey()
    m = pow(int.from_bytes(raw, 'big'), k.e, k.n)
    b = m.to_bytes((k.n.bit_length() + 7) // 8, 'big')
    i = b.find(b'{')
    if i < 0:
        raise ValueError('sl 解析失败')
    return json.loads(b[i:])


def exam_make_uid(module=EXAM_MODULE):
    """构造 c/has 的 uid：Base64(RSA_encrypt({"module":N}))

    注意：JSEncrypt 用的是 PKCS#1 v1.5 填充，不是裸模幂，
    裸模幂服务端解不出来（会返回"接口异常"）。
    """
    from Crypto.Cipher import PKCS1_v1_5
    payload = json.dumps({'module': module}, separators=(',', ':'))
    cipher = PKCS1_v1_5.new(exam_pubkey())
    return base64.b64encode(cipher.encrypt(payload.encode())).decode()


def exam_aes_encrypt(data, ckey):
    """AES-128-CBC/PKCS7/Base64，对应 aesUtil.encrypt"""
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
    if isinstance(data, (dict, list)):
        data = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    if isinstance(data, str):
        data = data.encode('utf-8')
    if isinstance(ckey, str):
        ckey = ckey.encode()
    c = AES.new(ckey, AES.MODE_CBC, EXAM_AES_IV)
    return base64.b64encode(c.encrypt(pad(data, 16))).decode()


def exam_aes_decrypt(secret, ckey):
    """解密 secretStr，JSON 时返回 dict"""
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad
    if isinstance(ckey, str):
        ckey = ckey.encode()
    raw = base64.b64decode(secret)
    pt = unpad(AES.new(ckey, AES.MODE_CBC, EXAM_AES_IV).decrypt(raw), 16)
    s = pt.decode('utf-8', 'ignore')
    if s[:1] in ('{', '['):
        try:
            return json.loads(s)
        except Exception:
            pass
    return s


def _exam_cache_file():
    return os.path.join(BASE_DATA, 'exam_ckeys.json')


def exam_load_ckeys():
    try:
        return json.load(open(_exam_cache_file(), encoding='utf-8'))
    except Exception:
        return {}


def exam_save_ckeys(d):
    try:
        os.makedirs(BASE_DATA, exist_ok=True)
        with open(_exam_cache_file(), 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def exam_get_ckey(cookie, module=EXAM_MODULE, force=False):
    """获取指定 module 的 cKey（带本地缓存，失败自动刷新）

    cKey 缓存必须按「账号 + module」隔离：不同账号的会话 key 不能混用。
    返回 (cKey, info_dict) 或 (None, None)
    """
    cache = exam_load_ckeys()
    ident = cookie_identity(cookie)
    scope = str(ident.get('userId') or '')
    if not scope:
        # 无 userId 时用 cookie 摘要隔离，不能退化成只按 module 缓存
        scope = 'sha1:' + hashlib.sha1(cookie.encode('utf-8')).hexdigest()[:16]
    key = '%s:%s' % (scope, module)
    if not force and cache.get(key, {}).get('cKey'):
        return cache[key]['cKey'], cache[key]

    uid = exam_make_uid(module)
    url = EXAM_HAS_HOST + '/app-commserv-user/c/has'
    try:
        r = _session(cookie).get(url, headers=hdrs(cookie),
                                params={'uid': uid}, timeout=12)
        j = r.json()
        sl = ((j.get('rt') or {}).get('sl')) or ''
        if not sl:
            return None, None
        info = exam_unpub(sl)
    except Exception as e:
        _ = e
        return None, None
    info['_scope'] = scope
    cache[key] = info
    exam_save_ckeys(cache)
    return info.get('cKey'), info


def exam_headers(cookie, origin=None):
    """新平台专用请求头（与老平台不同：表单格式 + 对应站点 Origin/Referer）"""
    h = hdrs(cookie)
    h.update({
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': '*/*',
        'Origin': origin or 'https://onlineexamh5new.zhihuishu.com',
        'Referer': (origin or 'https://onlineexamh5new.zhihuishu.com') + '/',
        'X-Requested-With': 'mark.via',
    })
    return h


# 新平台的几个域名及各自 Origin
EXAM_SITES = {
    'exam':  ('https://studentexam-api.zhihuishu.com', 'https://onlineexamh5new.zhihuishu.com'),
    'study': ('https://studyservice-api.zhihuishu.com', 'https://studyvideoh5.zhihuishu.com'),
    'kg':    ('https://kgshare-api.zhihuishu.com',      'https://studyvideoh5.zhihuishu.com'),
    'live':  ('https://appcomm-live-api.zhihuishu.com', 'https://studyvideoh5.zhihuishu.com'),
}


def exam_api(cookie, path, body, module=EXAM_MODULE, timeout=10, site='exam'):
    """新平台 POST：自动取 cKey → 加密 → 发送 → 返回 JSON

    path  形如 '/studentExam/gateway/t/v1/student/doHomework'
          （study 站点时 path 形如 '/gateway/t/v1/learning/videolist'）
    site  'exam' | 'study' | 'kg'，决定域名与 Origin
    返回 (data_dict_or_None, raw_text, err)
    """
    ckey, _ = exam_get_ckey(cookie, module)
    if not ckey:
        return None, '', '获取 cKey 失败（登录态可能已失效）'
    secret = exam_aes_encrypt(body, ckey)
    host, origin = EXAM_SITES.get(site, EXAM_SITES['exam'])
    url = host + path
    try:
        r = _retry_request(
            lambda: _session(cookie).post(
                url, headers=exam_headers(cookie, origin),
                data={'secretStr': secret}, timeout=timeout),
            attempts=2, base_delay=0.5,
        )
        txt = r.text
        try:
            j = r.json()
        except Exception:
            low = (txt or '')[:1500].lower()
            if '<html' in low or '<!doctype' in low:
                tm = _re.search(r'<title[^>]*>(.*?)</title>', txt or '', _re.S | _re.I)
                title = _re.sub(r'<[^>]+>', '', tm.group(1)).strip() if tm else ''
                if any(k in low for k in ('passport', 'login', '登录', '统一身份')):
                    hint = '新平台登录态失效'
                elif any(k in low for k in ('验证', 'captcha', 'risk', '滑块', '安全')):
                    hint = '触发平台验证'
                else:
                    hint = '接口返回网页'
                return None, txt, ('智慧树新平台返回 HTML 页面（%s%s），'
                                   '请在查询页重新登录后再试'
                                   % (hint, ('：' + title[:40]) if title else ''))
            return None, txt, '响应不是 JSON: %s' % txt[:120]
        code = j.get('code')
        if code not in (0, 200, None):
            return j, txt, 'code=%s msg=%s' % (code, j.get('message') or j.get('msg'))
        return j, txt, None
    except Exception as e:
        return None, '', '请求异常: %s' % e


def get_progress(cookie, course):
    j = api_get(cookie, '/student-course/study/student/resource/courseStudy',
                {'courseId': course, 'term': TERM})
    return j.get('data') or {}


def get_tree(cookie, course, lib, cls):
    j = api_post(cookie, '/student-course/study/student/resource/queryTree',
                 {'libraryFolderId': lib, 'classId': cls, 'courseId': course, 'term': TERM})
    d = j.get('data')
    return d if isinstance(d, list) else []


def flatten(tree):
    """把章节树摊平成叶子列表"""
    leafs = []

    def walk(node, path):
        d = node.get('detail') or {}
        title = d.get('title') or '?'
        cur = path + [title]
        kids = node.get('children') or []
        if kids:
            for k in kids:
                walk(k, cur)
        else:
            dur = 0
            ext = d.get('ext')
            if ext:
                try:
                    obj = json.loads(ext) if isinstance(ext, str) else ext
                    dur = int(obj.get('duration') or 0)
                except Exception:
                    dur = 0
            leafs.append({'nodeId': node.get('nodeId'), 'title': title,
                          'path': ' / '.join(cur), 'duration': dur,
                          'isFinished': node.get('isFinished')})

    for n in tree:
        walk(n, [])
    return leafs


def report(cookie, course, rid, start, end):
    now = int(time.time() * 1000)
    body = {
        'courseId': course, 'resourceId': rid,
        'startWatchTime': start, 'endWatchTime': end,
        'studyTotalTime': end - start,
        'startDate': now, 'endDate': now + 200,
        'clientType': 'pc',
    }
    j = api_post(cookie, '/student-course/study/student/record/report', body)
    return j.get('code'), ((j.get('data') or {}).get('completeRate'))


# ---------------- 命令 ----------------

def cmd_whoami():
    allc = load_cookies()
    if not allc:
        print('没有找到任何已保存的 cookie')
        print(f'目录: {BASE_COOKIES}')
        return
    print(f'已保存 {len(allc)} 个账号:')
    print()
    print(f'{"标签":12s} {"姓名":8s} {"userId":12s} {"nid":14s} {"文件"}')
    print('-' * 76)
    for label, info in allc.items():
        print(f'{label:12s} {str(info.get("name")):8s} {str(info.get("userId")):12s} '
              f'{str(info.get("nid")):14s} {os.path.basename(info["file"])}')


def cmd_import(label=None, from_file=None, from_string=None, force=False):
    """从浏览器复制的 cookie 导入为账号文件（跨平台，无需 root）

    用法:
      hike.py import 张三 --from-file cookie.txt
      hike.py import 张三 --from-string "CASLOGC=...; zhs-jt-cas=..."
    """
    raw = None
    if from_file:
        if not os.path.exists(from_file):
            print('❌ 文件不存在: %s' % from_file)
            return False
        with open(from_file, encoding='utf-8', errors='ignore') as fh:
            raw = fh.read()
    elif from_string:
        raw = from_string
    else:
        print('❌ 需要 --from-file 或 --from-string')
        return False

    ck = normalize_cookie(raw)
    if not ck:
        print('❌ 没有解析出任何 cookie，请确认复制的是完整 Cookie 头')
        return False
    if 'polymas' not in raw and 'zhihuishu' not in raw and 'CASLOGC' not in ck:
        print('⚠️ 警告：没看到 polymas/zhihuishu 相关标识，可能不是这套平台的 cookie')

    # 验证有效性（必须接口返回 code=200 才算通过，避免过期 cookie 也被当成有效）
    ident = cookie_identity(ck)
    print('解析结果: %d 个 cookie 项' % len(ck.split(';')))
    print('身份: %s   userId=%s' % (ident.get('name'), ident.get('userId')))
    ok = False
    try:
        j = hike_get(ck, '/student-course/stu/todo/findNoFinishTaskTotal',
                     {'keyword': '', 'type': '', 'pageNum': 1, 'pageSize': 1})
        code = str(j.get('code') or '')
        if code == '200':
            ok = True
            total = (j.get('data') or {}).get('totalCount') or 0
            print('✅ 验证通过：待办 %d 条' % total)
        else:
            msg = str(j.get('msg') or j.get('message') or j.get('text') or '')[:80]
            if _is_server_error(code, msg):
                print('⚠️ 暂时无法验证：平台服务端异常（code=%s %s）' % (code, msg))
                print('   请稍后重试；这不一定是 cookie 问题，不用急着重登。')
            else:
                print('⚠️ 验证失败: code=%s %s' % (code, msg))
                print('   （cookie 可能已过期，或不是这套平台的登录态）')
    except Exception as e:
        print('⚠️ 验证失败: %s' % str(e)[:80])
        print('   （cookie 可能已过期，或不是这套平台的登录态）')

    if not ok and not force:
        print('')
        print('未通过验证，未写入。确实要保存请加 --force')
        return False

    if not label:
        label = ident.get('name') or 'unknown'
    base = label if label.endswith('_cookie') else label + '_cookie'
    if not os.path.isdir(BASE_COOKIES):
        os.makedirs(BASE_COOKIES, exist_ok=True)
    path = os.path.join(BASE_COOKIES, base + '.txt')
    if os.path.exists(path) and not force:
        with open(path, encoding='utf-8') as fh:
            old = fh.read().strip()
        if old != ck:
            print('')
            print('⚠️ %s 已存在且内容不同（旧文件可能仍有效）' % os.path.basename(path))
            print('   覆盖请加 --force')
            return False
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(ck)
    print('💾 已保存: %s' % os.path.basename(path))
    return True


def normalize_cookie(raw):
    """把各种来源的 cookie 文本规范化成一行 a=b; c=d

    支持：Cookie 头原样、HAR 里的 name/value 对、JSON 数组、带引号和换行的粘贴内容
    """
    if not raw:
        return ''
    s = raw.strip()
    # JSON 数组（如 HAR 里导出的 cookies 结构）——必须先确认整体真的是 JSON，
    # 否则像 CASLOGC={%22realName%22...} 这种以 { 开头的 cookie 值会被误判
    looks_json = (s.startswith('[') or (s.startswith('{') and s.endswith('}'))) \
        and '\n' not in s[:200] and '=' not in s.split('\n')[0].split(':')[0]
    if looks_json:
        try:
            d = json.loads(s)
            if isinstance(d, dict) and 'cookies' in d:
                d = d['cookies']
            if isinstance(d, list) and d and isinstance(d[0], dict) \
                    and all('name' in x and 'value' in x for x in d if isinstance(x, dict)):
                parts = ['%s=%s' % (x.get('name'), x.get('value'))
                         for x in d if x.get('name') and x.get('value') is not None]
                return '; '.join(parts)
        except Exception:
            pass
    # 去掉 curl -H 'Cookie: ...' 这类外壳
    low = s.lower().find('cookie:')
    if 0 <= low < 40:
        s = s[low + 7:]
    # 兜底：去掉任何位置残留的 cookie: 前缀标记
    s = s.replace('cookie:', '').replace('Cookie:', '')
    # 多行转单行
    s = s.replace('\r', '').replace('\n', '; ')
    parts = []
    for seg in s.split(';'):
        seg = seg.strip().strip('"\'').strip()
        if not seg or '=' not in seg:
            continue
        k, v = seg.split('=', 1)
        k = k.strip()
        v = v.strip().strip('"\'')
        if k and k.lower() not in ('cookie', 'path', 'domain', 'expires', 'max-age',
                                   'secure', 'httponly', 'samesite'):
            parts.append('%s=%s' % (k, v))
    # 去重（同名保留最后一个）
    seen = {}
    for p in parts:
        k = p.split('=', 1)[0]
        seen[k] = p
    return '; '.join(seen.values())


# ---------------- 浏览器登录自动取 cookie（login 命令） ----------------
# 思路：用临时用户目录启动 Edge/Chrome（带 --remote-debugging-port），
# 让用户在窗口里正常登录；登录后通过 CDP（Chrome DevTools Protocol）读取
# 浏览器已解密的 cookie。这样不需要用户懂 F12，也不需要解密浏览器的 cookie 库
# （新版 Chromium 用 App-Bound 加密，直接读库解不开）。
# CDP 客户端用纯标准库实现（socket + WebSocket 帧 + JSON-RPC），不依赖 Node/第三方包。

# 默认从考试页进入：登录后同时拿到老平台 + 选修课新平台 cookie。
# 只进 hike-teaching-center 会少考试页会话，导致 exam/pump 返回未登录 HTML。
# 需要回退到教学中心可用 HIKE_LOGIN_URL 覆盖。
LOGIN_URL = 'https://onlineexamh5new.zhihuishu.com/stuExamWeb.html'
LEGACY_LOGIN_URL = 'https://hike-teaching-center.polymas.com/'
# 这些 cookie 的名字出现后，才认为「可能已登录」，再去请求接口验证（减少无效请求）
LOGIN_MARKERS = ('hike-polymas-identity', 'CASLOGC', 'polymas-token', 'ai-poly', 'zhs-jt-cas')
# cookie 输出顺序：关键的放前面，未知的按出现顺序放后面
COOKIE_ORDER = ['hike-polymas-identity', 'CASLOGC', 'AI-POLY-UINFO', 'polymas-token',
                'ai-poly', 'zhs-jt-cas', 'CASTGC', 'jt-cas', 'SESSION', 'locale',
                'aic-zhs-u', 'SERVERID', 'JSESSIONID', 'INGRESSCOOKIE', 'acw_tc',
                'gdxidpyhxdE', '__snaker__id']


def find_browser(prefer=None, explicit_path=None):
    """查找本机可用的 Chromium 内核浏览器，返回 (路径, 类型) 或 (None, None)

    prefer       : 'edge' / 'chrome'（None 表示按内置顺序）
    explicit_path: 直接指定的可执行文件路径（优先级最高）
    """
    if explicit_path:
        if os.path.isfile(explicit_path):
            return explicit_path, 'explicit'
        return None, None
    prefer = (prefer or '').strip().lower() or None
    cands = []
    sysname = platform.system()
    if sysname == 'Windows':
        pf = os.environ.get('ProgramFiles', r'C:\Program Files')
        pf86 = os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)')
        lad = os.environ.get('LOCALAPPDATA', '')
        cands = [
            ('edge', os.path.join(pf86, 'Microsoft', 'Edge', 'Application', 'msedge.exe')),
            ('edge', os.path.join(pf, 'Microsoft', 'Edge', 'Application', 'msedge.exe')),
            ('edge', os.path.join(lad, 'Microsoft', 'Edge', 'Application', 'msedge.exe')),
            ('chrome', os.path.join(pf, 'Google', 'Chrome', 'Application', 'chrome.exe')),
            ('chrome', os.path.join(pf86, 'Google', 'Chrome', 'Application', 'chrome.exe')),
            ('chrome', os.path.join(lad, 'Google', 'Chrome', 'Application', 'chrome.exe')),
        ]
    elif sysname == 'Darwin':
        cands = [
            ('edge', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'),
            ('chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
        ]
    else:
        for nm, kind in (('microsoft-edge', 'edge'), ('google-chrome', 'chrome'),
                         ('google-chrome-stable', 'chrome'), ('chromium', 'chrome'),
                         ('chromium-browser', 'chrome')):
            p = shutil.which(nm)
            if p:
                cands.append((kind, p))
    for kind, path in cands:
        if prefer and prefer != kind:
            continue
        if os.path.isfile(path):
            return path, kind
    return None, None


def _free_port():
    """挑一个空闲的本地端口给浏览器调试用"""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]
    finally:
        s.close()


def _http_json(url, timeout=5):
    """请求本地调试端口的 JSON 接口（不走系统代理）"""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(url, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8'))


def _ws_connect(url, timeout=20):
    """打开 WebSocket 连接，返回 (socket, 已读到的多余字节)"""
    p = urllib.parse.urlparse(url)
    host = p.hostname
    port = p.port or (443 if p.scheme == 'wss' else 80)
    path = p.path + (('?' + p.query) if p.query else '')
    sock = socket.create_connection((host, port), timeout=timeout)
    key = base64.b64encode(os.urandom(16)).decode()
    req = ('GET %s HTTP/1.1\r\n'
           'Host: %s:%d\r\n'
           'Upgrade: websocket\r\n'
           'Connection: Upgrade\r\n'
           'Sec-WebSocket-Key: %s\r\n'
           'Sec-WebSocket-Version: 13\r\n\r\n') % (path, host, port, key)
    sock.sendall(req.encode('utf-8'))
    data = b''
    while b'\r\n\r\n' not in data:
        chunk = sock.recv(4096)
        if not chunk:
            raise IOError('websocket 握手失败：连接被关闭')
        data += chunk
    head, _, rest = data.partition(b'\r\n\r\n')
    first = head.split(b'\r\n')[0].decode('latin-1', 'replace')
    if ' 101 ' not in first:
        raise IOError('websocket 握手被拒绝: %s' % first)
    return sock, rest


def _ws_send_frame(sock, opcode, payload):
    """发送一个客户端帧（必须加掩码）"""
    header = bytearray([0x80 | opcode])
    n = len(payload)
    if n < 126:
        header.append(0x80 | n)
    elif n < 65536:
        header.append(0x80 | 126)
        header += struct.pack('!H', n)
    else:
        header.append(0x80 | 127)
        header += struct.pack('!Q', n)
    mask = os.urandom(4)
    header += mask
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    sock.sendall(bytes(header) + masked)


def _ws_read_exact(sock, buf, n):
    while len(buf) < n:
        chunk = sock.recv(65536)
        if not chunk:
            raise IOError('websocket 连接已关闭')
        buf += chunk
    return buf[:n], buf[n:]


def _ws_recv_frame(sock, buf):
    """读一帧，返回 (fin, opcode, payload, 剩余缓冲)"""
    h, buf = _ws_read_exact(sock, buf, 2)
    fin = bool(h[0] & 0x80)
    opcode = h[0] & 0x0F
    masked = bool(h[1] & 0x80)
    n = h[1] & 0x7F
    if n == 126:
        d, buf = _ws_read_exact(sock, buf, 2)
        n = struct.unpack('!H', d)[0]
    elif n == 127:
        d, buf = _ws_read_exact(sock, buf, 8)
        n = struct.unpack('!Q', d)[0]
    mask = b''
    if masked:
        mask, buf = _ws_read_exact(sock, buf, 4)
    payload, buf = _ws_read_exact(sock, buf, n)
    if masked and mask:
        payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    return fin, opcode, payload, buf


class _CdpSession(object):
    """极简 Chrome DevTools Protocol 客户端（浏览器级 WebSocket + JSON-RPC）"""

    def __init__(self, ws_url, timeout=20):
        self.sock, self.buf = _ws_connect(ws_url, timeout=timeout)
        self.sock.settimeout(timeout)
        self._id = 0

    def call(self, method, params=None, timeout=20):
        self._id += 1
        myid = self._id
        self.sock.settimeout(timeout)
        _ws_send_frame(self.sock, 0x1,
                       json.dumps({'id': myid, 'method': method,
                                   'params': params or {}}).encode('utf-8'))
        deadline = time.time() + timeout
        fragments = b''
        while time.time() < deadline:
            fin, opcode, payload, self.buf = _ws_recv_frame(self.sock, self.buf)
            if opcode == 0x8:                      # close
                raise IOError('CDP 连接被浏览器关闭')
            if opcode == 0x9:                      # ping -> pong
                _ws_send_frame(self.sock, 0xA, payload)
                continue
            if opcode == 0xA:                      # pong
                continue
            if opcode in (0x1, 0x0):               # text / continuation
                fragments += payload
                if not fin:
                    continue
                text = fragments.decode('utf-8', 'replace')
                fragments = b''
                try:
                    msg = json.loads(text)
                except Exception:
                    continue
                if msg.get('id') != myid:
                    continue                       # 事件，忽略
                if msg.get('error'):
                    raise IOError('CDP 调用失败: %s' % str(msg['error'])[:120])
                return msg.get('result') or {}
        raise IOError('CDP 响应超时: %s' % method)

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def cdp_cookies(port, timeout=20):
    """读取浏览器里当前的全部 cookie（浏览器级，已由浏览器解密）"""
    info = _http_json('http://127.0.0.1:%d/json/version' % port, timeout=timeout)
    ws_url = info.get('webSocketDebuggerUrl')
    if not ws_url:
        raise IOError('浏览器没有返回调试地址')
    sess = _CdpSession(ws_url, timeout=timeout)
    try:
        r = sess.call('Storage.getCookies', {}, timeout=timeout)
    finally:
        sess.close()
    return r.get('cookies') or []


def _cookie_relevant(domain):
    """是否属于本平台相关域名（polymas.com / zhihuishu.com 及其子域）"""
    d = (domain or '').lstrip('.').lower()
    return (d == 'polymas.com' or d.endswith('.polymas.com')
            or d == 'zhihuishu.com' or d.endswith('.zhihuishu.com'))


def cookies_to_header(cookies):
    """把 CDP 返回的 cookie 列表拼成 Cookie 头字符串

    - 只保留 polymas / zhihuishu 相关域
    - 同名 cookie 去重：优先 polymas 域，再按 COOKIE_ORDER 排序
    """
    rel = [c for c in (cookies or []) if _cookie_relevant(c.get('domain'))]

    def _prio(c):
        nm = c.get('name') or ''
        oi = COOKIE_ORDER.index(nm) if nm in COOKIE_ORDER else len(COOKIE_ORDER)
        dom = (c.get('domain') or '').lstrip('.').lower()
        dp = 0 if (dom == 'polymas.com' or dom.endswith('.polymas.com')) else 1
        return (oi, dp)

    chosen = {}
    for c in sorted(rel, key=_prio):
        nm = c.get('name')
        if nm and nm not in chosen:
            chosen[nm] = c
    return '; '.join('%s=%s' % (nm, c.get('value') or '') for nm, c in chosen.items())


def _login_cookie_check(cookie):
    """用待办接口验证 cookie 是否真的可用，返回 (ok, 待办数/错误信息)"""
    try:
        j = hike_get(cookie, '/student-course/stu/todo/findNoFinishTaskTotal',
                     {'keyword': '', 'type': '', 'pageNum': 1, 'pageSize': 1},
                     timeout=10, retries=1)
        code = str(j.get('code') or '')
        if code == '200':
            return True, (j.get('data') or {}).get('totalCount') or 0
        return False, 'code=%s %s' % (code, str(j.get('msg') or '')[:40])
    except Exception as e:
        return False, str(e)[:60]


def _kill_windows_by_cmdline(prof):
    """Windows 兜底：只杀命令行里含本次临时 profile 路径的浏览器进程"""
    try:
        ps = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and "
              "$_.CommandLine.Contains('%s') } | ForEach-Object { "
              "Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
              % prof.replace("'", "''"))
        subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=40)
    except Exception:
        pass


def _close_login_browser(proc, prof):
    """关闭 login 用的临时浏览器，并删除临时 profile"""
    if proc is not None and proc.poll() is None:
        try:
            if platform.system() == 'Windows':
                subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               timeout=20)
            else:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except Exception:
                    proc.kill()
        except Exception:
            pass
    # 冗余清理：只针对本次临时 profile 的进程，不会误杀用户自己的浏览器
    if platform.system() == 'Windows' and os.path.isdir(prof):
        _kill_windows_by_cmdline(prof)
    for _ in range(12):
        shutil.rmtree(prof, ignore_errors=True)
        if not os.path.exists(prof):
            break
        time.sleep(0.5)


def cmd_login(label=None, browser=None, browser_path=None, timeout=300,
              keep_open=False, headless=False):
    """打开临时浏览器窗口让用户登录，登录后自动读取 cookie 并保存（跨平台）

    默认登录页是考试页，一次登录同时拿老平台 + 新平台 cookie；
    如需只登教学中心，设 HIKE_LOGIN_URL=https://hike-teaching-center.polymas.com/

    用法:
      hike.py login              自动识别账号名并保存
      hike.py login 张三       保存为 cookies/张三_cookie.txt（覆盖更新）
    可选:
      --browser edge|chrome   指定浏览器
      --browser-path <exe>    浏览器可执行文件路径
      --timeout N             最长等待秒数（默认 300）
      --keep-open             登录成功后不关窗口（调试用，注意会留下临时配置）
    """
    exe, kind = find_browser(prefer=browser,
                             explicit_path=browser_path or os.environ.get('HIKE_BROWSER_PATH'))
    if not exe:
        print('❌ 没找到可用的 Edge / Chrome 浏览器')
        print('   可用 --browser-path <路径> 指定，或设置环境变量 HIKE_BROWSER_PATH')
        return False

    try:
        timeout = int(timeout)
    except Exception:
        timeout = 300
    prof = tempfile.mkdtemp(prefix='hike-login-')
    port = _free_port()
    args = [exe,
            '--user-data-dir=%s' % prof,
            '--remote-debugging-port=%d' % port,
            '--remote-allow-origins=*',
            '--no-first-run',
            '--no-default-browser-check',
            '--new-window']
    if headless:
        args.insert(1, '--headless=new')
    args.append(os.environ.get('HIKE_LOGIN_URL') or LOGIN_URL)

    print('浏览器: %s%s' % (os.path.basename(exe), '' if kind == 'explicit' else ' (%s)' % kind))
    print('临时配置: %s' % prof)
    print('请在弹出的浏览器窗口中登录智慧树 / Hike 账号；登录成功后会自动读取并保存。')
    print('最多等待 %d 秒；如需放弃，直接关闭窗口或按 Ctrl+C。' % timeout)
    print('')
    proc = None
    t0 = time.time()
    try:
        try:
            proc = subprocess.Popen(args, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
        except Exception as e:
            print('❌ 启动浏览器失败: %s' % str(e)[:120])
            return False

        # 等调试端口就绪
        ready = False
        while time.time() - t0 < 25:
            if proc.poll() is not None and proc.returncode not in (0, None):
                break
            try:
                _http_json('http://127.0.0.1:%d/json/version' % port, timeout=2)
                ready = True
                break
            except Exception:
                time.sleep(0.5)
        if not ready:
            print('❌ 浏览器调试端口未就绪（可能被安全策略拦截）')
            return False
        print('已连接浏览器，等待用户登录...')

        # 轮询 cookie，直到验证通过或超时
        last_hint = 0
        last_state = None
        while time.time() - t0 < timeout:
            dead = proc.poll() is not None
            try:
                cookies = cdp_cookies(port, timeout=5)
            except Exception:
                if dead:
                    print('❌ 登录窗口已关闭，等待中止')
                    return False
                time.sleep(1)
                continue
            header = cookies_to_header(cookies)
            names = set(c.get('name') for c in cookies if _cookie_relevant(c.get('domain')))
            if header and (set(LOGIN_MARKERS) & names):
                good, info = _login_cookie_check(header)
                if good:
                    print('')
                    print('✅ 检测到登录成功（待办 %s 条），正在保存 cookie...' % info)
                    # 登录成功后再等页面把考试页会话 cookie 写完，避免只抓到老平台
                    # 的 11 个 cookie（第一次登录只能查老平台）。
                    time.sleep(2)
                    try:
                        cookies2 = cdp_cookies(port, timeout=8)
                        header2 = cookies_to_header(cookies2)
                        if header2:
                            header = header2
                    except Exception:
                        pass
                    saved = cmd_import(label, from_string=header, force=True)
                    if saved:
                        ident = cookie_identity(normalize_cookie(header))
                        name = ident.get('name') or label or 'unknown'
                        base = name if name.endswith('_cookie') else name + '_cookie'
                        JSON_DATA.update({
                            'account': ident.get('name') or label,
                            'label': base,
                            'cookieValid': True,
                            'todoCount': info,
                            'saved': True,
                            'browser': kind,
                            'file': os.path.join(BASE_COOKIES, base + '.txt'),
                        })
                        print('')
                        print('提示: cookie 为会话级，服务端约 24 小时过期；'
                              '过期后重新执行 login 即可。')
                    return bool(saved)
                last_state = info
            elapsed = int(time.time() - t0)
            if elapsed >= last_hint + 30:
                extra = ('；当前状态: %s' % last_state) if last_state else ''
                print('   ... 仍在等待登录（已等待 %ds）%s' % (elapsed, extra))
                last_hint = elapsed
            time.sleep(2)
        print('')
        print('⏱️ 等待登录超时（%ds），未保存任何 cookie' % timeout)
        return False
    except KeyboardInterrupt:
        print('')
        print('已取消（Ctrl+C），未保存任何 cookie')
        return False
    finally:
        if keep_open:
            print('(--keep-open) 浏览器保持打开；临时配置目录: %s' % prof)
        else:
            _close_login_browser(proc, prof)


def cmd_sync():
    """从 Via 数据库提取当前登录 cookie"""
    src = '/data/data/mark.via/app_webview/Default/Cookies'
    tmp = '/sdcard/.ck_sync.db'
    if not os.path.exists('/data/data/mark.via'):
        print('找不到 Via 浏览器数据目录')
        return False
    # 用 shutil.copyfile 而不是 os.system('cp ...')：路径带空格也不会断，且能拿到异常
    try:
        shutil.copyfile(src, tmp)
        os.chmod(tmp, 0o600)   # 临时库里有 cookie，收紧权限
    except Exception as e:
        print('复制 cookie 数据库失败，确认设备有 root 权限: %s' % e)
        # 尽力清理可能产生的半截文件
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass
        return False

    rows = None
    try:
        c = sqlite3.connect(tmp)
        try:
            rows = c.execute(
                "SELECT host_key,name,value,expires_utc FROM cookies "
                "WHERE host_key LIKE '%polymas%' OR host_key LIKE '%zhihuishu%'").fetchall()
        finally:
            c.close()
    except Exception as e:
        print('读取数据库失败:', e)
        return False
    finally:
        # 无论成功失败，临时库必须删掉（里面有登录态）
        try:
            os.remove(tmp)
        except Exception as e:
            print('⚠️ 临时库删除失败，请手动删除: %s (%s)' % (tmp, e))

    if not rows:
        print('数据库里没有 polymas/zhihuishu 相关 cookie')
        return False

    now = time.time()
    kv = {}
    for host, name, val, exp in rows:
        expired = False
        if exp:
            ts = (exp / 1000000) - 11644473600
            expired = ts < now
        if expired:
            continue
        if name in kv and name in ('SERVERID', 'JSESSIONID'):
            continue
        kv[name] = val

    ORDER = ['hike-polymas-identity', 'CASLOGC', 'AI-POLY-UINFO', 'polymas-token',
             'ai-poly', 'zhs-jt-cas', 'CASTGC', 'jt-cas', 'SESSION']
    parts, used = [], set()
    for k in ORDER:
        if k in kv:
            parts.append(f'{k}={kv[k]}')
            used.add(k)
    for k, v in kv.items():
        if k not in used:
            parts.append(f'{k}={v}')
    cookie = '; '.join(parts)

    ident = cookie_identity(cookie)
    if not ident.get('userId'):
        print('提取到 cookie 但无法解析身份，可能未登录')
        print('cookie 长度:', len(cookie))
        return False

    label = ident.get('name')
    if not label or label == '未知':
        label = str(ident['userId'])
    os.makedirs(BASE_COOKIES, exist_ok=True)
    # 与 import 保持一致的命名规则：统一加 _cookie 后缀
    base = label if label.endswith('_cookie') else label + '_cookie'
    out = os.path.join(BASE_COOKIES, f'{base}.txt')
    open(out, 'w', encoding='utf-8').write(cookie)
    print('✅ 已保存')
    print('  姓名: %s' % ident.get('name'))
    print('  userId: %s' % ident.get('userId'))
    print('  nid: %s' % ident.get('nid'))
    print(f'  文件: {out}')
    print(f'  长度: {len(cookie)} 字节')

    # 验证
    print('\n验证登录态...')
    try:
        j = api_post(cookie, '/student-course/student/index/queryAssistantCourseList', {})
        if j.get('code') == 200:
            print('  ✅ 登录态有效')
        else:
            print(f'  ⚠️ 返回 code={j.get("code")} {j.get("msg")}')
    except Exception as e:
        print('  验证失败:', type(e).__name__)
    return True


def cmd_status():
    """查看所有账号进度（需要已知 courseId）"""
    allc = load_cookies()
    if not allc:
        print('没有已保存的账号')
        return

    # 从 data 里尝试读取上次用的课程
    ctx_file = os.path.join(BASE_DATA, 'last_course.json')
    ctx = None
    if os.path.exists(ctx_file):
        try:
            ctx = json.load(open(ctx_file, encoding='utf-8'))
        except Exception:
            ctx = None

    if not ctx:
        print('还没有记录课程信息。请先执行:')
        print('  python3 hike.py tree <账号> <课程URL>')
        return

    print(f'课程: {ctx.get("courseId")}  学期: {TERM}')
    print()
    print(f'{"账号":10s} {"姓名":8s} {"已学":6s} {"总数":6s} {"总进度":8s} {"必学进度":8s}')
    print('-' * 60)
    for label, info in allc.items():
        try:
            d = get_progress(info['cookie'], ctx['courseId'])
            if not d:
                print(f'{label:10s} {"(无数据)":20s}')
                continue
            print(f'{label:10s} {str(info.get("name")):8s} '
                  f'{str(d.get("hasStudyCount")):6s} {str(d.get("totalResourceNum")):6s} '
                  f'{str(d.get("totalProgress")) + "%":8s} {str(d.get("mustStudyProgress")) + "%":8s}')
        except Exception as e:
            print(f'{label:10s} ERR {type(e).__name__}')


def cmd_info(account):
    """查看账号身份 + 课程概览（不需要课程 URL）"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        print('可用:', ', '.join(allc.keys()) if allc else '（无）')
        return False
    info = allc[label]
    print('%s — 账号信息' % (info.get('name') or label))
    print('-' * 58)
    print('标签    %s' % label)
    print('姓名    %s' % (info.get('name') or '?'))
    print('userId  %s' % (info.get('userId') or '?'))
    if info.get('nid'):
        print('nid     %s' % info['nid'])
    else:
        print('nid     （cookie 未包含；save/submit 会从作业详情自动取 studentId）')
    print('文件    %s' % os.path.basename(info.get('file') or '-'))
    JSON_DATA.update({'label': label, 'name': info.get('name'),
                      'userId': info.get('userId'), 'nid': info.get('nid')})
    # 顺便验证 cookie 是否仍有效
    print('')
    lst, total, err = hw_todo_list(info['cookie'])
    if lst is None:
        if str(err).startswith('服务端异常'):
            print('cookie 状态: ⚠️ 暂时无法验证（平台服务端异常）')
            print('   服务端返回: %s' % err)
            print('   请稍后重试；这不一定是 cookie 问题，不用急着重登。')
            JSON_DATA['cookieValid'] = None
            JSON_DATA['cookieError'] = err
            return False
        print('cookie 状态: ❌ 已失效（%s）' % err)
        print('  需重新获取 cookie：python3 hike.py login %s' % (info.get('name') or label))
        JSON_DATA['cookieValid'] = False
        JSON_DATA['cookieCode'] = err
        return False
    print('cookie 状态: ✅ 有效（待办 %d 条）' % total)
    JSON_DATA['cookieValid'] = True
    JSON_DATA['todoCount'] = total
    # 课程概览
    try:
        cs, _cerr = hw_my_courses(info['cookie'])
        cs = cs or []
    except Exception:
        cs = []
    if cs:
        ai = [c for c in cs if c.get('courseType') == 'hikeAiCourse']
        sh = [c for c in cs if c.get('courseType') == 'shareCourse']
        print('课程数量: %d 门（AI 课 %d / 共享课 %d）' % (len(cs), len(ai), len(sh)))
        print('查看详情: python hike.py courses %s' % label)
        JSON_DATA['courseCount'] = len(cs)
    return True


def cmd_tree(account, url_or_name):
    label, allc = find_account(account)
    if not label:
        print(f'找不到账号: {account}')
        print('可用:', list(allc.keys()))
        return False
    info = allc[label]
    # 参数既可以是完整课程 URL，也可以是课程名（复用 resolve_course 反查）
    p = None
    if str(url_or_name).startswith('http'):
        p = parse_course_url(url_or_name)
        if p['courseId'] and p['libraryFolderId'] and p['classId']:
            p = {'courseId': p['courseId'], 'lib': p['libraryFolderId'],
                 'cls': p['classId'], 'name': p['courseId']}
        else:
            p = None
    if p is None:
        r = resolve_course(info['cookie'], url_or_name)
        if not r or not r.get('lib') or not r.get('cls'):
            print('❌ 无法定位课程: %s' % url_or_name)
            print('   可传完整课程 URL，或课程名（需该课程有章节节点）。')
            print('   先执行 python hike.py courses %s 查看可用课程名。' % account)
            return False
        p = r

    print(f'账号: {label} ({info.get("name")})')
    print(f'课程: {p.get("name") or p["courseId"]}  ({p["courseId"]})')
    print(f'资源库: {p["lib"]}  班级: {p["cls"]}')
    print()

    prog = get_progress(info['cookie'], p['courseId'])
    print('当前进度:')
    print(f"  已学 {prog.get('hasStudyCount')}/{prog.get('totalResourceNum')}  "
          f"总进度 {prog.get('totalProgress')}%  必学 {prog.get('mustStudyProgress')}%")
    print()

    tree = get_tree(info['cookie'], p['courseId'], p['lib'], p['cls'])
    leafs = flatten(tree)
    unfin = [x for x in leafs if x['isFinished'] is not True]
    print(f'资源总数 {len(leafs)}，未完成 {len(unfin)}')
    if unfin:
        tot = sum(x['duration'] for x in unfin)
        print(f'未完成总时长: {tot}s = {tot / 60:.1f} 分钟 = {tot / 3600:.2f} 小时')
        print()
        for x in unfin:
            print(f"  [{x['duration']:5d}s] {x['title'][:40]:42s} {x['nodeId']}")
    # 记录课程上下文
    os.makedirs(BASE_DATA, exist_ok=True)
    json.dump({'courseId': p['courseId'], 'libraryFolderId': p['lib'],
               'classId': p['cls'], 'url': url_or_name},
              open(os.path.join(BASE_DATA, 'last_course.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(f'\n已保存课程上下文到 {BASE_DATA}/last_course.json')
    JSON_DATA.update({'courseId': p['courseId'], 'name': p.get('name'),
                      'libraryFolderId': p['lib'], 'classId': p['cls'],
                      'total': len(leafs), 'unfinished': len(unfin)})
    return True


def cmd_run(account, url, dry=False, video_limit=None):
    label, allc = find_account(account)
    if not label:
        print(f'找不到账号: {account}')
        print('可用:', list(allc.keys()))
        return False
    info = allc[label]
    p = parse_course_url(url)
    if not all(p.values()):
        print('URL 解析失败:', p)
        return False

    course, lib, cls = p['courseId'], p['libraryFolderId'], p['classId']
    print(f'账号: {label} ({info.get("name")})')
    print(f'课程: {course}')

    tree = get_tree(info['cookie'], course, lib, cls)
    leafs = flatten(tree)
    targets = [x for x in leafs if x['isFinished'] is not True]
    selected_ids = None
    if video_limit is not None:
        try:
            limit = max(0, int(video_limit))
        except (TypeError, ValueError):
            limit = 0
        selected_videos = [
            x for x in targets if (x.get('duration') or 0) > 0
        ][:limit]
        targets = selected_videos
        selected_ids = set(x.get('nodeId') for x in targets)
        print(f'按量模式：只处理前 {limit} 个未完成视频')
        if not targets:
            print('没有符合条件的视频')
            return True
    tot = sum(x['duration'] for x in targets)

    print(f'未完成 {len(targets)} 个，总时长 {tot}s = {tot / 3600:.2f} 小时')

    if not targets:
        print('已经全部完成 ✅')
        return True

    if dry:
        print('\n[预览模式] 将要处理的资源:')
        for x in targets:
            print(f"  [{x['duration']:5d}s] {x['title'][:44]:46s} {x['nodeId']}")
        print(f'\n总时长 {tot}s，按 6 轮推进约需 {len(targets) * 0.6 * 6:.0f} 秒')
        return True

    # 并发推进
    done = {x['nodeId']: 0 for x in targets}
    pending = list(targets)
    rounds, t0 = 0, time.time()
    print('\n开始推进...')
    while pending and rounds < 80:
        rounds += 1
        nxt = []
        for x in pending:
            rid, dur = x['nodeId'], x['duration']
            cur = done[rid]
            if dur <= 0 or cur >= dur:
                continue
            end = min(cur + random.randint(150, 300), dur)
            try:
                report(info['cookie'], course, rid, cur, end)
            except Exception:
                pass
            done[rid] = end
            if end < dur:
                nxt.append(x)
        pending = nxt
        print(f'  轮次 {rounds}: 剩余 {len(nxt)}  用时 {time.time() - t0:.0f}s')
        if pending:
            time.sleep(random.uniform(1.5, 3.0))

    # 核验
    print('\n核验...')
    prog = get_progress(info['cookie'], course)
    tree2 = get_tree(info['cookie'], course, lib, cls)
    unfin2 = [x for x in flatten(tree2) if x['isFinished'] is not True]
    if selected_ids is not None:
        unfin2 = [x for x in unfin2 if x.get('nodeId') in selected_ids]
    print(json.dumps(prog, ensure_ascii=False, indent=1))
    print(f'\n本次仍未完成: {len(unfin2)}')
    for x in unfin2:
        print('  -', x['title'], x['nodeId'])
    if not unfin2:
        print('\n✅ 全部完成')
    return len(unfin2) == 0

def push_resources(cookie, course, lib, cls, dry=False, quiet=False, video_limit=None):
    """把一门课所有未完成资源刷完，返回未完成数量

    video_limit: 只处理前 N 个未完成视频，不处理文档，按视频条目数计数。
    """
    tree = get_tree(cookie, course, lib, cls)
    leafs = flatten(tree)
    targets = [x for x in leafs if x['isFinished'] is not True]
    tot = sum(x['duration'] for x in targets)
    if not quiet:
        print('  未完成 %d 个，总时长 %.1fs = %.2f 小时'
              % (len(targets), tot, tot / 3600))
    if not targets:
        if not quiet:
            print('  已经全部完成 ✅')
        return 0

    selected_ids = None
    if video_limit is not None:
        try:
            limit = max(0, int(video_limit))
        except (TypeError, ValueError):
            limit = 0
        selected_videos = [
            x for x in targets if (x.get('duration') or 0) > 0
        ][:limit]
        targets = selected_videos
        selected_ids = set(x.get('nodeId') for x in selected_videos)
        if not quiet:
            print('  按量模式：只处理前 %d 个未完成视频' % limit)
        if not targets:
            if not quiet:
                print('  没有符合条件的视频')
            return 0

    if dry:
        if not quiet:
            for x in targets[:8]:
                print('    [%5ds] %s' % (x['duration'], x['title'][:44]))
        return len(targets)

    # 文档/PPT 没有播放时长；服务端把这类资源按 1 秒完成度计算：
    # report(0, 1) 会直接返回 completeRate=100，不需要 stuViewFile。
    # 按量模式只处理视频，文档不参与计数，也不在这里处理。
    docs = [] if video_limit is not None else [
        x for x in targets if (x.get('duration') or 0) <= 0
    ]
    for x in docs:
        rid = x.get('nodeId') or x.get('fileId')
        try:
            code, rate = report(cookie, course, rid, 0, 1)
            if not quiet:
                print('    📄 %s：上报完成 code=%s rate=%s' % (
                    str(x['title'])[:48], code, rate,
                ))
        except Exception as e:
            if not quiet:
                print('    📄 上报失败：%s (%s)' % (str(x['title'])[:30], e))
        time.sleep(random.uniform(0.6, 1.2))

    videos = [x for x in targets if (x.get('duration') or 0) > 0]
    done = {x['nodeId']: 0 for x in videos}
    pending = list(videos)
    rounds, t0 = 0, time.time()
    while pending and rounds < 80:
        rounds += 1
        nxt = []
        for x in pending:
            rid, dur = x['nodeId'], x['duration']
            cur = done[rid]
            if dur <= 0 or cur >= dur:
                continue
            end = min(cur + random.choice([150, 180, 210, 240]), dur)
            try:
                report(cookie, course, rid, cur, end)
            except Exception:
                pass
            done[rid] = end
            if end < dur:
                nxt.append(x)
        pending = nxt
        if not quiet and rounds % 3 == 1:
            print('    轮次 %d: 剩余 %d  用时 %.0fs' % (rounds, len(nxt), time.time() - t0))
        if pending:
            time.sleep(random.uniform(1.5, 3.0))

    tree2 = get_tree(cookie, course, lib, cls)
    unfin2 = [x for x in flatten(tree2) if x['isFinished'] is not True]
    if selected_ids is not None:
        unfin2 = [x for x in unfin2 if x.get('nodeId') in selected_ids]
    if not quiet:
        print('  耗时 %.0fs，本次仍未完成 %d' % (time.time() - t0, len(unfin2)))
    return len(unfin2)


def resolve_course(cookie, course_name_or_id, classes=None):
    """由课程名或 courseId 反查 (courseId, libraryFolderId, classId, 课程名)

    不需要用户提供 URL。找不到返回 None。
    """
    courses, _cerr = hw_my_courses(cookie)
    if courses is None:
        return None
    # 精确匹配 → 模糊匹配 → courseId
    target = None
    for c in courses:
        if c.get('courseName') == course_name_or_id:
            target = c
            break
    if not target:
        for c in courses:
            if course_name_or_id and course_name_or_id in (c.get('courseName') or ''):
                target = c
                break
    if not target:
        for c in courses:
            if c.get('courseId') == course_name_or_id:
                target = c
                break
    if not target:
        return None

    cid = target.get('courseId')
    name = target.get('courseName')
    lib = api_get(cookie, '/teacher-course/library/course/findStudyLibraryByCourseId',
                  {'courseId': cid, 'term': TERM})
    lib = lib.get('data') if isinstance(lib, dict) else None
    if not lib:
        return {'courseId': cid, 'name': name, 'lib': None, 'cls': None}

    if classes is None:
        classes = api_post(cookie, '/student-course/student/classList',
                           {'term': TERM}).get('data') or []
    P = '/student-course/study/student/resource/queryTree'
    for cc in classes:
        d = api_post(cookie, P, {'courseId': cid, 'libraryFolderId': lib,
                                 'classId': cc['classId'], 'term': TERM})
        if d.get('data'):
            return {'courseId': cid, 'name': name, 'lib': lib, 'cls': cc['classId']}
    return {'courseId': cid, 'name': name, 'lib': lib, 'cls': None}


def cmd_runall(account, dry=False, only=None, video_limit=None):
    """一键：先查课表，再把所有可刷课程的视频刷完

    video_limit: 每门课只处理前 N 个未完成视频。
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    ck = info['cookie']

    courses, cerr = hw_my_courses(ck)
    if courses is None:
        _todo_login_error(cerr, info.get('name') or label)
        return False
    if not courses:
        print('%s — 没有已选课程' % (info.get('name') or label))
        return True
    if only:
        courses = [c for c in courses if only in (c.get('courseName') or '')]

    classes = api_post(ck, '/student-course/student/classList',
                       {'term': TERM}).get('data') or []

    print('%s — 课表（%d 门）' % (info.get('name') or label, len(courses)))
    print('=' * 80)

    # 预览阶段按课程并行探测；实际刷课仍保持串行，避免并发推视频触发风控。
    if dry:
        def probe(c):
            name = c.get('courseName') or '?'
            cid = c.get('courseId')
            ct = c.get('courseType') or '?'
            lib = api_get(ck, '/teacher-course/library/course/findStudyLibraryByCourseId',
                          {'courseId': cid, 'term': TERM})
            lib = lib.get('data') if isinstance(lib, dict) else None
            if not lib:
                return name, '⚠️  %-22s 取不到资料库，跳过' % name[:22], 'skip', '无 libraryFolderId'
            cls_hit = None
            P = '/student-course/study/student/resource/queryTree'
            for cc in classes:
                d = api_post(ck, P, {'courseId': cid, 'libraryFolderId': lib,
                                     'classId': cc['classId'], 'term': TERM})
                if d.get('data'):
                    cls_hit = cc['classId']
                    break
            if not cls_hit:
                if ct == 'shareCourse':
                    return name, '⏭️  %-22s 共享课（智慧树新接口，刷课暂不支持）' % name[:22], 'skip', '共享课需单独支持'
                return name, '⚠️  %-22s 未开放或无节点，跳过' % name[:22], 'skip', '无章节节点'
            leafs = flatten(get_tree(ck, cid, lib, cls_hit))
            unfin = [x for x in leafs if x['isFinished'] is not True]
            if not unfin:
                return name, '✅ %-22s %d/%d 已完成' % (name[:22], len(leafs), len(leafs)), 'ok', ''
            vids = [x for x in unfin if (x.get('duration') or 0) > 0]
            docs = [x for x in unfin if not (x.get('duration') or 0) > 0]
            detail = ['▶️  %-22s 未完成 %d/%d（视频 %d / 文档 %d）'
                      % (name[:22], len(unfin), len(leafs), len(vids), len(docs))]
            for x in docs[:5]:
                detail.append('      📄 %s' % str(x['title'])[:40])
            detail.append('     [预览] 待刷 视频 %d / 文档 %d' % (len(vids), len(docs)))
            return name, '\n'.join(detail), 'ok', ''

        ok_list, skip_list = [], []
        workers = min(4, max(1, len(courses)))
        with ThreadPoolExecutor(max_workers=workers) as ex:
            results = list(ex.map(probe, courses))
        for name, text, kind, reason in results:
            print(text)
            if kind == 'ok':
                ok_list.append((name, None, None, None))
            else:
                skip_list.append((name, reason))
        print('=' * 80)
        print('完成 %d 门 / 跳过 %d 门' % (len(ok_list), len(skip_list)))
        if skip_list:
            print('\n跳过明细：')
            for n, r in skip_list:
                print('  - %-22s %s' % (n[:22], r))
        return True

    ok_list, skip_list = [], []

    def run_one_course(c):
        buf = io.StringIO()
        name = c.get('courseName') or '?'
        cid = c.get('courseId')
        ct = c.get('courseType') or '?'
        ok = False
        reason = ''
        try:
            with redirect_stdout(buf):
                lib = api_get(ck, '/teacher-course/library/course/findStudyLibraryByCourseId',
                              {'courseId': cid, 'term': TERM})
                lib = lib.get('data') if isinstance(lib, dict) else None
                if not lib:
                    print('⚠️  %-22s 取不到资料库，跳过' % name[:22])
                    reason = '无 libraryFolderId'
                else:
                    cls_hit = None
                    P = '/student-course/study/student/resource/queryTree'
                    for cc in classes:
                        d = api_post(ck, P, {'courseId': cid, 'libraryFolderId': lib,
                                             'classId': cc['classId'], 'term': TERM})
                        if d.get('data'):
                            cls_hit = cc['classId']
                            break
                    if not cls_hit:
                        if ct == 'shareCourse':
                            print('⏭️  %-22s 共享课（智慧树新接口，刷课暂不支持）' % name[:22])
                            reason = '共享课需单独支持'
                        else:
                            print('⚠️  %-22s 未开放或无节点，跳过' % name[:22])
                            reason = '无章节节点'
                    else:
                        leafs = flatten(get_tree(ck, cid, lib, cls_hit))
                        unfin = [x for x in leafs if x['isFinished'] is not True]
                        if not unfin:
                            print('✅ %-22s %d/%d 已完成' % (name[:22], len(leafs), len(leafs)))
                            ok = True
                        else:
                            vids = [x for x in unfin if (x.get('duration') or 0) > 0]
                            docs = [x for x in unfin if not (x.get('duration') or 0) > 0]
                            print('▶️  %-22s 未完成 %d/%d（视频 %d / 文档 %d）'
                                  % (name[:22], len(unfin), len(leafs), len(vids), len(docs)))
                            for x in docs[:5]:
                                print('      📄 %s' % str(x['title'])[:40])
                            left = push_resources(ck, cid, lib, cls_hit, video_limit=video_limit)
                            if left == 0:
                                ok = True
                            else:
                                reason = '仍有 %d 个未完成' % left
        except Exception as e:
            reason = '异常: %s' % str(e)[:50]
        return name, buf.getvalue(), ok, reason

    workers = min(4, max(1, len(courses)))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(run_one_course, c) for c in courses]
        for f in as_completed(futures):
            name, text, ok, reason = f.result()
            print(text, end='' if text.endswith('\n') else '\n')
            if ok:
                ok_list.append((name, None, None, None))
            else:
                skip_list.append((name, reason or '未完成'))

    print('=' * 80)
    print('完成 %d 门 / 跳过 %d 门' % (len(ok_list), len(skip_list)))
    if skip_list:
        print('\n跳过明细：')
        for n, r in skip_list:
            print('  - %-22s %s' % (n[:22], r))
    return True

    for c in courses:
        name = c.get('courseName') or '?'
        cid = c.get('courseId')
        ct = c.get('courseType') or '?'
        lib = api_get(ck, '/teacher-course/library/course/findStudyLibraryByCourseId',
                      {'courseId': cid, 'term': TERM})
        lib = lib.get('data') if isinstance(lib, dict) else None
        if not lib:
            print('⚠️  %-22s 取不到资料库，跳过' % name[:22])
            skip_list.append((name, '无 libraryFolderId'))
            continue
        cls_hit = None
        P = '/student-course/study/student/resource/queryTree'
        for cc in classes:
            d = api_post(ck, P, {'courseId': cid, 'libraryFolderId': lib,
                                 'classId': cc['classId'], 'term': TERM})
            if d.get('data'):
                cls_hit = cc['classId']
                break
        if not cls_hit:
            if ct == 'shareCourse':
                print('⏭️  %-22s 共享课（智慧树新接口，刷课暂不支持）' % name[:22])
                skip_list.append((name, '共享课需单独支持'))
            else:
                print('⚠️  %-22s 未开放或无节点，跳过' % name[:22])
                skip_list.append((name, '无章节节点'))
            continue

        leafs = flatten(get_tree(ck, cid, lib, cls_hit))
        unfin = [x for x in leafs if x['isFinished'] is not True]
        if not unfin:
            print('✅ %-22s %d/%d 已完成' % (name[:22], len(leafs), len(leafs)))
            continue
        # 区分视频（有时长）和非视频（文档/课件，duration=0）
        vids = [x for x in unfin if (x.get('duration') or 0) > 0]
        docs = [x for x in unfin if not (x.get('duration') or 0) > 0]
        print('▶️  %-22s 未完成 %d/%d（视频 %d / 文档 %d）'
              % (name[:22], len(unfin), len(leafs), len(vids), len(docs)))
        if docs:
            for x in docs[:5]:
                print('      📄 %s' % str(x['title'])[:40])
        if dry:
            print('     [预览] 待刷 视频 %d / 文档 %d' % (len(vids), len(docs)))
            ok_list.append((name, cid, lib, cls_hit))
            continue
        left = push_resources(ck, cid, lib, cls_hit, video_limit=video_limit)
        if left == 0:
            ok_list.append((name, cid, lib, cls_hit))
        else:
            skip_list.append((name, '仍有 %d 个未完成' % left))

    print('=' * 80)
    print('完成 %d 门 / 跳过 %d 门' % (len(ok_list), len(skip_list)))
    if skip_list:
        print('\n跳过明细：')
        for n, r in skip_list:
            print('  - %-22s %s' % (n[:22], r))
    # 有课程被跳过（共享课不支持/未开放）不算命令失败，跳过明细看输出
    return True


# ---------------- 作业模块 ----------------

HW_BASE = 'https://cloudapi.polymas.com'


def hw_post(cookie, path, body, timeout=25):
    r = _retry_request(
        lambda: _session(cookie).post(HW_BASE + path, headers=hdrs(cookie), json=body, timeout=timeout)
    )
    try:
        return r.json()
    except Exception:
        return {'code': 'NONJSON', 'text': r.text[:300]}


def _is_server_error(code, msg=''):
    """服务端临时故障 / 非 JSON 响应（5xx、429、HTML 503 等）——不是 cookie 问题"""
    s = str(code)
    m = str(msg)
    return (s == 'NONJSON' or s.startswith('5') or s in ('500', '502', '503', '504', '429')
            or 'Service Temporarily Unavailable' in m or 'Bad Gateway' in m
            or 'Gateway Time-out' in m or '<html' in m.lower())


def hw_todo_list(cookie, page=1, size=100):
    """待办作业列表

    返回 (list, total, err)：
      - 正常：list 为列表（可能为空）、err 为空串
      - cookie 失效：list=None、err='code=401 ...'（提示重新登录）
      - 平台临时故障 / 非 JSON：list=None、err='服务端异常: ...'（提示稍后重试，别重登）
    调用方必须区分 None（失败）与 []（确实没有待办），否则 401 会被误判成序号越界。
    """
    try:
        j = hike_get(cookie, '/student-course/stu/todo/findNoFinishTaskTotal',
                     {'keyword': '', 'type': '', 'pageNum': page, 'pageSize': size})
    except Exception as e:
        return None, 0, '请求异常: %s' % str(e)[:60]
    code = j.get('code')
    if str(code) != '200':
        msg = str(j.get('msg') or j.get('message') or j.get('text') or '')[:80]
        if _is_server_error(code, msg):
            return None, 0, '服务端异常: code=%s %s' % (code, msg)
        return None, 0, 'code=%s %s' % (code, msg)
    d = j.get('data') or {}
    return (d.get('list') or []), (d.get('totalCount') or 0), ''


def _todo_login_error(err='', account_label=None):
    """统一打印「拿不到待办列表」的提示

    区分三种情况，避免把平台故障/网络异常误导成"cookie 过期，去重新登录"：
      - 请求异常：网络问题 → 检查网络后重试
      - 服务端异常：5xx / HTML 非 JSON → 平台临时故障，稍后重试，别重登
      - 其它：登录失效（401 等）→ 重新获取 cookie
    """
    s = str(err or '')
    if s.startswith('请求异常'):
        print('❌ 请求失败（网络异常），无法拉取待办列表。')
        print('   服务端返回: %s' % s)
        print('   请检查网络后重试；不要急于重新登录或重新导入 cookie。')
        return
    if s.startswith('服务端异常'):
        print('❌ 平台暂时不可用（服务端错误 / 非预期响应），不是 cookie 问题。')
        print('   服务端返回: %s' % s)
        print('   请稍等几十秒后重试；不要重复登录或重新导入 cookie。')
        return
    print('❌ 登录已失效（cookie 已过期或无效），无法拉取待办列表。')
    if s:
        print('   服务端返回: %s' % s)
    print('   请重新获取 cookie 后再试：')
    print('   · 手机（Via）：登录后执行  python3 hike.py sync')
    print('   · 电脑：python3 hike.py login %s' % (account_label or '<账号>'))
    print('   · 也可手动复制 Cookie：python3 hike.py import <账号或标签> --from-file <文件>')


def hike_get(cookie, path, params, timeout=25, retries=3):
    r = _retry_request(
        lambda: requests.get(HW_BASE + path, headers=hdrs(cookie), params=params, timeout=timeout,
                             verify=False, proxies={'http': None, 'https': None}),
        attempts=retries,
    )
    try:
        return r.json()
    except Exception:
        return {'code': 'NONJSON', 'text': r.text[:300]}


def hw_detail(cookie, course, homework, term=None):
    """作业元信息"""
    j = hw_post(cookie, '/student-homework/homeworkStudent/getStudentHomeworkDetail',
                {'term': term or TERM, 'courseId': course,
                 'homeworkId': homework, 'groupId': ''})
    return j.get('data') or {}


def hw_paper(cookie, course, homework, paper=None, exam=None, term=None):
    """取试卷全部题目"""
    j = hw_post(cookie, '/student-homework/homeworkStudentExam/queryExamInfo',
                {'term': term or TERM, 'courseId': course, 'homeworkId': homework,
                 'examId': exam or '', 'paperId': paper or '', 'groupId': ''})
    return j.get('data') or {}

def hw_save_answer(cookie, course, homework, student_id, question_id,
                   option_ids, paper=None, exam=None, term=None, child=None):
    """保存单题答案。

    普通题：questionId + result(optionId 列表)。
    阅读理解等大题：questionId 传父题，result 留空，child 传
    [{'questionId': 子题id, 'result': [optionId...], 'fileList': [], 'child': []}]。
    """
    body = {
        'homeworkId': homework,
        'studentId': student_id,
        'paperId': paper or '',
        'examId': exam or '',
        'questionId': question_id,
        'result': option_ids,
        'fileList': [],
        'child': child or [],
        'courseId': course,
        'term': term or TERM,
    }
    return hw_post(cookie, '/student-homework/homeworkStudentExam/saveAnswer', body)


def hw_exam_init(cookie, course, homework, student_id, paper=None, exam=None, term=None):
    """建立作答会话（必须先调，否则答案不落库）"""
    body = {
        'homeworkId': homework,
        'studentId': student_id,
        'paperId': paper or '',
        'examId': exam or '',
        'courseId': course,
        'term': term or TERM,
    }
    return hw_post(cookie, '/student-homework/homeworkStudentExam/examInit', body)


def hw_std_answers(cookie, course, exam_id, term=None):
    """取标准答案（isNeedAnswer=true 时服务端返回每题 isCorrect 标记）
    返回 {questionId: ['A','C']}"""
    body = {
        'ids': [exam_id],
        'isNeedAnswer': True,
        'isNeedAnswerAnalysis': True,
        'courseId': course,
        'term': term or TERM,
    }
    j = hw_post(cookie, '/question-base-platform/paperSolidification/findSolidifyList', body)
    data = j.get('data') or []
    out = {}
    for item in data:
        for g in ((item.get('paperContent') or {}).get('groupList') or []):
            for q, _parent in _paper_questions(g.get('questList')):
                letters = [o.get('orderNo') for o in (q.get('optionList') or []) if o.get('isCorrect')]
                if letters:
                    out[q.get('questionId')] = letters
    return out


def hw_std_answers_full(cookie, course, exam_id, term=None):
    """读取选择/判断/填空客观题标准答案。

    返回列表：
      {"questionId":..., "typeId":1/2/14/3, "type":"单选题", "answer":"AC"}
      {"questionId":..., "typeId":3, "type":"填空客观题", "result":["文本1",...]}
    """
    body = {
        'ids': [exam_id],
        'isNeedAnswer': True,
        'isNeedAnswerAnalysis': True,
        'courseId': course,
        'term': term or TERM,
    }
    j = hw_post(cookie, '/question-base-platform/paperSolidification/findSolidifyList', body)
    data = j.get('data') or []
    out = []
    for item in data:
        for g in ((item.get('paperContent') or {}).get('groupList') or []):
            for q, _parent in _paper_questions(g.get('questList')):
                correct = [o for o in (q.get('optionList') or []) if o.get('isCorrect')]
                if not correct:
                    continue
                try:
                    qt = int(q.get('questionTypeId'))
                except Exception:
                    qt = q.get('questionTypeId')
                qid = q.get('questionId')
                qname = q.get('questionTypeName') or ''
                if qt == 3:
                    def blank_no(o):
                        m = _re.search(r'\d+', str(o.get('orderNo') or ''))
                        return int(m.group(0)) if m else 9999
                    correct = sorted(correct, key=blank_no)
                    texts = []
                    for o in correct:
                        txt = _norm_opt(o.get('content') or '')
                        if txt:
                            texts.append(txt)
                    if not texts:
                        continue
                    out.append({
                        'questionId': qid,
                        'typeId': qt,
                        'type': qname or '填空客观题',
                        'result': texts,
                    })
                else:
                    letters = []
                    for o in correct:
                        lt = str(o.get('orderNo') or '').strip()
                        if lt:
                            letters.append(lt)
                    if not letters:
                        continue
                    out.append({
                        'questionId': qid,
                        'typeId': qt,
                        'type': qname or '选择题',
                        'answer': ''.join(sorted(letters)),
                    })
    return out


def hw_apply_redo(cookie, course, homework, class_id, term=None):
    """申请重做 —— 只需 homeworkId + courseId + classId + term"""
    body = {
        'homeworkId': homework,
        'courseId': course,
        'classId': class_id,
        'term': term or TERM,
    }
    return hw_post(cookie, '/student-homework/homeworkStudentRedo/apply/redo', body)


def hw_submit(cookie, course, homework, class_id, term=None):
    """提交作业 —— 只需 homeworkId + classId + courseId + term"""
    body = {
        'homeworkId': homework,
        'classId': class_id,
        'courseId': course,
        'term': term or TERM,
    }
    return hw_post(cookie, '/student-homework/homeworkReview/submitHomework', body)


def hw_my_answers(cookie, course, homework, student_id, paper=None, exam=None, term=None):
    """查询已保存答案（必须带 studentId，否则恒返回空）"""
    body = {
        'homeworkId': homework,
        'studentId': student_id,
        'paperId': paper or '',
        'examId': exam or '',
        'courseId': course,
        'term': term or TERM,
    }
    return hw_post(cookie, '/student-homework/homeworkStudentExam/examAnswersQuery', body)



# ---------------- 作业命令 ----------------

def cmd_tasks(account):
    """列出待办作业"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return
    info = allc[label]
    lst, total, err = hw_todo_list(info['cookie'])
    if lst is None:
        _todo_login_error(err, info.get('name') or label)
        return None
    _cache_todo(info, lst)
    # 落盘快照：记录「序号 → 作业」，供后续 submit 等命令跨进程核对
    _seq_save_snapshot(info, lst)
    JSON_DATA.update({
        'account': info.get('name') or label,
        'total': total if total else len(lst),
        'tasks': [{
            'seq': i,
            'homeworkId': it.get('activityTaskId'),
            'courseId': it.get('courseId'),
            'courseName': it.get('courseName'),
            'title': it.get('title'),
            'startTime': it.get('startTime'),
            'endTime': it.get('endTime'),
        } for i, it in enumerate(lst, 1)],
    })

    print('%s — 待完成作业 %d 条' % (info.get('name') or label, total))
    print('')
    print('%-3s %-14s %-22s %-14s %s' % ('#', '课程', '作业名', '截止时间', 'homeworkId'))
    print('-' * 100)
    for i, it in enumerate(lst, 1):
        cn = (it.get('courseName') or '')[:13]
        ti = (it.get('title') or '')[:21]
        et = (it.get('endTime') or '无')[:13]
        print('%-3d %-14s %-22s %-14s %s' % (i, cn, ti, et, it.get('activityTaskId')))
    return lst


def cmd_task(account, idx_or_id, show_all=False):
    """查看作业题目"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    lst, _, err = hw_todo_list(info['cookie'])
    if lst is None:
        _todo_login_error(err, info.get('name') or label)
        return False
    _cache_todo(info, lst)
    _seq_save_snapshot(info, lst)

    target = None
    if str(idx_or_id).isdigit() and int(idx_or_id) <= len(lst):
        target = lst[int(idx_or_id) - 1]
    else:
        for it in lst:
            if it.get('activityTaskId') == idx_or_id:
                target = it
                break
    if not target:
        print('找不到该作业')
        return False
    if not target.get('activityTaskId'):
        _print_hw_not_open(target)
        return False

    course = target.get('courseId')
    hw = target.get('activityTaskId')
    print('作业: %s / %s' % (target.get('courseName'), target.get('title')))
    print('截止: %s   homeworkId=%s' % (target.get('endTime'), hw))
    print('')

    d = hw_detail(info['cookie'], course, hw)
    sq = d.get('selectQuestionVO') or {}
    stat = sq.get('examQuestionTypeStatistics') or {}
    print('状态: %s   满分: %s   题数: %s   题型数: %s' % (
        d.get('status'), d.get('score'), stat.get('questionNum'), stat.get('typeNum')))
    print('')
    JSON_DATA.update({
        'account': info.get('name') or label,
        'seqOrId': str(idx_or_id),
        'courseName': target.get('courseName'),
        'title': target.get('title'),
        'homeworkId': hw,
        'deadline': target.get('endTime'),
        'status': d.get('status'),
        'fullScore': d.get('score'),
        'questionNum': stat.get('questionNum'),
        'typeNum': stat.get('typeNum'),
    })

    paper = hw_paper(info['cookie'], course, hw, sq.get('paperId'), sq.get('examId'))
    groups = (paper.get('paperContent') or {}).get('groupList') or []
    total_q = 0
    for g in groups:
        qs = g.get('questList') or []
        total_q += len(qs)
        print('【%s】%s 题，共 %s 分' % (g.get('title'), len(qs), g.get('score')))
        for q in (qs if show_all else qs[:3]):
            print('  %s. (%s分) %s' % (q.get('orderNo'), q.get('score'),
                                       (q.get('content') or '')[:70]))
            for op in (q.get('optionList') or []):
                print('      %s. %s' % (op.get('orderNo'), (op.get('content') or '')[:60]))
        if not show_all and len(qs) > 3:
            print('  ... 还有 %d 题（用 --all 显示全部）' % (len(qs) - 3))
        print('')
    print('合计 %d 题' % total_q)
    return True


def _resolve_hw(info, idx_or_id, course_default=None):
    """把序号或 homeworkId 解析成 (courseId, homeworkId, 待办项)

    ⚠️ 序号 = 「当前待办列表里的第 N 条」，不是固定编号。
       任何一份作业被交卷后，后面的序号全部前移。
       因此序号分支**必须拉最新列表**，并且和落盘快照比对 activityTaskId。

    校验规则（序号分支）：
      1. 先拉最新待办列表（不省这次请求，安全优先）
      2. 读 data/seq_map_<账号>.json 里「tasks 时第 N 条」的记录
      3. 两者 activityTaskId 相同 → 放行
         不同 / 快照缺失 / 快照过期 → 中止，不返回任何作业
      4. activityTaskId 为空（共享课未开放）时改用作业名完全相等比对兜底

    返回 (courseId, homeworkId, 待办项)：
      - 校验失败：(None, None, None)，失败原因已在函数内打印；
      - 解析成功但作业未开放：(courseId, None, 待办项)，
        调用方可用 _hw_not_open(todo) 区分并提示「尚未开放」。
    """
    s = str(idx_or_id)

    # ---------- 序号 ----------
    if s.isdigit() and len(s) <= 3:
        n = int(s)

        # 安全判定必须用最新的列表，缓存只能用于显示/加速
        lst, _, err = hw_todo_list(info['cookie'])
        if lst is None:
            _todo_login_error(err, info.get('name'))
            return None, None, None
        _cache_todo(info, lst)

        if not (1 <= n <= len(lst)):
            print('❌ 待办列表里没有第 %d 条（当前共 %d 条）' % (n, len(lst)))
            print('   用 python3 hike.py tasks <账号> 查看最新序号。')
            return None, None, None

        cur = lst[n - 1]
        cur_hw = cur.get('activityTaskId')
        cur_title = _hw_title(cur)

        # 与快照比对（跨进程有效）
        snap, why = _seq_get(info, n)
        if snap is None:
            print('❌ 没有可用的序号快照（%s），无法确认第 %d 条是不是你要的作业。' % (why, n))
            print('   当前第 %d 条是「%s」。' % (n, cur_title))
            print('   请先执行 python3 hike.py tasks <账号> 建立快照，'
                  '或直接传 homeworkId。')
            return None, None, None

        snap_hw = snap.get('hw')
        snap_title = snap.get('title') or ''
        if snap_hw != cur_hw:
            print('❌ 序号已错位：tasks 时第 %d 条是「%s」，现在第 %d 条是「%s」。'
                  % (n, snap_title, n, cur_title))
            print('   已中止，未提交任何答案。请重新 tasks 拿最新序号，或直接传 homeworkId。')
            return None, None, None
        # activityTaskId 为空（如共享课未开放）时，ID 比对会假通过，
        # 必须再比一次作业名兜底
        if not cur_hw and snap_title != cur_title:
            print('❌ 序号已错位：tasks 时第 %d 条是「%s」，现在第 %d 条是「%s」。'
                  % (n, snap_title, n, cur_title))
            print('   （该作业无 activityTaskId，改用作业名比对）')
            return None, None, None

        return cur.get('courseId'), cur_hw, cur

    # ---------- homeworkId ----------
    # 先用已知映射（零请求）
    if idx_or_id in KNOWN_HW_COURSE:
        return KNOWN_HW_COURSE[idx_or_id], idx_or_id, None

    # 再用待办缓存（若有；仅按 homeworkId 查找，不参与序号安全判定）
    c = _TODO_CACHE.get(_todo_key(info))
    if c:
        for it in c:
            if it.get('activityTaskId') == idx_or_id:
                return it.get('courseId'), it.get('activityTaskId'), it

    # 没有内置课程映射时，动态遍历课程作业反查 courseId。
    if course_default is None:
        try:
            rows, _err = _hw_all_activities(info['cookie'])
            if rows:
                for r in rows:
                    if str(r.get('homeworkId') or '') == str(idx_or_id):
                        return r.get('courseId'), idx_or_id, None
        except Exception:
            pass
    # 兜底：默认课程（可能为空，由上层提示）
    return course_default, idx_or_id, None


def cmd_answers(account, idx_or_id, out_file=None):
    """导出平台标准答案（选择/判断/填空客观题）"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return
    info = allc[label]
    course, hw, todo = _resolve_hw(info, idx_or_id)
    if not hw:
        if _hw_not_open(todo):
            _print_hw_not_open(todo)
        else:
            print('找不到该作业')
        return
    d = hw_detail(info['cookie'], course, hw)
    sq = d.get('selectQuestionVO') or {}
    print('作业: %s' % d.get('homeworkName'))
    print('学生: %s  状态: %s' % (d.get('stuName'), d.get('status')))
    details = hw_std_answers_full(info['cookie'], course, sq.get('examId'))
    total = (sq.get('examQuestionTypeStatistics') or {}).get('questionNum') or 0
    print('标准答案: %d / %d 题' % (len(details), total))
    if not details:
        print('❌ 未取到标准答案（可能需要先提交过该作业）')
        return
    if out_file:
        with open(out_file, 'w', encoding='utf-8') as fh:
            json.dump(details, fh, ensure_ascii=False, indent=1)
        print('已写入 %s' % out_file)
    else:
        for x in details:
            if 'result' in x:
                print('  %s  [填空] %s' % (x['questionId'], ' | '.join(x['result'])))
            else:
                print('  %s  %s' % (x['questionId'], x['answer']))
    JSON_DATA['courseName'] = d.get('courseName') or ''
    JSON_DATA['homeworkId'] = hw
    JSON_DATA['questions'] = details
    return details


def cmd_stdanswers(account, course_name, task_title='', out_file=None, submit=False):
    """按课程名/作业名导出标准答案：选择题 answer，填空题 result。"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    courses, cerr = hw_my_courses(info['cookie'])
    if courses is None:
        _todo_login_error(cerr, info.get('name') or label)
        return False

    def cname(c):
        return (c.get('courseName') or '').strip()

    course_name = (course_name or '').strip()
    task_title = (task_title or '').strip()
    exact = [c for c in courses if cname(c) == course_name]
    cands = exact or [c for c in courses if course_name and course_name in cname(c)]
    if not cands:
        print('找不到课程: %s' % course_name)
        print('可选: %s' % ('、'.join(sorted({cname(c) for c in courses if cname(c)})) or '无'))
        return False
    if len(cands) > 1:
        print('课程名匹配到多门课，请写精确: %s' % '、'.join(cname(c) for c in cands))
        return False
    c = cands[0]
    terms = c.get('terms') or [
        t.get('termId') for t in (c.get('termList') or []) if t.get('termId')
    ]
    if not terms:
        print('课程缺少学期: %s' % cname(c))
        return False
    acts, aerr = hw_activity_tasks(info['cookie'], c.get('courseId'), terms[0])
    if acts is None:
        _todo_login_error(aerr, info.get('name') or label)
        return False
    homework = [a for a in acts if a.get('type') == 5 and a.get('activityTaskId')]
    if not homework:
        homework = [a for a in acts if a.get('activityTaskId')]

    def tname(a):
        return (a.get('title') or a.get('content') or '').strip()

    if task_title:
        hit = [a for a in homework if tname(a) == task_title] or [
            a for a in homework if task_title in tname(a)
        ]
    else:
        hit = homework
    if not hit:
        print('找不到作业: %s' % task_title)
        print('可选: %s' % ('、'.join(tname(a) for a in homework) or '无'))
        return False
    if len(hit) > 1:
        print('课程下有多份作业，请把作业名写精确: %s'
              % '、'.join('%s(%s)' % (tname(a), a.get('status') or '') for a in hit))
        return False
    a = hit[0]
    hw = str(a.get('activityTaskId'))
    KNOWN_HW_COURSE[hw] = c.get('courseId')
    d = hw_detail(info['cookie'], c.get('courseId'), hw)
    sq = d.get('selectQuestionVO') or {}
    details = hw_std_answers_full(
        info['cookie'], c.get('courseId'), sq.get('examId'), term=terms[0])
    print('课程: %s   作业: %s   状态: %s   homeworkId=%s'
          % (cname(c), tname(a), d.get('status') or a.get('status') or '', hw))
    if not details:
        print('❌ 未取到标准答案（可能需要先提交过该作业）')
        return False
    print('标准答案: %d 题' % len(details))
    for x in details:
        if 'result' in x:
            print('  %s  [填空] %s' % (x['questionId'], ' | '.join(x['result'])))
        else:
            print('  %s  %s' % (x['questionId'], x['answer']))
    if out_file:
        with open(out_file, 'w', encoding='utf-8') as fh:
            json.dump(details, fh, ensure_ascii=False, indent=1)
        print('已写入 %s' % out_file)
    JSON_DATA['courseName'] = cname(c)
    JSON_DATA['title'] = tname(a)
    JSON_DATA['homeworkId'] = hw
    JSON_DATA['questions'] = details

    if submit:
        status = d.get('status') or ''
        if status != 'draft':
            print('❌ 当前状态为 %s，不是 draft；先申请重做并等作业解锁，不能直接替换交卷' % status)
            return False
        flat = []
        for x in details:
            item = {'questionId': x['questionId']}
            if 'result' in x:
                item['result'] = x['result']
            else:
                item['answer'] = x['answer']
            flat.append(item)
        fd, tmp = tempfile.mkstemp(prefix='stdreplace_', suffix='.json', dir=BASE_DATA)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as fh:
                json.dump({'answers': flat}, fh, ensure_ascii=False)
            print('')
            print('一次性覆盖全部 %d 题标准答案，然后逐题核验并交卷...' % len(flat))
            return cmd_submit(account, hw, tmp)
        finally:
            try:
                os.remove(tmp)
            except Exception:
                pass
    return True


def cmd_stdreplace(account, course_name, task_title=''):
    """取整份标准答案 -> 逐题覆盖 -> 核验 -> 交卷。要求作业已解锁为 draft。"""
    return cmd_stdanswers(account, course_name, task_title, None, submit=True)


def cmd_redo(account, idx_or_id):
    """申请重做

    注意：接口返回 data=true 只代表「申请已提交」，老师批准前作业仍锁定。
    未获批时作业状态不会变回 draft，后续 submit 会返回 700007。
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    course, hw, todo = _resolve_hw(info, idx_or_id)
    if not hw:
        if _hw_not_open(todo):
            _print_hw_not_open(todo)
        else:
            print('找不到该作业')
        return False
    d = hw_detail(info['cookie'], course, hw)
    print('作业: %s   当前状态: %s   得分: %s' % (d.get('homeworkName'), d.get('status'), d.get('absScore')))
    r = hw_apply_redo(info['cookie'], course, hw, d.get('classId'))
    print('申请重做 -> code=%s data=%s msg=%s' % (r.get('code'), r.get('data'), str(r.get('msg'))[:40]))
    d2 = hw_detail(info['cookie'], course, hw)
    st = d2.get('status')
    print('之后状态: %s   redoStatus: %s' % (st, d2.get('redoStatus')))
    if r.get('code') == 200 and r.get('data') is True:
        if st == 'draft':
            print('✅ 作业已解锁（状态回到 draft），可以重新作答')
            return True
        print('')
        print('⏳ 申请已提交，但作业仍处于 %s 状态。' % st)
        print('   通常需要老师在平台上批准，作业才会解锁为 draft。')
        print('   批准前不要重复 submit（会返回 700007），过段时间再查状态。')
        return False
    print('❌ 申请失败，code=%s' % r.get('code'))
    return False


def _one_score(info, course, hw, name=''):
    d = hw_detail(info['cookie'], course, hw)
    vo = d.get('itemScoreVOList') or []
    s = d.get('absScore')
    tot = vo[0].get('totalScore') if vo else None
    if vo and vo[0].get('itemQuestionCount') is not None and vo[0].get('totalQuestionCount'):
        detail = '已答 %s/%s' % (vo[0].get('itemQuestionCount'), vo[0].get('totalQuestionCount'))
    elif s is not None:
        detail = '已判分'
    else:
        detail = '无判分'
    return {'name': name or d.get('homeworkName'), 'course': course, 'hw': hw,
            'status': d.get('status'), 'score': s, 'full': tot, 'detail': detail}


def hw_activity_tasks(cookie, course_id, term):
    """课程主页同款 activityTask/list：返回该课程全部作业（含 reviewed）。

    返回 (list, err)：list 为 None 表示请求失败（如 401 登录失效），
    与「课程确实没有作业」的空列表 [] 区分开，避免静默失败被当成没作业。
    """
    j = api_post(cookie, '/student-course/activityTask/list',
                 {'courseId': str(course_id), 'term': int(term),
                  'pageNum': 1, 'pageSize': 200})
    if str((j or {}).get('code')) != '200':
        return None, 'code=%s %s' % ((j or {}).get('code'), (j or {}).get('msg'))
    return ((j.get('data') or {}).get('activityTaskList')) or [], None


def _course_activity_rows(cookie, c, keyword=None):
    name = c.get('courseName') or ''
    if keyword and keyword not in name:
        return [], []
    terms = c.get('terms') or [
        t.get('termId') for t in (c.get('termList') or []) if t.get('termId')
    ]
    if not terms:
        terms = [TERM]
    acts, aerr = hw_activity_tasks(cookie, c.get('courseId'), terms[0])
    if acts is None:
        return [], ['%s: %s' % (name, aerr)]
    rows = []
    for a in acts:
        if str(a.get('type')) == '7':
            rows.append({
                'courseName': name,
                'courseId': c.get('courseId'),
                'term': terms[0],
                'title': a.get('title') or a.get('content') or '',
                'homeworkId': None,
                'topicId': a.get('topicId'),
                'status': '讨论',
                'type': 7,
                'isCompleted': bool(a.get('isCompleted')),
                'isUserReplied': a.get('isUserReplied'),
                'score': None,
                'totalScore': None,
                'endTime': a.get('endTime'),
            })
            continue
        if not a.get('activityTaskId'):
            continue
        rows.append({
            'courseName': name,
            'courseId': c.get('courseId'),
            'term': terms[0],
            'title': a.get('title') or a.get('content') or '',
            'homeworkId': a.get('activityTaskId'),
            'status': a.get('status') or '',
            'type': a.get('type'),
            'isCompleted': bool(a.get('isCompleted')),
            'score': a.get('score'),
            'totalScore': a.get('totalScore'),
            'endTime': a.get('endTime'),
        })
    return rows, []


def _hw_all_activities(cookie, keyword=None):
    """并行遍历 AI 课，收集 activityTask/list 的全部作业（含已交）。"""
    courses, cerr = hw_my_courses(cookie)
    if courses is None:
        return None, cerr or '拉取课程列表失败（cookie 可能已失效）'
    targets = [c for c in courses if c.get('courseType') != 'shareCourse']
    rows = []
    errs = []
    if targets:
        workers = min(4, len(targets))
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(_course_activity_rows, cookie, c, keyword) for c in targets]
            for f in as_completed(futs):
                try:
                    r, e = f.result()
                except Exception as exc:
                    errs.append(str(exc))
                    continue
                rows.extend(r)
                errs.extend(e)
    # type=7 讨论题的活动列表状态可能滞后；并行查详情校正。
    topics = [r for r in rows if str(r.get('type')) == '7' and r.get('topicId')]
    if topics:
        def fix_topic(r):
            try:
                d = get_topic_detail(cookie, r.get('courseId'), r.get('topicId'), r.get('term'))
                detail = (d or {}).get('data') or {}
                r['isUserReplied'] = bool(detail.get('isUserReplied'))
            except Exception:
                pass
            return r
        with ThreadPoolExecutor(max_workers=min(4, len(topics))) as ex:
            list(ex.map(fix_topic, topics))
    return rows, ('；'.join(errs) if errs else None)


REPLY_BASE = "https://cloudapi.polymas.com/reply-discussion"


def get_topic_detail(cookie, course_id, topic_id, term):
    return api_get(cookie, "/reply-discussion/api/topic/getTopicDetail",
                   {"courseId": str(course_id), "topicId": str(topic_id),
                    "term": int(term)})


def get_topic_replies(cookie, course_id, topic_id, term, page=1, size=20):
    return api_post(cookie, "/reply-discussion/api/reply/getRootReplyList", {
        "courseId": str(course_id), "topicId": str(topic_id),
        "term": int(term), "pageNum": int(page), "pageSize": int(size),
    })


def reply_topic(cookie, course_id, topic_id, term, content):
    return api_post(cookie, "/reply-discussion/api/reply/reply", {
        "topicId": str(topic_id), "courseId": str(course_id),
        "term": int(term), "content": str(content),
        "fileIds": [], "userRole": 0,
    })


def delete_topic_reply(cookie, topic_id, reply_id):
    return api_post(cookie, "/reply-discussion/api/reply/deleteReply", {
        "topicId": str(topic_id), "replyId": str(reply_id),
    })


def _course_and_term(cookie, course_name):
    courses, err = hw_my_courses(cookie)
    if courses is None:
        return None, None, None, err or "课程列表读取失败"
    name = (course_name or "").strip()
    exact = [c for c in courses if (c.get("courseName") or "").strip() == name]
    cands = exact or [c for c in courses if name and name in (c.get("courseName") or "")]
    if not cands:
        names = "、".join((c.get("courseName") or "") for c in courses)
        return None, None, None, "找不到课程「%s」；可选：%s" % (name, names)
    if len(cands) > 1:
        return None, None, None, "课程名匹配到多门，请写精确"
    c = cands[0]
    terms = c.get("terms") or [t.get("termId") for t in (c.get("termList") or [])
                               if t.get("termId")]
    if not terms:
        return None, None, None, "课程缺少学期"
    return c.get("courseId"), terms[0], c.get("courseName"), None


def cmd_topics(account, keyword=None):
    """列出主修课里的问答讨论题（type=7）。"""
    label, allc = find_account(account)
    if not label:
        print("账号不存在: %s" % account)
        return False
    info = allc[label]
    rows, herr = _hw_all_activities(info["cookie"], keyword=keyword)
    if rows is None:
        _todo_login_error(herr, info.get("name") or label)
        return False
    rows = [r for r in rows if str(r.get("type")) == "7"]
    print("%s — 讨论题（%d 条）" % (info.get("name") or label, len(rows)))
    print("-" * 100)
    print("%-22s %-8s %-20s %s" % ("课程", "状态", "topicId", "题目"))
    for r in rows:
        print("%-22s %-8s %-20s %s" % (
            str(r.get("courseName"))[:22], str(r.get("status"))[:8],
            str(r.get("topicId"))[:20], str(r.get("title"))[:48].replace("\n", " ")))
    JSON_DATA["account"] = info.get("name") or label
    JSON_DATA["total"] = len(rows)
    JSON_DATA["tasks"] = rows
    return True


def find_my_topic_reply(cookie, course_id, topic_id, term, user_nid):
    """在讨论回复里找当前账号自己的回复。"""
    if not user_nid:
        return None
    page = 1
    while page <= 20:
        r = get_topic_replies(cookie, course_id, topic_id, term, page, 100)
        data = r.get("data") or {}
        items = data.get("list") or []
        for x in items:
            if str(x.get("userNid") or "") == str(user_nid):
                return {
                    "replyId": x.get("replyId") or "",
                    "content": x.get("content") or "",
                    "createTime": x.get("createTime") or "",
                }
        total_page = data.get("totalPage")
        try:
            total_page = int(total_page or 0)
        except Exception:
            total_page = 0
        if total_page and page >= total_page:
            break
        if not items:
            break
        page += 1
    return None


def cmd_topic(account, course_name, topic_id, page=1, size=10):
    label, allc = find_account(account)
    if not label:
        print("账号不存在: %s" % account)
        return False
    info = allc[label]
    cid, term, cname, err = _course_and_term(info["cookie"], course_name)
    if err:
        print("❌ " + err)
        return False
    d = get_topic_detail(info["cookie"], cid, topic_id, term)
    if str(d.get("code")) != "200":
        print("❌ 详情读取失败: %s" % d)
        return False
    detail = d.get("data") or {}
    print("课程: %s" % cname)
    print("题目: %s" % (detail.get("content") or ""))
    print("发布: %s  回复数: %s  是否已回复: %s" % (
        detail.get("createUserName") or "", detail.get("replyCount") or 0,
        detail.get("isUserReplied")))
    r = get_topic_replies(info["cookie"], cid, topic_id, term, page, size)
    data = r.get("data") or {}
    print("\n回复列表（共 %s 条，第 %s 页）" % (data.get("totalCount", 0), page))
    for i, x in enumerate(data.get("list") or [], 1):
        print("\n--- %d. %s (%s) ---" % (
            i, x.get("userName") or "", x.get("createTime") or ""))
        print((x.get("content") or "")[:1000])
    JSON_DATA.update({"courseName": cname, "topicId": topic_id,
                      "detail": detail, "replies": data})
    return True


def cmd_topic_reply(account, course_name, topic_id, content, dry=False, force=False):
    label, allc = find_account(account)
    if not label:
        print("账号不存在: %s" % account)
        return False
    info = allc[label]
    cid, term, cname, err = _course_and_term(info["cookie"], course_name)
    if err:
        print("❌ " + err)
        return False
    content = (content or "").strip()
    if not content:
        print("❌ 回复内容为空")
        return False
    # 脚本级防重复：先查平台 isUserReplied，再查自己的回复。
    detail = get_topic_detail(info["cookie"], cid, topic_id, term)
    detail_data = (detail or {}).get("data") or {}
    my = find_my_topic_reply(info["cookie"], cid, topic_id, term,
                             account_nid(info))
    already = bool(detail_data.get("isUserReplied")) or bool(my)
    if already and not force:
        print("❌ 该讨论题你已经回复过，脚本拒绝重复发送。")
        if my:
            print("   已有回复: %s" % (my.get("content") or "")[:200])
        print("   如确实要再发一条，显式加 --force。")
        JSON_DATA.update({"ok": False, "blocked": True, "courseName": cname,
                          "topicId": topic_id})
        return False
    if dry:
        print("[dry] 将回复 %s / %s：" % (cname, topic_id))
        print(content[:1000])
        if already:
            print("（注意：该题已有回复；正式发送需加 --force）")
        return True
    r = reply_topic(info["cookie"], cid, topic_id, term, content)
    ok = str(r.get("code")) == "200"
    print(("✅ 回复成功: %s" if ok else "❌ 回复失败: %s") % (r.get("data") or r.get("msg")))
    JSON_DATA.update({"ok": ok, "courseName": cname, "topicId": topic_id,
                      "replyId": (r.get("data") if isinstance(r.get("data"), str) else "")})
    return ok


def cmd_history(account, keyword=None):
    """列出主修作业的全部作业，包括已经提交（reviewed）的章节。"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    rows, herr = _hw_all_activities(info['cookie'], keyword=keyword)
    if rows is None:
        _todo_login_error(herr, info.get('name') or label)
        return False
    if herr:
        print('⚠️ 部分课程查询失败：%s' % herr)
    print('%s — 主修作业全部作业（含已交，%d 条）' % (info.get('name') or label, len(rows)))
    print('-' * 100)
    print('%-22s %-22s %-9s %-8s %s' % ('课程', '作业名', '状态', '分数', 'homeworkId'))
    for r in rows:
        score = '' if r.get('score') is None else str(r.get('score'))
        if r.get('totalScore') is not None:
            score += '/%s' % r.get('totalScore')
        print('%-22s %-22s %-9s %-8s %s'
              % (str(r.get('courseName'))[:22], str(r.get('title'))[:22],
                 str(r.get('status'))[:9], score[:8], r.get('homeworkId')))
    JSON_DATA['account'] = info.get('name') or label
    JSON_DATA['total'] = len(rows)
    JSON_DATA['tasks'] = rows
    return True


def cmd_hwjson_by_name(account, course_name, task_title=''):
    """按中文课程名/作业名导出作业 JSON（含已交章节）。"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    courses, cerr = hw_my_courses(info['cookie'])
    if courses is None:
        _todo_login_error(cerr, info.get('name') or label)
        return False

    def cname(c):
        return (c.get('courseName') or '').strip()

    course_name = (course_name or '').strip()
    task_title = (task_title or '').strip()
    exact = [c for c in courses if cname(c) == course_name]
    cands = exact or [c for c in courses if course_name and course_name in cname(c)]
    if not cands:
        names = '、'.join(sorted({cname(c) for c in courses if cname(c)}))
        print('找不到课程: %s' % course_name)
        print('可选: %s' % (names or '无'))
        return False
    if len(cands) > 1:
        print('课程名匹配到多门课，请写精确: %s' % '、'.join(cname(c) for c in cands))
        return False
    c = cands[0]
    terms = c.get('terms') or [
        t.get('termId') for t in (c.get('termList') or []) if t.get('termId')
    ]
    if not terms:
        print('课程缺少学期: %s' % cname(c))
        return False
    acts, aerr = hw_activity_tasks(info['cookie'], c.get('courseId'), terms[0])
    if acts is None:
        _todo_login_error(aerr, info.get('name') or label)
        return False
    homework = [a for a in acts if a.get('type') == 5 and a.get('activityTaskId')]
    if not homework:
        homework = [a for a in acts if a.get('activityTaskId')]

    def tname(a):
        return (a.get('title') or a.get('content') or '').strip()

    if task_title:
        hit = [a for a in homework if tname(a) == task_title] or [
            a for a in homework if task_title in tname(a)
        ]
    else:
        hit = homework
    if not hit:
        print('找不到作业: %s' % task_title)
        print('可选: %s' % ('、'.join(tname(a) for a in homework) or '无'))
        return False
    if len(hit) > 1:
        print('课程下有多份作业，请把作业名写精确: %s'
              % '、'.join('%s(%s)' % (tname(a), a.get('status') or '') for a in hit))
        return False
    a = hit[0]
    hw = str(a.get('activityTaskId'))
    # 已交作业不在待办缓存里，登记 courseId 供 hwjson 反查
    KNOWN_HW_COURSE[hw] = c.get('courseId')
    print('课程: %s   作业: %s   状态: %s   homeworkId=%s'
          % (cname(c), tname(a), a.get('status') or '', hw))
    rc = cmd_hwjson(account, hw)
    if rc:
        JSON_DATA['courseName'] = cname(c)
    return rc


def cmd_scores(account, mode='all'):
    """查看成绩（真实分：absScore）

    从平台待办/历史动态读取，不依赖任何内置课程或作业 ID。
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]

    lst, _, err = hw_todo_list(info['cookie'])
    if lst is None:
        _todo_login_error(err, info.get('name') or label)
        return False
    rows = []
    for t in lst:
        if not t.get('activityTaskId'):
            continue
        r = _one_score(info, t.get('courseId'), t.get('activityTaskId'), t.get('title'))
        r['course'] = t.get('courseName')
        rows.append(r)

    print('%s — 全部作业 (%d 条)' % (info.get('name') or label, len(rows)))
    print('-' * 68)
    tot = got = 0.0
    for r in rows:
        full = r['full'] or 0
        tot += full
        got += (r['score'] or 0)
        print('%-10s %-16s %6s/%-6s %-9s %s'
              % (str(r['course'])[:10], str(r['name'])[:16],
                 r['score'] if r['score'] is not None else '—',
                 full or '—', r['status'], r['detail']))
    print('-' * 68)
    print('合计 %.1f / %.0f' % (got, tot))
    JSON_DATA['account'] = info.get('name') or label
    JSON_DATA['course'] = '全部作业'
    JSON_DATA['chapters'] = [
        {'name': r['name'], 'homeworkId': r['hw'], 'score': r['score'],
         'status': r['status'], 'detail': r['detail']} for r in rows]
    JSON_DATA['total'] = round(got, 1)
    JSON_DATA['fullMark'] = round(tot, 1)
    return True


# ================= 选修课新平台：业务层 =================
# 一门选修课 = 一个 courseId + 一个 recruitId
# 每个章节测试 = 一个 examId + stuExamId


def exam_new_catalog(cookie):
    """新平台自己的选修课目录，避免选修流程依赖旧平台 cloudapi 待办接口。"""
    try:
        d, _, err = exam_api(cookie, '/studentExam/gateway/t/v1/exam/listAllRecruits', {})
        if err or not d:
            return {}
        rt = d.get('rt')
        if isinstance(rt, dict):
            items = (rt.get('list') or rt.get('recruitList') or
                     rt.get('recruitListVos') or rt.get('data') or [])
        elif isinstance(rt, list):
            items = rt
        else:
            items = []
        out = {}
        for x in items or []:
            if not isinstance(x, dict):
                continue
            cid = x.get('courseId') or x.get('courseID')
            rid = x.get('recruitId') or x.get('id') or x.get('recruitID')
            if not cid:
                continue
            out[str(cid)] = {
                'courseId': str(cid),
                'courseName': x.get('courseName') or x.get('name') or '?',
                'recruitId': str(rid) if rid else '',
                'raw': x,
            }
        return out
    except Exception:
        return {}


def exam_course_map(cookie):
    """从待办列表里归纳出：课程名 -> {courseId, recruitId, tasks[]}

    新平台待办在 hw_todo_list 里，content 带 courseId/courseName，
    但 recruitId 需要从课程 URL 或 doHomework 才能拿到。
    """
    lst, _, err = hw_todo_list(cookie)
    if lst is None:
        newcat = exam_new_catalog(cookie)
        if newcat:
            return {
                cid: {'courseName': ent.get('courseName') or '?',
                      'courseId': cid, 'tasks': [], 'end': ''}
                for cid, ent in newcat.items()
            }, None
        return None, err
    out = {}
    for t in lst:
        c = t.get('content') or {}
        if isinstance(c, str):
            try:
                c = json.loads(c)
            except Exception:
                c = {}
        cid = c.get('courseId') or t.get('courseId')
        cn = c.get('courseName') or t.get('courseName') or '?'
        if not cid:
            continue
        g = out.setdefault(cid, {'courseName': cn, 'courseId': cid,
                                 'tasks': [], 'end': t.get('endTime')})
        g['tasks'].append({
            'title': t.get('title') or c.get('examName') or '?',
            'end': t.get('endTime'),
            'raw': t,
        })
        if t.get('endTime') and (not g['end'] or t['endTime'] < g['end']):
            g['end'] = t['endTime']
    return out, None


def exam_course_catalog(cookie):
    """全量选修课目录：即使某门课已全部交完（不在待办里），也能查到 courseId/recruitId。"""
    try:
        courses, _cerr = hw_my_courses(cookie)
    except Exception:
        courses = []
    out = {}
    for c in courses or []:
        if c.get('courseType') != 'shareCourse':
            continue
        cid = c.get('courseId')
        rid = c.get('recruitId')
        if cid:
            out[str(cid)] = {
                'courseId': str(cid),
                'courseName': c.get('courseName') or '?',
                'recruitId': str(rid) if rid else '',
            }
    for cid, ent in exam_new_catalog(cookie).items():
        old_ent = out.get(str(cid)) or {}
        out[str(cid)] = {
            'courseId': str(cid),
            'courseName': old_ent.get('courseName') or ent.get('courseName') or '?',
            'recruitId': old_ent.get('recruitId') or ent.get('recruitId') or '',
        }
    return out


def exam_cmd_list(account):
    """列出所有选修课及其章节测试数量（新平台）"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    ck = info['cookie']

    cm, err = exam_course_map(ck)
    if cm is None:
        _todo_login_error(err, info.get('name') or label)
        return False
    if not cm:
        print('%s — 没有选修课待办' % (info.get('name') or label))
        return True

    print('%s — 选修课（新平台）%d 门' % (info.get('name') or label, len(cm)))
    print('-' * 76)
    JSON_DATA['account'] = info.get('name') or label
    JSON_DATA['courses'] = []
    for cid, g in sorted(cm.items(), key=lambda x: -len(x[1]['tasks'])):
        # 旧待办标题可能是「第N章测试」，新平台实际叫「第N章单元测试」；
        # 列表展示实际标题，同时保留旧待办里有、但新平台列表暂时没有的项（如期末）。
        titles = [t['title'] for t in g['tasks']]
        try:
            rid, _, _ = exam_recruit_of(ck, cid)
            hws, herr = exam_hw_list(ck, cid, rid) if rid else (None, None)
            if hws:
                actual = [h.get('examName') or '?' for h in hws]
                merged = list(actual)
                for old_t in titles:
                    if not any(any(v in a for v in _exam_title_variants(old_t)) for a in actual):
                        merged.append(old_t)
                titles = merged
        except Exception:
            pass
        print('%-16s courseId=%-12s %2d 个测试  截止 %s'
              % (g['courseName'][:16], cid, len(titles), (g['end'] or '?')[:10]))
        for i, title in enumerate(titles, 1):
            print('     %2d. %s' % (i, title))
        JSON_DATA.setdefault('courses', []).append({
            'courseName': g['courseName'],
            'courseId': cid,
            'taskCount': len(titles),
            'deadline': g['end'],
            'tasks': titles,
        })
    print('-' * 76)
    print('提示：用 exam show <账号> <课程名> 查看具体题目')
    return True


def _exam_find_course(cm, keyword):
    """按关键词在课程表里找课，返回 (cid, g) 或 (None, None)"""
    if not cm:
        return None, None
    for cid, g in cm.items():
        if keyword == g['courseName']:
            return cid, g
    for cid, g in cm.items():
        if keyword in g['courseName']:
            return cid, g
    return None, None


def exam_hw_list(cookie, course_id, recruit_id):
    """新平台作业列表：返回 [{id:stuExamId, examId, examName, problemNum, state, ...}]

    这是新平台的正确入口 —— 待办列表里的 examId 是数字，不可用于 doHomework；
    这里返回的 examId 才是 doHomework/交卷 需要的字符串。
    """
    d, _, err = exam_api(cookie, '/studentExam/gateway/t/v1/student/getStudentHomework',
                         {'recruitId': str(recruit_id),
                          'courseId': int(course_id) if str(course_id).isdigit() else course_id,
                          'flag': 1, 'pageSize': 100, 'pageNum': 0})
    if err or not d:
        return None, err or 'getStudentHomework 无响应'
    rt = d.get('rt') or {}
    return rt.get('studentHomeworkList') or [], None


def exam_hw_history(cookie, course_id, recruit_id):
    """已提交/已完成列表（flag=2），用于重做前查 backNum/score/state。"""
    d, _, err = exam_api(cookie, '/studentExam/gateway/t/v1/student/getStudentHomework',
                         {'recruitId': str(recruit_id),
                          'courseId': int(course_id) if str(course_id).isdigit() else course_id,
                          'flag': 2, 'pageSize': 100, 'pageNum': 0})
    if err or not d:
        return None, err or 'getStudentHomework(flag=2) 无响应'
    rt = d.get('rt') or {}
    return rt.get('studentHomeworkList') or [], None


def exam_recruit_of(cookie, course_id):
    """从待办列表里找出该 courseId 对应的 recruitId 与课程名"""
    lst, _, err = hw_todo_list(cookie)
    if lst is None:
        # 优先新平台目录，避免 cloudapi 旧接口故障拖累选修。
        ent = exam_new_catalog(cookie).get(str(course_id)) or {}
        if not ent:
            ent = exam_course_catalog(cookie).get(str(course_id)) or {}
        if ent.get('recruitId'):
            return ent['recruitId'], ent.get('courseName'), None
        return None, None, err or '待办拉取失败'
    for t in lst:
        c = t.get('content') or {}
        if isinstance(c, str):
            try:
                c = json.loads(c)
            except Exception:
                c = {}
        cid = c.get('courseId') or t.get('courseId')
        if str(cid) != str(course_id):
            continue
        rid = c.get('recruitId') or t.get('recruitId')
        if rid:
            return (rid, c.get('courseName') or t.get('courseName'), None)
    # 待办里没有 / 待办里该课程缺 recruitId（该课已全部交完）→ 全量目录兜底
    ent = exam_course_catalog(cookie).get(str(course_id)) or {}
    if ent.get('recruitId'):
        return ent['recruitId'], ent.get('courseName'), None
    return None, None, '待办里没有该课程'


def _exam_title_variants(title):
    """章节名兼容：旧待办「第N章测试」 vs 新平台「第N章单元测试」。"""
    title = str(title or '').strip()
    out = [title]
    if title.endswith('单元测试'):
        out.append(title[:-4] + '测试')
    elif title.endswith('测试'):
        out.append(title[:-2] + '单元测试')
    seen = []
    for x in out:
        if x and x not in seen:
            seen.append(x)
    return seen


def exam_completed_paper(cookie, course_id, exam_title):
    """读取已交卷章节的只读题目和本人已选答案。

    返回 (data, err)，data 含 questions/selected/score/status/ctx。
    """
    try:
        recruit, cname, err = exam_recruit_of(cookie, course_id)
        if err:
            # 全部交完的课程可能不在待办里，用新平台/全量目录兜底。
            for fn in (exam_new_catalog, exam_course_catalog):
                try:
                    ent = fn(cookie).get(str(course_id)) or {}
                except Exception:
                    ent = {}
                if ent.get("recruitId"):
                    recruit = ent.get("recruitId")
                    cname = ent.get("courseName") or cname
                    err = None
                    break
        if err:
            return None, err
        hist, herr = exam_hw_history(cookie, str(course_id), str(recruit))
        if herr:
            return None, herr
        target = None
        variants = _exam_title_variants(exam_title)
        for h in hist or []:
            if (h.get("examName") or "") in variants:
                target = h
                break
        if target is None:
            for h in hist or []:
                if exam_title and exam_title in (h.get("examName") or ""):
                    target = h
                    break
        if not target:
            return None, "没找到已完成章节「%s」" % exam_title
        school = exam_school_id(cookie)
        body = {
            "recruitId": str(recruit),
            "examId": target.get("examId"),
            "studentExamId": target.get("id"),
            "schoolId": school,
            "courseId": str(course_id),
        }
        d, _raw, err = exam_api(
            cookie, "/studentExam/gateway/t/v1/student/doHomework", body)
        if err or not d:
            return None, err or "doHomework 无响应"
        eb = (d.get("rt") or {}).get("examBase") or {}
        questions = []
        for part in eb.get("workExamParts") or []:
            questions += part.get("questionDtos") or []
        qids = ",".join(str(q.get("eid") or "") for q in questions if q.get("eid"))
        if qids:
            ad, _araw, _aerr = exam_api(
                cookie,
                "/studentExam/gateway/t/v1/answer/getStuAnswerInfoNew",
                {
                    "recruitId": str(recruit),
                    "examId": target.get("examId"),
                    "stuExamId": target.get("id"),
                    "schoolId": school,
                    "courseId": str(course_id),
                    "questionIds": qids,
                },
            )
            amap = (ad or {}).get("rt") or {}
            for q in questions:
                ans = amap.get(q.get("eid")) or {}
                ids = [x for x in str(ans.get("answer") or "").split(",") if x]
                if not ids:
                    continue
                letters = []
                for idx, o in enumerate(q.get("questionOptions") or []):
                    if str(o.get("id")) in ids:
                        letters.append(chr(65 + idx))
                if letters:
                    q["selected"] = "".join(letters)
        return {
            "courseName": cname or target.get("courseName") or "",
            "examName": target.get("examName") or exam_title,
            "courseId": str(course_id),
            "recruitId": str(recruit),
            "examId": target.get("examId"),
            "stuExamId": target.get("id"),
            "score": target.get("score"),
            "fullScore": target.get("totalScore"),
            "status": "已交卷",
            "questions": questions,
            "ctx": {
                "courseId": str(course_id),
                "recruitId": str(recruit),
                "examId": target.get("examId"),
                "stuExamId": target.get("id"),
                "examName": target.get("examName"),
                "courseName": cname,
                "schoolId": school,
            },
        }, None
    except Exception as e:
        return None, str(e)


def exam_open_hw(cookie, course_id, exam_title):
    """打开指定章节测试，返回 (examBase数据, 题目列表, 错误, 上下文)

    上下文 ctx 含 stuExamId / examId / recruitId / courseId，供后续保存与交卷使用。
    """
    recruit, cname, err = exam_recruit_of(cookie, course_id)
    if err:
        return None, None, err, None

    hws, err = exam_hw_list(cookie, course_id, recruit)
    if err:
        return None, None, err, None
    if not hws:
        return None, None, '该课程没有可作答的测试', None

    target = None
    if exam_title:
        # 精确匹配优先（examName 全等），其次子串匹配。
        # 兼容旧待办名「第N章测试」与新平台名「第N章单元测试」两种写法。
        variants = _exam_title_variants(exam_title)
        for h in hws:
            if (h.get('examName') or '') in variants:
                target = h
                break
        if not target:
            for v in variants:
                cands = [h for h in hws if v and v in (h.get('examName') or '')]
                if len(cands) > 1:
                    names = '、'.join([(h.get('examName') or '?') for h in cands])
                    return None, None, '「%s」匹配到多章，请写更精确的名称：%s' % (exam_title, names), None
                if len(cands) == 1:
                    target = cands[0]
                    break
        if not target:
            avail = '、'.join([(h.get('examName') or '?') for h in hws]) or '（无）'
            return None, None, '没找到「%s」对应的章节测试。可选：%s' % (exam_title, avail), None
    if not target:
        # 没指定就取第一个未做的
        for h in hws:
            if not h.get('achieveCount'):
                target = h
                break
    if not target:
        target = hws[0]

    ctx = {
        'stuExamId': target.get('id'),
        'examId': target.get('examId'),
        'recruitId': str(recruit),
        'courseId': str(course_id),
        'courseName': cname,
        'examName': target.get('examName'),
        'problemNum': target.get('problemNum'),
        'totalScore': target.get('totalScore'),
        'meetCourseType': target.get('meetCourseType') or 0,
        'schoolId': exam_school_id(cookie),
    }

    body = {'recruitId': ctx['recruitId'], 'examId': ctx['examId'],
            'studentExamId': ctx['stuExamId'], 'schoolId': ctx['schoolId'],
            'courseId': ctx['courseId']}
    d, _, err = exam_api(cookie, '/studentExam/gateway/t/v1/student/doHomework', body)
    if err or not d:
        return None, None, err or 'doHomework 无响应', ctx

    eb = (d.get('rt') or {}).get('examBase') or {}
    qs = []
    for p in eb.get('workExamParts') or []:
        qs += p.get('questionDtos') or []
    return eb, qs, None, ctx


def exam_open_hw_retry(cookie, course_id, exam_title, retries=2):
    """打开章节；遇到平台 HTML/非 JSON 验证页时刷新 ckey 自动重试。"""
    last = (None, None, "打开失败", None)
    for attempt in range(retries + 1):
        last = exam_open_hw(cookie, course_id, exam_title)
        eb, qs, err, ctx = last
        if not err and qs:
            return last
        text = str(err or "")
        # 滑块/安全验证是终态，自动重试也不会消失，交给 App 验证页/CLI verify。
        if any(k in text for k in (
                "滑块", "验证码", "captcha", "安全验证", "触发平台验证", "-12")):
            return last
        if not any(k in text for k in ("HTML 页面", "响应不是 JSON", "不是 JSON")):
            return last
        if attempt < retries:
            try:
                exam_get_ckey(cookie, force=True)
            except Exception:
                pass
            import time as _t
            _t.sleep(0.8)
    return last


def _exam_school_id(cookie):
    """从 cookie 的 AI-POLY-UINFO 里取 schoolId（兼容 URL 编码/原始 JSON）"""
    m = _re.search(r'%22schoolId%22%3A%22(\d+)%22', cookie)
    if m:
        return m.group(1)
    m = _re.search(r'"schoolId"\s*:\s*"?(\d+)', cookie or '')
    return m.group(1) if m else ''


def _exam_school_id_from_api(cookie):
    """Cookie 里没有 schoolId 时，从新平台登录信息接口取。"""
    try:
        d, _, err = exam_api(cookie, '/studentExam/gateway/t/v1/exam/getLoginSchoolInfo', {})
        if err or not d:
            return ''
        return str(((d.get('rt') or {}).get('schoolId')) or '')
    except Exception:
        return ''


def exam_school_id(cookie):
    sid = _exam_school_id(cookie)
    return sid or _exam_school_id_from_api(cookie)


# ============ 风控安全阀 ============
# 依据：从 stuExamWeb 前端源码逆向得出的服务端风控接口
#   chect/queryStuStudyStatus  → rt:true 表示学习状态异常
#   chect/exceptionActionDetail→ rt.lock 锁定 / rt.punishType 0=单课 1=账号
#   cheat/exceptionActionDetail→ data.lock / data.count 异常次数 / data.punishType
#   app/queryIsLimitFlow       → rt.isOpen 是否被限流
#   mirror/home/cheat/findCheatListCount → rt 异常记录条数
# 安全阀原则：任何一项异常 → 立即中止，不提交任何东西
RISK_SAFE_TTL = 300          # 同一账号检查结果的复用秒数（避免频繁打点）


def _risk_cache_path():
    # 复用 SEQ_DIR（指向 data 目录），避免再定义一个可能未初始化的 DATA_DIR
    try:
        os.makedirs(SEQ_DIR, exist_ok=True)
    except Exception:
        pass
    return os.path.join(SEQ_DIR, 'risk_state.json')


def _risk_cache_load():
    try:
        with open(_risk_cache_path(), encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _risk_cache_save(d):
    try:
        with open(_risk_cache_path(), 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def _risk_get(cookie, path, site='exam', module=EXAM_MODULE, body=None):
    """新平台 GET（secretStr 走 query 参数）"""
    ckey, _ = exam_get_ckey(cookie, module)
    if not ckey:
        return None, '获取 cKey 失败（登录态可能已失效）'
    host, origin = EXAM_SITES.get(site, EXAM_SITES['exam'])
    secret = exam_aes_encrypt(body or {}, ckey)
    url = host + path + ('&' if '?' in path else '?') + 'secretStr=' + urllib.parse.quote(secret)
    try:
        r = _session(cookie).get(url, headers=exam_headers(cookie, origin), timeout=20)
        try:
            return r.json(), None
        except Exception:
            if not (r.text or '').strip():
                return None, 'HTTP %s 空响应' % r.status_code
            return None, '响应不是 JSON: %s' % r.text[:120]
    except Exception as e:
        return None, '请求异常: %s' % e


def _exam_uuid(cookie):
    """从 cookie 的 AI-POLY-UINFO 里取 uuid（live 站点风控接口必传）"""
    import urllib.parse as _up
    try:
        m = _re.search(r'%22uuid%22%3A%22([A-Za-z0-9_\-]+)%22', cookie)
        if m:
            return m.group(1)
        raw = _up.unquote(cookie)
        m = _re.search(r'"uuid"\s*:\s*"([A-Za-z0-9_\-]+)"', raw)
        return m.group(1) if m else ''
    except Exception:
        return ''


def exam_risk_check(cookie, recruit_id, label='', use_cache=False, verbose=True):
    """风控安全检查 —— 提交前必须先过这一关

    返回 (safe: bool, report: dict)
    report 含各项原始结果，便于排查。

    判定规则（任一命中即判 unsafe）：
      · queryStuStudyStatus.rt == True            → 学习状态被标记异常
      · exceptionActionDetail.rt.lock == True     → 课程/账号被锁定
      · cheat/exceptionActionDetail.data.lock     → 答题被锁定
      · cheat/exceptionActionDetail.data.count > 0→ 已有异常记录
      · queryIsLimitFlow.rt.isOpen == True        → 被限流
      · findCheatListCount.rt > 0                 → 存在异常条目
    """
    now = time.time()
    cache = _risk_cache_load()
    # 缓存必须同时按账号和 recruitId 区分；只按 label 会让不同课程共用结果。
    key = '%s:%s' % (label or '', recruit_id or '')

    if use_cache:
        c = cache.get(key) or {}
        if c.get('ts') and now - c['ts'] < RISK_SAFE_TTL:
            if verbose:
                print('  风控: 使用 %ds 内的缓存结果（%s）'
                      % (int(now - c['ts']), '安全' if c.get('safe') else '异常'))
            return bool(c.get('safe')), c.get('report') or {}

    rep = {'checkedAt': int(now), 'items': {}, 'reasons': []}

    def _fail(msg):
        rep['reasons'].append(msg)

    if not str(recruit_id or '').strip():
        _fail('recruitId 为空，无法确认风控状态')
        rep['safe'] = False
        rep['ts'] = int(now)
        cache[key] = rep
        _risk_cache_save(cache)
        if verbose:
            exam_risk_print(rep)
        return False, rep

    # live 站点接口统一：module=9 + uuid + recruitId
    uuid = _exam_uuid(cookie)
    live_body = {'uuid': uuid, 'recruitId': str(recruit_id or '')}

    # ① 学习状态
    j, err = _risk_get(cookie,
                       '/app-commserv-live/gateway/t/v1/chect/queryStuStudyStatus',
                       site='live', module=9, body=live_body)
    if err:
        rep['items']['studyStatus'] = {'error': err}
        _fail('学习状态查询失败: %s' % err)
    else:
        rt = j.get('rt')
        rep['items']['studyStatus'] = {'rt': rt}
        if rt is True:
            _fail('学习状态已被标记异常（queryStuStudyStatus=True）')
        elif rt is not False:
            # 接口返回缺失/未知值不能当作“正常”
            _fail('学习状态返回值未知: %r' % (rt,))

    # ② 课程锁定
    j, err = _risk_get(cookie,
                       '/app-commserv-live/gateway/t/v1/chect/exceptionActionDetail',
                       site='live', module=9, body=live_body)
    if err:
        rep['items']['courseLock'] = {'error': err}
        _fail('课程锁定查询失败: %s' % err)
    else:
        rt = j.get('rt') or {}
        rep['items']['courseLock'] = {
            'lock': rt.get('lock'), 'punishType': rt.get('punishType'),
            'tipStr': rt.get('tipStr')}
        if rt.get('lock') is True:
            scope = '账号级' if rt.get('punishType') == 1 else '单课程'
            _fail('已被锁定（%s）: %s' % (scope, rt.get('tipStr') or '无说明'))
        elif rt.get('lock') is not False:
            _fail('课程锁定返回值未知: %r' % (rt.get('lock'),))

    # ③ 答题锁定 + 异常计数（studyservice + module 11 + dateFormate）
    ans_body = dict(live_body)
    ans_body.update({'schoolId': _exam_school_id(cookie) or '0'})
    try:
        ckey11, _ = exam_get_ckey(cookie, 11)
        secret11 = exam_aes_encrypt(ans_body, ckey11)
        url11 = ('https://studyservice-api.zhihuishu.com'
                 '/gateway/t/v1/cheat/exceptionActionDetail?secretStr='
                 + urllib.parse.quote(secret11)
                 + '&dateFormate=' + str(int(now * 1000)))
        r11 = _session(cookie).get(
            url11, headers=exam_headers(cookie, 'https://studyvideoh5.zhihuishu.com'),
            timeout=20)
        j = r11.json()
        err = None
    except Exception as e:
        j, err = None, '请求异常: %s' % e
    if err:
        rep['items']['answerLock'] = {'error': err}
        _fail('答题异常查询失败: %s' % err)
    else:
        d = j.get('data') or {}
        if not d:
            rep['items']['answerLock'] = {'error': 'data 为空: %s' % str(j)[:80]}
            _fail('答题异常查询返回空数据')
        else:
            rep['items']['answerLock'] = {
                'lock': d.get('lock'), 'count': d.get('count'),
                'punishType': d.get('punishType'), 'tipStr': d.get('tipStr'),
                'popWindow': d.get('popWindow')}
            if d.get('lock') is True:
                _fail('答题已被锁定: %s' % (d.get('tipStr') or '无说明'))
            elif d.get('lock') is not False:
                _fail('答题锁定返回值未知: %r' % (d.get('lock'),))
            try:
                if int(d.get('count') or 0) > 0:
                    _fail('已有 %s 条答题异常记录' % d.get('count'))
            except Exception:
                _fail('答题异常次数无法解析: %r' % (d.get('count'),))

    # ④ 限流
    j, err = _risk_get(cookie, '/studentExam/gateway/t/v1/app/queryIsLimitFlow',
                       site='exam')
    if err:
        rep['items']['limitFlow'] = {'error': err}
        _fail('限流查询失败: %s' % err)
    else:
        rt = j.get('rt') or {}
        rep['items']['limitFlow'] = {'isOpen': rt.get('isOpen')}
        if rt.get('isOpen') is True:
            _fail('已被限流（queryIsLimitFlow.isOpen=True）')
        elif rt.get('isOpen') is not False:
            _fail('限流状态返回值未知: %r' % (rt.get('isOpen'),))

    # ⑤ 异常条目计数（原 kgshare 的 findCheatListCount 已 404，改用 cheat 接口的 count）
    # 该接口若不可用不影响判定，仅作补充
    rep['items']['cheatCount'] = {
        'rt': (rep['items'].get('answerLock') or {}).get('count')}

    safe = len(rep['reasons']) == 0
    rep['safe'] = safe
    rep['ts'] = int(now)
    cache[key] = rep
    _risk_cache_save(cache)

    if verbose:
        exam_risk_print(rep)
    return safe, rep


def exam_risk_print(rep):
    """把风控检查结果打印成人话"""
    it = rep.get('items') or {}
    s = it.get('studyStatus') or {}
    lock = it.get('courseLock') or {}
    al = it.get('answerLock') or {}
    lf = it.get('limitFlow') or {}
    cc = it.get('cheatCount') or {}

    def _f(v, ok='否', bad='是'):
        return ok if v in (False, None, 0) else bad

    print('  风控检查:')
    print('    学习状态异常 : %s' % (
        '查询失败' if s.get('error') else _f(s.get('rt'))))
    print('    课程锁定     : %s%s' % (
        '查询失败' if lock.get('error') else _f(lock.get('lock')),
        '' if lock.get('error') else (
            '（%s）' % (lock.get('tipStr') or '') if lock.get('lock') else '')))
    print('    答题锁定     : %s%s' % (
        '查询失败' if al.get('error') else _f(al.get('lock')),
        '' if al.get('error') else ('  异常次数=%s' % (al.get('count') or 0))))
    print('    限流         : %s' % (
        '查询失败' if lf.get('error') else (
            '已限流' if lf.get('isOpen') is True else '未限流')))
    print('    异常记录数   : %s' % (
        '查询失败' if cc.get('error') else (cc.get('rt') if cc.get('rt') is not None else 0)))

    if rep.get('safe'):
        print('    ✅ 判定: 安全，可以提交')
    else:
        print('    ⛔ 判定: 不安全，已中止')
        for r in rep.get('reasons') or []:
            print('       - %s' % r)


def exam_risk_gate(cookie, recruit_id, label='', use_cache=True):
    """提交前的强制闸门：不安全直接返回 False 并打印原因"""
    safe, _ = exam_risk_check(cookie, recruit_id, label=label, use_cache=use_cache)
    if not safe:
        print('    ⛔ 安全阀已阻止本次操作（未发送任何作答/提交请求）')
    return safe


# ============ 逐题保存（不交卷） ============
# 依据抓包结构：
#   answer/saveStudentAnswer  {"stuExamAnswer":"[{examId,recruitId,stuExamId,eid,
#                               schoolId,deviceId,examType,fromType,answer,dataIds,questionType}]",
#                              "recruitId":"..."}
#   answer/temporarySave      {"recruitId","examId","stuExamId","achieveCount"}
# answer 传的是选项 id（数字），多选题为 id 数组

ANSWER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'answers')
PUMP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'pumping')


def _ans_path(course_name):
    return os.path.join(ANSWER_DIR, course_name + '.json')


def _pump_log_path(course_name, account=None):
    """pump 日志按「账号 + 课程」落盘

    只按课程名会串号：两个人做同一门课会互相覆盖进度记录。
    account 为 None 时退回旧命名（兼容已有文件）。
    """
    if account:
        safe = _re.sub(r'[^\w\u4e00-\u9fa5-]', '_', str(account))
        return os.path.join(PUMP_DIR, '%s__%s.json' % (safe, course_name))
    return os.path.join(PUMP_DIR, course_name + '.json')


def _load_pump_log(course_name, account=None):
    path = _pump_log_path(course_name, account)
    # 新命名不存在时，回退读旧文件（迁移兼容）
    if account and not os.path.exists(path):
        old = _pump_log_path(course_name)
        if os.path.exists(old):
            path = old
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_pump_log(course_name, d, account=None):
    os.makedirs(PUMP_DIR, exist_ok=True)
    try:
        with open(_pump_log_path(course_name, account), 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def exam_save_one(cookie, ctx, eid, option_ids, qtype, school_id):
    """保存单题答案（不发交卷）"""
    item = {
        'examId': ctx['examId'],
        'recruitId': str(ctx['recruitId']),
        'stuExamId': ctx['stuExamId'],
        'eid': eid,
        'schoolId': str(school_id),
        'deviceId': '',
        'examType': '',
        'fromType': 3,
        'answer': option_ids,
        'dataIds': '',
        'questionType': qtype,
    }
    body = {'stuExamAnswer': json.dumps([item], ensure_ascii=False),
            'recruitId': str(ctx['recruitId'])}
    j, raw, err = exam_api(cookie, '/studentExam/gateway/t/v1/answer/saveStudentAnswer', body)
    return j, raw, err


def exam_save_batch(cookie, ctx, entries, school_id):
    """一次请求保存整卷答案：entries=[{eid,answer,questionType}]"""
    items = []
    for e in entries:
        items.append({
            'examId': ctx['examId'],
            'recruitId': str(ctx['recruitId']),
            'stuExamId': ctx['stuExamId'],
            'eid': e['eid'],
            'schoolId': str(school_id),
            'deviceId': '',
            'examType': '',
            'fromType': 3,
            'answer': e['answer'],
            'dataIds': '',
            'questionType': e['questionType'],
        })
    body = {'stuExamAnswer': json.dumps(items, ensure_ascii=False),
            'recruitId': str(ctx['recruitId'])}
    return exam_api(cookie, '/studentExam/gateway/t/v1/answer/saveStudentAnswer', body)


def exam_temporary_save(cookie, ctx, achieve_count):
    """触发一次暂存，让服务端记下已答数量"""
    body = {'recruitId': str(ctx['recruitId']), 'examId': ctx['examId'],
            'stuExamId': ctx['stuExamId'], 'achieveCount': str(achieve_count)}
    j, raw, err = exam_api(cookie, '/studentExam/gateway/t/v1/answer/temporarySave', body)
    return j, raw, err


def _pick_options(q, letters):
    """把答案字母（'AB' / 'A'）转成选项 id 列表

    ⚠ 选项顺序每次打开作业都可能变化，所以只能用于「同一次会话内」，
    跨会话保存必须用 it['ids']（导出时固定的选项 id）。
    """
    if not letters:
        return None
    ids = []
    for ch in letters.strip().upper():
        for o in q.get('options') or []:
            if o.get('key') == ch:
                ids.append(o.get('id'))
                break
    return ids or None


def exam_pump(account, course_name, chapter_name=None, delay=(4, 7),
              pause_every=(3, 4), pause_sec=(15, 40), dry_run=False,
              max_fail=3, fast=False):
    """逐题保存一门课（或一章）的答案，不交卷

    dry_run=True 时只打印计划，不发任何请求
    max_fail: 连续失败达到该次数即中止本章（防止被风控后继续施压）
    fast=True: 跳过风控闸门和随机停顿，供 exam fastsubmit 使用
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    ck = allc[label]['cookie']
    school = _exam_school_id(ck) or '6863'
    if fast:
        delay = (0, 0)
        pause_every = (1, 1)
        pause_sec = (0, 0)
        print('⚡ 快速模式：跳过随机停顿')

    ap = _ans_path(course_name)
    if not os.path.exists(ap):
        print('没有该课程的答案文件: %s' % ap)
        return False
    with open(ap, encoding='utf-8') as f:
        allans = json.load(f)

    targets = []
    if chapter_name:
        # 优先精确匹配实际章节名；避免答案文件里旧的半截键（如「第二」）
        # 被关键词同时命中，导致对多个章节重复执行并在日志里显示失败。
        targets = [(ch, v) for ch, v in allans.items() if ch == chapter_name]
        if not targets:
            variants = _exam_title_variants(chapter_name)
            targets = [(ch, v) for ch, v in allans.items()
                       if any(x in ch for x in variants)]
    else:
        targets = list(allans.items())
    if not targets:
        print('没有匹配的章节。可选：%s' % ('、'.join(allans.keys()) or '（空）'))
        return False

    log = _load_pump_log(course_name, account)
    ok_total = 0
    fail_total = 0
    aborted_any = False

    for ch, v in targets:
        print('=' * 60)
        print('%s / %s（%d 题）' % (course_name, ch, len(v['items'])))
        ctx = {'examId': v['examId'], 'stuExamId': v['stuExamId'],
               'recruitId': v['recruitId']}

        # 安全阀（快速模式跳过；正常模式使用统一闸门，不使用旧缓存）
        if not dry_run and not fast:
            if not exam_risk_gate(ck, v['recruitId'], label=label, use_cache=False):
                print('  ⛔ 安全阀拦截，跳过本章')
                continue

        # 需要题目的选项 id，所以重新打开一次作业拿最新数据
        if dry_run:
            print('  [dry-run] 将保存 %d 题，examId=%s stuExamId=%s'
                  % (len(v['items']), ctx['examId'], ctx['stuExamId']))
            for it in v['items']:
                print('    题%-3s %-4s 答案=%-6s eid=%s'
                      % (it['no'], it['type'], it['answer'] or '(待定)', it['eid'][:16]))
            continue

        eb, qs, err, nctx = exam_open_hw_retry(ck, v['courseId'], ch)
        if err or not qs:
            print('  打开作业失败: %s' % err)
            fail_total += len(v['items'])
            continue
        ctx = {'examId': nctx['examId'], 'stuExamId': nctx['stuExamId'],
               'recruitId': nctx['recruitId']}

        qmap = {}
        for q in qs:
            qmap[q.get('eid')] = q

        ch_ok = ch_fail = 0
        fail_streak = 0
        aborted = False
        for idx, it in enumerate(v['items']):
            eid = it['eid']
            ids = it.get('ids') or []
            q = qmap.get(eid)
            if not q:
                print('    题%-3s 找不到题目，跳过' % it['no'])
                ch_fail += 1
                continue
            if not ids:
                print('    题%-3s 答案为待定，跳过' % it['no'])
                ch_fail += 1
                continue
            # 校验：答案里的选项 id 必须都存在于当前题目中
            cur_ids = set(o.get('id') for o in (q.get('questionOptions') or []))
            if any(i not in cur_ids for i in ids):
                print('    题%-3s ❌ 选项 id 与当前题目不匹配 %s' % (it['no'], ids))
                ch_fail += 1
                continue
            # 二重校验：平台选项顺序随机打乱，必须按「选项内容」核对
            # 用导出时记录的选项文本 vs 本次拉到的选项文本比对。
            # 规范化统一走模块级 _norm_opt()，两边同源，避免 <br>/&nbsp; 误判。
            exp_texts = [_norm_opt(x) for x in (it.get('texts') or [])]
            cur_text = {}
            for o in (q.get('questionOptions') or []):
                cur_text[o.get('id')] = _norm_opt(o.get('content'))
            bad = False
            for i, t in zip(ids, exp_texts):
                if t and cur_text.get(i, '') != t:
                    bad = True
                    break
            if bad:
                print('    题%-3s ❌ 选项内容不一致（疑似顺序/题目变化），已跳过'
                      % it['no'])
                print('        期望: %s' % exp_texts)
                print('        实际: %s' % [cur_text.get(i, '') for i in ids])
                ch_fail += 1
                continue
            qt = (q.get('questionType') or {}).get('id')
            # 关键：多选题 answer 必须是「id1,id2,id3」逗号分隔字符串
            # 依据前端源码：a += i[o] + ","; r = a.substring(0, a.length-1)
            # 传 JSON 数组服务端只认一个，导致多选漏选
            if qt == 2 or len(ids) > 1:
                val = ','.join(str(i) for i in ids)
                qt = 2
            else:
                val = ids[0]
            j, raw, err = exam_save_one(ck, ctx, eid, val, qt, school)
            if err:
                print('    题%-3s ❌ %s' % (it['no'], err))
                ch_fail += 1
                fail_streak += 1
                # 连续失败说明服务端已在拒绝（风控/限流/会话失效），
                # 继续请求只会加重风控，必须立即中止本章。
                if fail_streak >= max_fail:
                    print('  ⛔ 连续失败 %d 次，判定被风控或会话异常，中止本章' % fail_streak)
                    print('     本题及后续 %d 题均未保存，请稍后重跑' %
                          (len(v['items']) - idx))
                    aborted = True
                    break
            else:
                print('    题%-3s ✅ %-6s → %s' % (it['no'], it.get('answer') or '', val))
                ch_ok += 1
                fail_streak = 0
            # 节奏：单题间隔 + 偶尔长停顿
            if idx < len(v['items']) - 1:
                t = random.uniform(*delay)
                if random.randint(1, pause_every[1]) <= pause_every[0]:
                    t = random.uniform(*pause_sec)
                    print('        （停顿 %.0fs）' % t)
                time.sleep(t)

        # 触发一次暂存，把已答数量报给服务端
        # 中止时不报暂存，避免把半截进度写进服务端
        if aborted:
            print('  已中止，跳过暂存上报（避免上报不完整进度）')
        else:
            try:
                tjs, traw, terr = exam_temporary_save(ck, ctx, ch_ok)
                if terr:
                    print('  暂存上报: %s' % terr)
                else:
                    print('  暂存上报: OK（achieveCount=%d）' % ch_ok)
            except Exception as e:
                print('  暂存上报异常: %s' % e)

        log[ch] = {'saved': ch_ok, 'failed': ch_fail, 'ts': int(time.time()),
                   'examId': ctx['examId'], 'stuExamId': ctx['stuExamId'],
                   'aborted': aborted}
        _save_pump_log(course_name, log, account)
        ok_total += ch_ok
        fail_total += ch_fail
        if aborted:
            aborted_any = True
            print('  本章结果: 成功 %d / 失败 %d（已中止，未完成）' % (ch_ok, ch_fail))
        else:
            print('  本章结果: 成功 %d / 失败 %d' % (ch_ok, ch_fail))
            print('  ※ 未交卷，请在 App 里核对是否已保存')

    print('=' * 60)
    print('合计: 成功 %d / 失败 %d（未交卷）' % (ok_total, fail_total))
    if aborted_any:
        print('⚠️ 有章节因连续失败被中止，请检查风控状态后重跑')
    return fail_total == 0 and not aborted_any


def _as_dict(v):
    """平台部分接口把 content 返回成 JSON 字符串，统一转成 dict。"""
    if isinstance(v, dict):
        return v
    if isinstance(v, str):
        try:
            d = json.loads(v)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}
    return {}


def cmd_risk(account, args=None):
    """risk <账号> [课程名]  —— 手动查风控状态"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    ck = allc[label]['cookie']

    course = (args[0] if args else '').strip()
    recruit = ''
    if course:
        cm, err = exam_course_map(ck)
        if err:
            print('获取课程列表失败: %s' % err)
            return False
        cid = _exam_find_course(cm, course)
        if not cid or isinstance(cid, tuple):
            cid, _g = cid if isinstance(cid, tuple) else (cid, None)
        if not cid:
            print('未找到课程: %s' % course)
            return False
        # 优先从 exam_course_map 里取 recruitId（新平台，选修课都在里面）
        ent = cm.get(cid) or {}
        if isinstance(ent, dict):
            cname = ent.get('courseName') or course
            for tk in (ent.get('tasks') or []):
                ra = tk.get('raw') or {}
                co = _as_dict(ra.get('content'))
                rid = co.get('recruitId') or ra.get('recruitId')
                if rid:
                    recruit = str(rid)
                    break
        else:
            cname = course
        if not recruit:
            r2, c2, err = exam_recruit_of(ck, cid)
            if err:
                print('获取 recruitId 失败: %s' % err)
                return False
            recruit, cname = r2, (c2 or cname)
        print('%s — %s（recruitId=%s）' % (label, cname, recruit))
    else:
        print('%s — 全账号风控状态' % label)
        cm, err = exam_course_map(ck)
        cm = cm or {}
        recruits = []
        for g in cm.values():
            for t in (g.get('tasks') or []):
                c = _as_dict((t.get('raw') or {}).get('content'))
                rid = c.get('recruitId')
                if rid and str(rid) not in [str(x) for x in recruits]:
                    recruits.append(rid)
        # 待办为空（全部交完）时用全量课程目录兜底
        if not recruits:
            cats = exam_course_catalog(ck)
            for ent in cats.values():
                rid = ent.get('recruitId')
                if rid and str(rid) not in [str(x) for x in recruits]:
                    recruits.append(rid)
        if not recruits:
            print('没有可检查的选修课: %s' % (err or '待办为空'))
            return False
        safe = True
        for rid in recruits:
            ok_one, _ = exam_risk_check(ck, rid, label=label, use_cache=False)
            safe = safe and ok_one
        return safe

    safe, rep = exam_risk_check(ck, recruit, label=label, use_cache=False)
    return safe


def _exam_pick_hw(hws, title):
    """在作业列表里按标题精确/唯一子串查找（兼容「第N章测试/单元测试」两种叫法）。"""
    if not hws:
        return None, '该课程当前没有可作答的测试（可能已全部提交，用 redo 查看已交章节）'
    if not title:
        # 不传章节时不能静默失败，必须把可选项列出来，否则用户无从下手
        names = '、'.join(h.get('examName') or '?' for h in hws)
        return None, '请指定章节（不传章节不会自动挑，避免误交）：%s' % names
    for v in _exam_title_variants(title):
        exact = [h for h in hws if (h.get('examName') or '') == v]
        if len(exact) == 1:
            return exact[0], None
        cands = [h for h in hws if v and v in (h.get('examName') or '')]
        if len(cands) == 1:
            return cands[0], None
        if len(cands) > 1:
            return None, '「%s」匹配到多章：%s' % (
                title, '、'.join(h.get('examName') or '?' for h in cands))
    return None, '没找到「%s」。可选：%s' % (
        title, '、'.join(h.get('examName') or '?' for h in hws) or '（无）')


def exam_saved_count(cookie, ctx):
    """兜底读取已保存答案数；接口异常/业务失败返回 None。"""
    try:
        d, _, err = exam_api(cookie,
                             '/studentExam/gateway/t/v1/answer/getStuAnswerInfoNew',
                             {'recruitId': ctx['recruitId'],
                              'examId': ctx['examId'],
                              'stuExamId': ctx['stuExamId']})
        if err or not d:
            return None
        if str(d.get('status') or '') != '200' or not d.get('rt'):
            return None
        rt = d.get('rt') or {}
        return sum(1 for v in rt.values()
                   if isinstance(v, dict) and str(v.get('answer') or '').strip())
    except Exception:
        return None


def _norm_opt(s):
    """选项文本规范化：去 HTML 标签、统一实体、压缩空白

    pump 比对本轮选项内容与导出骨架的 texts 时，两边都必须过这里，
    否则 <br>/&nbsp; 会让所有题被误判成「顺序变化」。
    """
    s = _re.sub(r'<[^>]+>', '', str(s or ''))
    s = html.unescape(s)
    return ' '.join(s.split())


def exam_fastsave(account, course_name, chapter_name=None, workers=2, submit=False):
    """选修课：按答案文件并行保存，必要时同一上下文直接交卷。

    一次 exam_open_hw 完成：取题、并发保存、临时保存、交卷，
    避免 fastsave 和 fastsubmit 各打开一次作业。
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    ck = allc[label]['cookie']
    school = _exam_school_id(ck) or '6863'
    ap = _ans_path(course_name)
    if not os.path.exists(ap):
        print('没有该课程的答案文件: %s' % ap)
        return False
    with open(ap, encoding='utf-8') as f:
        allans = json.load(f)
    targets = []
    variants = _exam_title_variants(chapter_name) if chapter_name else []
    for ch, v in allans.items():
        if chapter_name and not any(x in ch for x in variants):
            continue
        targets.append((ch, v))
    if not targets:
        print('没有匹配的章节。可选：%s' % ('、'.join(allans.keys()) or '（空）'))
        return False

    cid_fallback = None
    try:
        cm, _cerr = exam_course_map(ck)
        if cm:
            cid_fallback, _g = _exam_find_course(cm, course_name)
    except Exception:
        cid_fallback = None

    ok_total = fail_total = 0
    submitted_any = False
    all_ok = True
    last_score = None
    last_full = None
    for ch, v in targets:
        print('=' * 60)
        print('%s / %s（%d 题）' % (course_name, ch, len(v['items'])))
        course_id = v.get('courseId') or cid_fallback
        if not course_id:
            print('  找不到课程 ID，跳过本章')
            fail_total += len(v['items'])
            all_ok = False
            continue
        eb, qs, err, nctx = exam_open_hw_retry(ck, course_id, ch)
        if err or not qs:
            print('  打开作业失败: %s' % err)
            fail_total += len(v['items'])
            all_ok = False
            continue
        ctx = {'examId': nctx['examId'], 'stuExamId': nctx['stuExamId'],
               'recruitId': nctx['recruitId']}
        qmap = {q.get('eid'): q for q in qs}
        if len(v['items']) != len(qs):
            print('  ❌ 答案文件题数 %d 与当前试卷 %d 不一致，跳过本章'
                  % (len(v['items']), len(qs)))
            fail_total += len(v['items'])
            all_ok = False
            continue

        def save_one(it):
            eid = it['eid']
            ids = [int(x) for x in (it.get('ids') or [])]
            q = qmap.get(eid)
            if not q or not ids:
                return False, eid, '找不到题目或答案为空'
            exp_texts = [_norm_opt(x) for x in (it.get('texts') or [])]
            cur_opts = q.get('questionOptions') or []
            cur_ids = set(o.get('id') for o in cur_opts)
            if any(i not in cur_ids for i in ids):
                # 选项 ID 可能被平台重新生成，按答案文本回退匹配。
                by_text = []
                for txt in exp_texts:
                    hit = next((o for o in cur_opts
                                if _norm_opt(o.get('content')) == txt), None)
                    if hit is not None:
                        by_text.append(int(hit.get('id')))
                by_text = list(dict.fromkeys(by_text))
                if not by_text:
                    return False, eid, '选项 id/文本都无法匹配当前题目'
                ids = by_text
            cur_text = {o.get('id'): _norm_opt(o.get('content')) for o in cur_opts}
            for i, t in zip(ids, exp_texts):
                if t and cur_text.get(i, '') != t:
                    return False, eid, '选项内容不一致'
            qt = (q.get('questionType') or {}).get('id')
            if qt == 2 or len(ids) > 1:
                val = ','.join(str(i) for i in ids)
                qt = 2
            else:
                val = ids[0]
            j, raw, save_err = exam_save_one(ck, ctx, eid, val, qt, school)
            if save_err:
                return False, eid, str(save_err)[:100]
            return True, eid, None

        results = []
        used_workers = max(1, min(int(workers or 1), 3))
        if used_workers > 1 and len(v['items']) > 1:
            with ThreadPoolExecutor(max_workers=used_workers) as pool:
                futures = [pool.submit(save_one, it) for it in v['items']]
                for fut in as_completed(futures):
                    try:
                        results.append(fut.result())
                    except Exception as e:
                        results.append((False, '', '保存线程异常: %s' % str(e)[:80]))
        else:
            results = [save_one(it) for it in v['items']]

        ch_ok = sum(1 for good, _eid, _msg in results if good)
        fails = [(eid, msg) for good, eid, msg in results if not good]
        print('  本章保存: 成功 %d / 失败 %d（并发 %d 路）'
              % (ch_ok, len(fails), used_workers))
        for eid, msg in fails[:5]:
            print('    %s: %s' % (eid[:16], msg))
        if fails:
            fail_total += len(fails)
            all_ok = False
        ok_total += ch_ok
        if fails:
            print('  有题目保存失败，跳过本章交卷')
            continue
        try:
            _j, _raw, terr = exam_temporary_save(ck, ctx, ch_ok)
            if terr:
                print('  暂存上报: %s' % terr)
            else:
                print('  暂存上报: OK（achieveCount=%d）' % ch_ok)
        except Exception as e:
            print('  暂存上报异常: %s' % e)

        if submit:
            d, raw, err = exam_api(
                ck, '/studentExam/gateway/t/v1/answer/submit',
                {'recruitId': str(ctx['recruitId']), 'examId': ctx['examId'],
                 'stuExamId': ctx['stuExamId'], 'achieveCount': ch_ok})
            if err or not d:
                print('  ❌ 交卷失败: %s' % (err or '无响应'))
                all_ok = False
                continue
            rt = d.get('rt') or {}
            statu = rt.get('statu')
            msg = rt.get('msg') or d.get('msg')
            if str(statu) in ('0', '1') or (msg and '成功' in str(msg)):
                submitted_any = True
                last_score = rt.get('score')
                try:
                    last_full = (eb or {}).get('totalScore')
                except Exception:
                    last_full = None
                print('  ✅ 交卷成功%s' % (
                    '，得分 %s' % last_score
                    if last_score is not None else ''))
            else:
                all_ok = False
                print('  ❌ 交卷未成功: statu=%r msg=%r' % (statu, msg))

    print('=' * 60)
    print('合计: 成功 %d / 失败 %d%s' % (
        ok_total, fail_total, '（已交卷）' if submitted_any else '（未交卷）'))
    JSON_DATA['fastsave'] = {
        'ok': all_ok, 'saved': ok_total, 'failed': fail_total,
        'submitted': submitted_any,
        'score': last_score, 'fullScore': last_full,
    }
    return all_ok


def exam_submit_chapter(account, course_name, chapter_name=None, achieve=None,
                        yes=False, force=False, fast=False):
    """交卷：必须先 pump/save，提交前强制现场风控检查。

    安全默认：已保存题数少于题目数时拒绝提交，必须 pump 完整或显式 --force。
    fast=True: 模仿 App 的快速交卷，跳过题数检查/风控/--yes，直接提交。
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    ck = allc[label]['cookie']
    cm, err = exam_course_map(ck)
    if cm is None:
        _todo_login_error(err, allc[label].get('name') or label)
        return False
    cid, g = _exam_find_course(cm, course_name)
    if not cid:
        print('找不到课程: %s' % course_name)
        print('可选: %s' % '、'.join(v['courseName'] for v in cm.values()))
        return False
    rid = None
    for t in g.get('tasks') or []:
        c = _as_dict((t.get('raw') or {}).get('content'))
        rid = c.get('recruitId')
        if rid:
            break
    if not rid:
        rid, _, err = exam_recruit_of(ck, cid)
    if not rid:
        print('找不到 recruitId: %s' % (err or '待办里没有该课程'))
        return False

    hws, err = exam_hw_list(ck, cid, rid)
    if err:
        print('作业列表查询失败: %s' % err)
        return False
    target, terr = _exam_pick_hw(hws or [], chapter_name)
    if not target:
        print(terr or '没有匹配的章节')
        return False

    eb, qs, err, ctx = exam_open_hw_retry(ck, cid, target.get('examName'))
    if err or not qs:
        print('打开作业失败: %s' % err)
        return False

    if fast:
        # App 的快速交卷：不再等待平台回读已保存题数，直接按整卷题数提交。
        achieve = len(qs)
        print('⚡ 快速交卷：跳过已保存题数检查和风控')
    elif achieve is None:
        # getStudentHomework 的 achieveCount 是平台的「已保存题数」，pump 后会更新。
        # 主来源用它；getStuAnswerInfoNew 在当前账号会返回 NumberFormatException。
        raw_ach = target.get('achieveCount')
        if raw_ach is not None:
            achieve = raw_ach
        else:
            saved = exam_saved_count(ck, ctx)
            if saved is None:
                print('⚠️ 无法读取已保存题数，拒绝交卷。')
                print('   确认已保存后可用 --achieve N 明确指定，或 --force 强交。')
                return False
            achieve = saved
    achieve = int(achieve or 0)
    print('%s / %s：%d 题，已保存 %d 题' % (
        ctx['courseName'], ctx['examName'], len(qs), achieve))
    print('examId=%s stuExamId=%s recruitId=%s' % (
        ctx['examId'], ctx['stuExamId'], ctx['recruitId']))

    if achieve < len(qs) and not force:
        print('⚠️ 拒绝交卷：只保存了 %d/%d 题，可能漏答/0 分。' % (achieve, len(qs)))
        print('   请先 pump 完整保存；确认要强行提交再加 --force。')
        return False

    if not fast:
        if not exam_risk_gate(ck, rid, label=label, use_cache=False):
            return False
        if not yes:
            print('⚠️ 拒绝交卷：必须显式加 --yes')
            return False

    d, raw, err = exam_api(
        ck, '/studentExam/gateway/t/v1/answer/submit',
        {'recruitId': str(ctx['recruitId']), 'examId': ctx['examId'],
         'stuExamId': ctx['stuExamId'], 'achieveCount': achieve})
    print('提交响应: %s' % (raw or '')[:1200])
    if err or not d:
        print('❌ 提交失败: %s' % (err or '无响应'))
        return False
    rt = d.get('rt') or {}
    statu = rt.get('statu')
    msg = rt.get('msg') or d.get('msg')
    if str(statu) in ('0', '1') or (msg and '成功' in str(msg)):
        print('✅ 提交成功%s' % ('，得分 %s' % rt.get('score') if rt.get('score') is not None else ''))
        JSON_DATA['submit'] = {'examId': ctx['examId'], 'stuExamId': ctx['stuExamId'],
                               'statu': statu, 'score': rt.get('score')}
        return True
    print('❌ 提交未成功: statu=%r msg=%r' % (statu, msg))
    return False


def exam_redo_chapter(account, course_name, chapter_name=None, yes=False):
    """查重做资格；--yes 才真正提交申请。

    网页版重做流程（从 examh5 JS 还原）：
      checkAnswers -> getIsObject -> redoNum
      主观题：saveCourseTran 提交申请
      客观题：网页走老师二维码申请，不自动调用 applyRedo
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    ck = allc[label]['cookie']
    cm, err = exam_course_map(ck)
    if cm is None:
        # 旧待办接口异常时，重做仍可尝试全量课程目录
        if exam_course_catalog(ck):
            cm = {}
        else:
            _todo_login_error(err, allc[label].get('name') or label)
            return False
    cid, g = _exam_find_course(cm, course_name)
    if not cid:
        # 该课可能已经全部交完，不在待办里；用全量课程目录兜底
        cat = exam_course_catalog(ck)
        exact = [x for x in cat.values() if x.get('courseName') == course_name]
        cands = [x for x in cat.values() if course_name in (x.get('courseName') or '')]
        hit = exact[0] if len(exact) == 1 else (cands[0] if len(cands) == 1 else None)
        if hit:
            cid = hit['courseId']
            g = {'courseName': hit['courseName']}
    if not cid:
        print('找不到课程: %s' % course_name)
        print('可选: %s' % '、'.join(v['courseName'] for v in cm.values()))
        return False
    rid, _, err = exam_recruit_of(ck, cid)
    if not rid:
        print('找不到 recruitId: %s' % (err or '待办里没有该课程'))
        return False

    hist, err = exam_hw_history(ck, cid, rid)
    if err:
        print('已提交列表查询失败: %s' % err)
        return False
    target, terr = _exam_pick_hw(hist or [], chapter_name)
    if not target:
        print(terr or '没有匹配的已交章节')
        return False

    exam_id = target.get('examId')
    back_num = target.get('backNum')
    print('%s / %s：state=%s score=%s backNum=%s backStatus=%s' % (
        g.get('courseName') or course_name, target.get('examName'),
        target.get('state'), target.get('score'), back_num, target.get('backStatus')))

    def _call(path, body):
        d, raw, err = exam_api(ck, path, body)
        print('%s -> %s' % (path.split('/')[-1], (raw or '')[:800]))
        if err:
            print('❌ %s 查询失败: %s' % (path.split('/')[-1], err))
        return (d or {}).get('rt'), err

    check, e1 = _call('/studentExam/gateway/t/v1/student/checkAnswers',
                      {'recruitId': str(rid), 'examId': exam_id})
    is_obj, e2 = _call('/studentExam/gateway/t/v1/exam/getIsObject', {'examId': exam_id})
    used, e3 = _call('/studentExam/gateway/t/v1/student/redoNum',
                     {'recruitId': str(rid), 'examId': exam_id})
    if e1 or e2 or e3:
        print('❌ 重做查询接口失败，暂停申请')
        return False
    remaining = int(back_num or 3) - int(used or 0)
    is_subjective = str(is_obj) == '1'
    print('已看答案标记=%r 是否主观题=%r 已用重做=%r 剩余=%d' %
          (check, is_obj, used, remaining))
    if remaining <= 0:
        print('⛔ 重做次数已用完')
        return False

    if not yes:
        print('⚠️ 拒绝申请重做：必须显式加 --yes')
        return False
    if not is_subjective:
        print('ℹ️ 该章是客观题：继续提交重做申请；平台可能仍要求老师二维码/人工批准。')

    body = {'recruitId': str(rid), 'examId': exam_id,
            'description': ('' if is_subjective else 'App端申请重做'),
            'courseId': str(cid)}
    d, raw, err = exam_api(ck, '/studentExam/gateway/t/v1/student/saveCourseTran', body)
    print('重做申请响应: %s' % (raw or '')[:1200])
    if err or not d:
        print('❌ 申请失败: %s' % (err or '无响应'))
        return False
    rt = d.get('rt')
    if rt == 1 or str(rt) == '1':
        print('✅ 重做申请已提交')
        return True
    print('❌ 申请未成功: rt=%r msg=%r' % (rt, d.get('msg')))
    return False


def exam_cmd_pending(account, course_name):
    """列出某门选修课的未完成待办章节与已完成章节/成绩。

    对应 App 里的「可选章节」和「已完成章节」区分：
      - 未完成 = getStudentHomework flag=1
      - 已完成 = getStudentHomework flag=2
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    ck = info['cookie']

    cid = None
    course_title = course_name
    cm, err = exam_course_map(ck)
    if cm:
        cid, g = _exam_find_course(cm, course_name)
        if g:
            course_title = g.get('courseName') or course_name
    if not cid:
        for getter in (exam_new_catalog, exam_course_catalog):
            try:
                cat = getter(ck) or {}
            except Exception:
                cat = {}
            for key, ent in cat.items():
                name = (ent or {}).get('courseName') or ''
                if course_name == name or (course_name and course_name in name):
                    cid = key
                    course_title = name or course_name
                    break
            if cid:
                break
    if not cid:
        print('找不到课程: %s' % course_name)
        if cm:
            print('可选: %s' % ', '.join(v['courseName'] for v in cm.values()))
        return False

    rid, rname, rerr = exam_recruit_of(ck, cid)
    if not rid:
        print('❌ 找不到 recruitId: %s' % (rerr or '未知错误'))
        return False
    course_title = rname or course_title

    pending, perr = exam_hw_list(ck, cid, rid)
    history, herr = exam_hw_history(ck, cid, rid)
    if pending is None and history is None:
        print('❌ 读取章节失败: %s / %s' % (perr or '?', herr or '?'))
        return False

    pending = pending or []
    history = history or []
    print('%s — %s' % (info.get('name') or label, course_title))
    print('未完成待办章节（%d）' % len(pending))
    for i, h in enumerate(pending, 1):
        print('  %2d. %s' % (i, h.get('examName') or '?'))
    print('已完成章节（%d）' % len(history))
    for i, h in enumerate(history, 1):
        score = h.get('score')
        st = h.get('state') or h.get('status') or ''
        extra = ''
        if score is not None and str(score).strip() != '':
            extra = '  得分=%s' % score
        if st:
            extra += '  状态=%s' % st
        print('  %2d. %s%s' % (i, h.get('examName') or '?', extra))

    JSON_DATA['course'] = course_title
    JSON_DATA['availableChapters'] = [h.get('examName') or '?' for h in pending]
    JSON_DATA['completedChapters'] = [h.get('examName') or '?' for h in history]
    JSON_DATA['completed'] = [
        {'name': h.get('examName') or '?', 'score': h.get('score'),
         'status': h.get('state') or h.get('status') or ''}
        for h in history
    ]
    return True


def _exam_verify_url(ctx, recruit_id=""):
    """构造选修课具体作业的验证/答题页地址。"""
    if ctx:
        return (
            "https://onlineexamh5new.zhihuishu.com/stuExamWeb.html"
            "#/webExamList/dohomework/%s/%s/%s/%s/%s/%s"
            % (
                ctx.get("recruitId") or recruit_id or "",
                ctx.get("stuExamId") or "",
                ctx.get("examId") or "",
                ctx.get("courseId") or "",
                ctx.get("schoolId") or "",
                ctx.get("meetCourseType") or 0,
            )
        )
    if recruit_id:
        return (
            "https://onlineexamh5new.zhihuishu.com/stuExamWeb.html"
            "#/webExamList?eid=%s" % recruit_id
        )
    return ""


def exam_cmd_verify(account, course_name, chapter_name="", timeout=300,
                    open_browser=True):
    """打开选修作业验证页，并自动轮询检测验证是否完成。

    纯脚本没有 App 里的“我已完成验证”按钮，因此这里通过反复调用
    doHomework（exam_open_hw）来判断验证是否已解除：
      - 仍返回验证/HTML 错误 → 继续等待
      - 返回题目 → 验证完成，脚本自动继续
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    ck = info['cookie']

    cid = None
    course_title = course_name
    cm, err = exam_course_map(ck)
    if cm:
        cid, g = _exam_find_course(cm, course_name)
        if g:
            course_title = g.get('courseName') or course_name
    if not cid:
        for getter in (exam_new_catalog, exam_course_catalog):
            try:
                cat = getter(ck) or {}
            except Exception:
                cat = {}
            for key, ent in cat.items():
                name = (ent or {}).get('courseName') or ''
                if course_name == name or (course_name and course_name in name):
                    cid = key
                    course_title = name or course_name
                    break
            if cid:
                break
    if not cid:
        print('找不到课程: %s' % course_name)
        return False

    rid, rname, rerr = exam_recruit_of(ck, cid)
    if not rid:
        print('❌ 找不到 recruitId: %s' % (rerr or '未知错误'))
        return False
    course_title = rname or course_title

    print('%s — %s / %s' % (info.get('name') or label, course_title,
                           chapter_name or '（自动选择第一个未做章节）'))
    eb, qs, first_err, first_ctx = exam_open_hw_retry(ck, cid, chapter_name or None)
    if not first_err:
        print('✅ 当前未被验证拦截，已读取 %d 题，无需验证' % len(qs or []))
        return True

    verify_keys = ('触发平台验证', '验证码', '滑块', 'captcha', '安全验证',
                   'HTML 页面', '响应不是 JSON')
    if not any(k in str(first_err) for k in verify_keys):
        print('❌ 不是验证问题，无法继续: %s' % first_err)
        return False

    url = _exam_verify_url(first_ctx, rid)
    if not url:
        print('❌ 无法构造验证页地址')
        return False
    print('⚠️ 平台要求验证。')
    print('验证页: %s' % url)
    if open_browser:
        try:
            webbrowser.open(url)
            print('已尝试在系统浏览器打开验证页；完成后脚本会自动检测。')
        except Exception as e:
            print('自动打开浏览器失败：%s；请手动打开上面的链接。' % e)
    else:
        print('请手动打开上面的链接完成验证。')

    deadline = time.time() + max(30, int(timeout))
    attempt = 0
    while time.time() < deadline:
        attempt += 1
        time.sleep(3)
        eb, qs, err, ctx = exam_open_hw_retry(ck, cid, chapter_name or None)
        if not err:
            print('✅ 已检测到验证完成，自动继续读取成功（%d 题）' % len(qs or []))
            JSON_DATA['verified'] = True
            JSON_DATA['questions'] = len(qs or [])
            return True
        if not any(k in str(err) for k in verify_keys):
            print('❌ 验证后出现其他错误: %s' % err)
            return False
        left = int(deadline - time.time())
        print('   第 %d 次检测：仍未通过验证，继续等待（剩余 %ds）' % (attempt, max(0, left)))
    print('❌ 等待验证超时（%d 秒）' % int(timeout))
    return False


def _exam_chapter_meta(cookie, course_id, recruit_id, chapter_name, exam_id=None):
    """读取选修章节在平台上的真实状态、得分和满分。"""
    target = None
    try:
        pending, _ = exam_hw_list(cookie, str(course_id), str(recruit_id))
        target, _ = _exam_pick_hw(pending or [], chapter_name or "")
        if not target:
            hist, _ = exam_hw_history(cookie, str(course_id), str(recruit_id))
            target, _ = _exam_pick_hw(hist or [], chapter_name or "")
    except Exception:
        target = None
    if not target:
        return {"state": "draft", "statusText": "待提交",
                "score": None, "fullScore": None}
    state = target.get("state")
    score = target.get("score")
    full = target.get("totalScore")
    try:
        st_num = int(state)
    except Exception:
        st_num = state
    status_text = {
        4: "已交卷", 1: "待提交", 2: "待批阅", 3: "批阅中",
    }.get(st_num, str(state or "未知"))
    return {"state": state, "statusText": status_text,
            "score": score, "fullScore": full}


def cmd_exam(account, action, args=None):
    """exam 子命令入口

    exam list   <账号>
    exam show   <账号> <课程名> [测试名]   # 查看题目
    exam export <账号> <课程名>            # 导出题目 JSON
    """
    args = args or []
    if action == 'list':
        return exam_cmd_list(account)
    if action == 'completed':
        pos = _pos_args(args, ())
        if len(pos) < 2:
            print('用法: exam completed <账号> <课程名> <章节>')
            return False
        label, allc = find_account(account)
        if not label:
            print('账号不存在: %s' % account)
            return False
        data, err = exam_completed_paper(allc[label]['cookie'], pos[0], pos[1])
        if not data:
            print('❌ %s' % err)
            return False
        print(json.dumps(data, ensure_ascii=False, indent=1))
        return True
    if action == 'pending':
        pos = _pos_args(args, ())
        if not pos:
            print('用法: exam pending <账号> <课程名>')
            return False
        return exam_cmd_pending(account, pos[0])
    if action == 'verify':
        pos = _pos_args(args, ('--timeout',))
        if not pos:
            print('用法: exam verify <账号> <课程名> [章节] [--timeout 300] [--no-open]')
            return False
        return exam_cmd_verify(
            account, pos[0], pos[1] if len(pos) > 1 else '',
            timeout=_int_opt(args, '--timeout', 300),
            open_browser=('--no-open' not in args),
        )
    if action == 'fastsubmit':
        pos = _pos_args(args, ())
        if len(pos) < 1:
            print('用法: exam fastsubmit <账号> <课程名> [章节]')
            return False
        course = pos[0]
        chapter = pos[1] if len(pos) > 1 else None
        if not exam_pump(account, course, chapter, fast=True):
            print('❌ 快速保存未完成，取消交卷')
            return False
        return exam_submit_chapter(account, course, chapter, fast=True)

    if action in ('submit', 'redo'):
        pos = _pos_args(args, ('--achieve',))
        if len(pos) < 1:
            print('用法: exam %s <账号> <课程名> [章节] [--yes] [--fast]' % action)
            return False
        course = pos[0]
        chapter = pos[1] if len(pos) > 1 else None
        if action == 'submit':
            return exam_submit_chapter(account, course, chapter,
                                       achieve=_int_opt(args, '--achieve', None),
                                       yes=('--yes' in args),
                                       force=('--force' in args),
                                       fast=('--fast' in args))
        return exam_redo_chapter(account, course, chapter, yes=('--yes' in args))
    if action == 'fastsave':
        pos = _pos_args(args, ('--workers',))
        if not pos:
            print('用法: exam fastsave <账号> <课程名> [章节] [--workers 3] [--submit]')
            return False
        return exam_fastsave(
            account, pos[0], pos[1] if len(pos) > 1 else None,
            workers=_int_opt(args, '--workers', 3),
            submit=('--submit' in args),
        )
    if action not in ('show', 'export', 'debug'):
        print('未知 exam 子命令: %s（支持 list/pending/verify/show/export/debug/submit/redo/fastsubmit/fastsave）' % action)
        return False

    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    ck = info['cookie']

    cm, err = exam_course_map(ck)
    if cm is None:
        _todo_login_error(err, info.get('name') or label)
        return False
    if not args:
        print('用法: exam %s <账号> <课程名> [测试名]' % action)
        return False

    cid, g = _exam_find_course(cm, args[0])
    if not cid:
        print('找不到课程: %s' % args[0])
        print('可选: %s' % ', '.join(v['courseName'] for v in cm.values()))
        return False

    kw = args[1] if len(args) > 1 else ''

    # debug：诊断加解密链路（不打开作业，不消耗作答次数）
    if action == 'debug':
        ckey, cerr = exam_get_ckey(ck, EXAM_MODULE)
        if not ckey:
            print('❌ 取 cKey 异常: %s' % cerr)
            return False
        print('cKey: 已获取（长度 %d）' % len(ckey))
        probe = {'probe': 'hike', 'ts': int(time.time())}
        enc = exam_aes_encrypt(probe, ckey)
        dec = exam_aes_decrypt(enc, ckey)
        ok = (dec == probe)
        print('加密 → 解密 自校验: %s' % ('通过' if ok else '不一致'))
        print('  原文: %s' % probe)
        print('  解出: %s' % dec)
        JSON_DATA['debug'] = {'ckeyLen': len(ckey), 'roundTrip': ok,
                              'plain': probe, 'decoded': dec}
        return ok

    eb, qs, err, ctx = exam_open_hw_retry(ck, cid, kw)
    if err:
        print('❌ 打开失败: %s' % err)
        return False

    try:
        ridd = ctx.get('recruitId')
        if not ridd:
            ridd, _, _ = exam_recruit_of(ck, str(cid))
        chapter_meta = _exam_chapter_meta(
            ck, cid, ridd, ctx.get('examName') or kw, ctx.get('examId'))
    except Exception:
        chapter_meta = {"state": "draft", "statusText": "待提交",
                        "score": None, "fullScore": None}
    print('状态: %s   得分: %s' % (
        chapter_meta["statusText"],
        ("%s/%s" % (chapter_meta["score"], chapter_meta["fullScore"]))
        if chapter_meta["score"] is not None else "—"))

    if action == 'export':
        out = os.path.join(BASE_DATA, 'exam_%s_%s.json' % (cid, ctx['examId'] or 'x'))
        os.makedirs(BASE_DATA, exist_ok=True)
        json.dump({'ctx': ctx, 'examBase': eb, 'questions': qs,
                   'chapterMeta': chapter_meta},
                  open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        # 同时生成 answers/<课程名>.json 骨架：写入 eid + 选项文本，
        # 这是 pump 做「选项乱序校验」所依赖的 texts 来源。
        # 答案（ids/answer）留空，由作答者填入，避免覆盖已有答案。
        ap = _ans_path(ctx['courseName'])
        os.makedirs(ANSWER_DIR, exist_ok=True)
        existed = os.path.exists(ap)
        cur = {}
        if existed:
            try:
                with open(ap, encoding='utf-8') as f:
                    cur = json.load(f)
            except Exception as e:
                print('⚠️ 已有答案文件读取失败，将新建: %s' % e)
                cur = {}
        ch_key = ctx['examName']
        old_items = {}
        if ch_key in cur and isinstance(cur[ch_key].get('items'), list):
            for it in cur[ch_key]['items']:
                old_items[it.get('eid')] = it
        items = []
        for i, q in enumerate(qs, 1):
            eid = q.get('eid')
            opts = q.get('questionOptions') or []
            texts = [_norm_opt(o.get('content')) for o in opts]
            opt_ids = [o.get('id') for o in opts]
            old = old_items.get(eid) or {}
            items.append({
                'no': i,
                'eid': eid,
                'type': (q.get('questionType') or {}).get('name') or '?',
                'answer': old.get('answer') or '',
                'confident': old.get('confident', False),
                'ids': old.get('ids') or [],
                # 旧版本导出的 texts 可能还带 <br>/&nbsp;，读回来时也要规范化，
                # 否则 pump 会拿脏文本比对本轮干净文本，误判成「选项顺序变化」。
                'texts': [_norm_opt(x) for x in (old.get('texts') or [])] if old.get('texts') else [],
                # 选项全集：既用于乱序校验，也用于人工/AI 选题
                'all_ids': opt_ids,
                'all_texts': texts,
            })
        cur[ch_key] = {
            'examName': ctx['examName'],
            'examId': ctx['examId'],
            'stuExamId': ctx['stuExamId'],
            'recruitId': ctx['recruitId'],
            'courseId': ctx['courseId'],
            'items': items,
        }
        with open(ap, 'w', encoding='utf-8') as f:
            json.dump(cur, f, ensure_ascii=False, indent=1)
        print('✅ 已导出: %s（%d 题）' % (out, len(qs)))
        print('✅ 答案骨架: %s（%s，%d 题；%s）'
              % (ap, ch_key, len(items),
                 '保留原有答案' if existed and old_items else '新建'))
        JSON_DATA['file'] = out
        JSON_DATA['answerFile'] = ap
        return True

    # show
    print('%s — %s（%d 题，共 %s 分）'
          % (ctx['courseName'], ctx['examName'], len(qs), ctx.get('totalScore') or '?'))
    print('  stuExamId=%s  examId=%s' % (ctx['stuExamId'], ctx['examId']))
    print('-' * 76)
    JSON_DATA['exam'] = {'examId': ctx['examId'], 'stuExamId': ctx['stuExamId'],
                         'name': ctx['examName'], 'courseName': ctx['courseName'],
                         'status': chapter_meta["state"],
                         'statusText': chapter_meta["statusText"],
                         'score': chapter_meta["score"],
                         'fullScore': chapter_meta["fullScore"],
                         'questions': []}
    for i, q in enumerate(qs, 1):
        txt = _re.sub('<[^>]+>', '', q.get('name') or '').strip()
        qt = (q.get('questionType') or {}).get('name') or '?'
        print('%2d. [%s] %s' % (i, qt, txt))
        opts = []
        for o in (q.get('questionOptions') or []):
            otxt = _re.sub('<[^>]+>', '', o.get('content') or '').strip()
            opts.append({'id': o.get('id'), 'text': otxt})
            print('      %s. %s' % (chr(65 + len(opts) - 1), otxt))
        print('      eid=%s  分值=%s' % (q.get('eid'), q.get('questionScore')))
        JSON_DATA['exam']['questions'].append({
            'eid': q.get('eid'), 'type': qt, 'text': txt,
            'options': opts, 'score': q.get('questionScore'),
        })
    print('-' * 76)
    return True


def hw_my_courses(cookie, status=2, size=100):
    """拉取学生的课程列表（所有课程，不只是有待办的）

    status=2  全部课程
    status=1  学习中（hikeAiCourse 等）

    返回 (list, err)：list 为 None 表示请求失败（401 登录失效等），
    调用方必须区分「失败」与「确实没有课程」，否则会把登录过期
    显示成「没有课程/没有作业」。
    """
    d = api_post(cookie, '/student-course/student/index/queryStudentCourse',
                 {'keyword': '', 'term': '', 'schoolId': '', 'status': status,
                  'page': 1, 'size': size})
    code = str((d or {}).get('code'))
    if code != '200':
        return None, 'code=%s %s' % ((d or {}).get('code'), (d or {}).get('msg'))
    return ((d.get('data') or {}).get('list')) or [], None


def cmd_courses(account, verbose=False):
    """列出账号的全部课程（含没有作业/章节测试的课）

    这是「课程列表」，与 tasks（待办作业）不同：
      tasks  只显示有未完成作业的课
      courses 显示所有已选课程，无论有没有待办
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    ck = info['cookie']

    lst, lerr = hw_my_courses(ck)
    if lst is None:
        _todo_login_error(lerr, info.get('name') or label)
        return False
    if not lst:
        print('%s — 没有已选课程' % (info.get('name') or label))
        return True

    print('%s — 课程列表（%d 门）' % (info.get('name') or label, len(lst)))
    print('-' * 78)
    ai_n = share_n = 0
    JSON_DATA['account'] = info.get('name') or label
    JSON_DATA['courses'] = []
    for c in lst:
        ct = c.get('courseType') or '?'
        if ct == 'hikeAiCourse':
            tag = '主修'
            ai_n += 1
        elif ct == 'shareCourse':
            tag = '共享课'
            share_n += 1
        else:
            tag = ct
        op = c.get('origenParam') or {}
        # 进度取值优先级：
        #   1) courseStudy 接口有真实资源数 → 用它算真实完成度
        #   2) 否则退回 origenParam.progress（仅共享课有）
        #   3) 都没有 → 不显示数字，改用状态标签，避免把「无数据」误当成「0% 没学」
        st = get_progress(info['cookie'], c.get('courseId'))
        total_res = st.get('totalResourceNum') or 0
        done_res = st.get('hasStudyCount') or 0
        if total_res > 0:
            real_pct = round(done_res * 100.0 / total_res)
            prog = '%d%%' % real_pct
            prog_note = '%d/%d' % (done_res, total_res)
        elif ct == 'shareCourse':
            # 选修课走新平台（studyservice-api），本工具尚未接其视频进度接口，
            # 所以这里没有数据。这不等于「未开放」——课程可能早就开了。
            prog = '-'
            prog_note = '选修课'
        else:
            prog = '-'
            prog_note = '无资源'
        teach = ', '.join([(t.get('teacherName') or '') for t in (c.get('teachers') or [])])[:14]
        print('%-20s %-9s %-16s %6s %-10s %s'
              % (str(c.get('courseName'))[:20], tag, str(c.get('courseId'))[:16],
                 prog, prog_note, teach))
        JSON_DATA.setdefault('courses', []).append({
            'courseName': c.get('courseName'),
            'courseId': c.get('courseId'),
            'courseType': ct,
            'typeLabel': tag,
            'progress': prog if total_res > 0 else None,
            'progressNote': prog_note,
            'totalResourceNum': total_res,
            'hasStudyCount': done_res,
            'origenProgress': op.get('progress'),
            'teachers': [t.get('teacherName') for t in (c.get('teachers') or [])],
            'termName': c.get('termName'),
            'url': op.get('url'),
        })
        if verbose:
            print('      学期: %s   状态: %s' % (c.get('termName') or '?', c.get('status')))
            if op.get('url'):
                print('      链接: %s' % op.get('url'))
    print('-' * 78)
    print('主修作业 %d 门 / 共享课 %d 门' % (ai_n, share_n))
    # 选修课要单独说明，否则容易被误读成「课程坏了」或「还没开放」
    if share_n:
        print('')
        print('选修课（共享课）说明：')
        print('  这 %d 门走新平台（studyservice-api.zhihuishu.com），本工具暂未接其视频进度接口。' % share_n)
        print('  显示「选修课」只表示这里取不到进度，不代表课程未开放。')
        print('  章节测试可在新平台查询：exam list <账号>')
        JSON_DATA['shareCourseNote'] = (
            '选修课（共享课）走新平台，本工具暂未接其视频进度接口；'
            '「选修课」仅表示取不到进度，不代表未开放')
    return True


def cmd_hwjson(account, idx_or_id):
    """导出作业完整 JSON（供 AI 作答）"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    course, hw, todo = _resolve_hw(info, idx_or_id)
    if not hw:
        if _hw_not_open(todo):
            _print_hw_not_open(todo)
        else:
            print('找不到该作业')
        return False

    d = hw_detail(info['cookie'], course, hw)
    sq = d.get('selectQuestionVO') or {}
    paper = hw_paper(info['cookie'], course, hw, sq.get('paperId'), sq.get('examId'))

    # 已选答案：主修历史/待提交都由脚本统一回填。
    selected_map = {}
    selected_texts_map = {}
    try:
        student_id = d.get('studentId') or ''
        ans_j = hw_my_answers(
            info['cookie'], course, hw, student_id,
            sq.get('paperId'), sq.get('examId')) or {}
        option_orders = {}
        for g in ((paper.get('paperContent') or {}).get('groupList') or []):
            for pq, _pp in _paper_questions(g.get('questList')):
                qid = str(pq.get('questionId') or '')
                option_orders[qid] = {
                    str(o.get('optionId')): str(o.get('orderNo') or '')
                    for o in (pq.get('optionList') or [])
                }
        for item in (ans_j.get('data') or []):
            qid = str(item.get('questionId') or '')
            vals = item.get('result') or item.get('answer') or []
            if not isinstance(vals, list):
                vals = [vals]
            vals = [str(x) for x in vals if str(x).strip()]
            if not qid or not vals:
                continue
            mapping = option_orders.get(qid) or {}
            letters = [mapping.get(v, v) for v in vals]
            selected_map[qid] = ''.join(sorted(set(x for x in letters if x)))
            selected_texts_map[qid] = vals
    except Exception:
        selected_map = {}

    course_name = (todo or {}).get('courseName') or ''
    hw_title = _hw_title(todo) or d.get('homeworkName') or ''
    out = {'courseName': course_name, 'title': hw_title,
           'courseId': course, 'homeworkId': hw,
           'paperId': sq.get('paperId'), 'examId': sq.get('examId'),
           'questions': []}
    for g in ((paper.get('paperContent') or {}).get('groupList') or []):
        for q, _parent in _paper_questions(g.get('questList')):
            qtype = q.get('questionTypeId')
            opts = q.get('optionList') or []
            is_fill = qtype == 3
            is_choice = qtype in (1, 2, 4) or bool(opts)
            is_subjective = (not is_fill) and (not is_choice)
            item = {
                'questionId': q.get('questionId'),
                'type': q.get('questionTypeName'),
                'typeId': qtype,
                'score': q.get('score'),
                'content': q.get('content'),
                'isFill': is_fill,
                'isSubjective': is_subjective,
                'answerFormat': 'result' if (is_fill or is_subjective) else 'optionIds',
                'blankCount': len(opts) if is_fill else 0,
                'options': [{'order': o.get('orderNo'), 'text': o.get('content')}
                            for o in opts],
                'selected': selected_map.get(str(q.get('questionId') or ''), ''),
                'selectedTexts': selected_texts_map.get(str(q.get('questionId') or ''), []),
            }
            if _parent is not None:
                # 阅读理解等大题：子题带上材料，App 展示与 AI 作答都需要上下文。
                item['material'] = _parent.get('content') or ''
                item['parentId'] = _parent.get('questionId')
            out['questions'].append(item)
    JSON_DATA.update(out)
    JSON_DATA['account'] = info.get('name') or label
    if JSON_MODE:
        print('已导出作业 JSON：%d 题（完整内容见 data 字段）' % len(out['questions']))
    else:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    return True


def cmd_hwstatus(account, idx_or_id):
    """查看主修作业的真实状态与得分（absScore / 满分 / 分项得分）。"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    course, hw, todo = _resolve_hw(info, idx_or_id)
    if not hw:
        if _hw_not_open(todo):
            _print_hw_not_open(todo)
        else:
            print('找不到该作业')
        return False
    d = hw_detail(info['cookie'], course, hw)
    status = d.get('status') or ''
    score = d.get('absScore')
    full = d.get('score')
    title = d.get('homeworkName') or _hw_title(todo) or ''
    print('作业: %s' % title)
    print('状态: %s' % _old_status_cn(status))
    if score is not None and str(score).strip() != '':
        print('得分: %s%s' % (score, '/%s' % full if full is not None else ''))
    parts = []
    for it in (d.get('itemScoreVOList') or []):
        parts.append({
            'name': it.get('itemName') or '',
            'answered': it.get('itemQuestionCount'),
            'total': it.get('totalQuestionCount'),
            'score': it.get('itemScore'),
            'fullScore': it.get('totalScore'),
        })
        print('  %s: 已答 %s/%s  得分 %s/%s'
              % (it.get('itemName') or '', it.get('itemQuestionCount'),
                 it.get('totalQuestionCount'), it.get('itemScore'),
                 it.get('totalScore')))
    JSON_DATA.update({
        'courseName': (todo or {}).get('courseName') or '',
        'title': title, 'status': status, 'statusText': _old_status_cn(status),
        'score': score, 'fullScore': full, 'items': parts,
    })
    return True


def cmd_template(account, idx_or_id, out_file=None):
    """生成答案模板（填空/选择通用），填完后交给 save

    选择题输出 {'questionId':.., 'answer':'A'}
    填空题输出 {'questionId':.., 'result':['', '', ...]}   空数已按试卷填好
    简答/主观题输出 {'questionId':.., 'result':['']}        文本直接填入 result[0]
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return
    info = allc[label]
    course, hw, todo = _resolve_hw(info, idx_or_id)
    if not hw:
        if _hw_not_open(todo):
            _print_hw_not_open(todo)
        else:
            print('找不到该作业')
        return
    d = hw_detail(info['cookie'], course, hw)
    sq = d.get('selectQuestionVO') or {}
    p = hw_paper(info['cookie'], course, hw, sq.get('paperId'), sq.get('examId'))

    tpl = {'courseId': course, 'homeworkId': hw, 'answers': []}
    print('作业: %s   状态: %s' % (d.get('homeworkName'), d.get('status')))
    print('-' * 60)
    n_fill = n_choice = n_subjective = 0
    for g in ((p.get('paperContent') or {}).get('groupList') or []):
        for q, _parent in _paper_questions(g.get('questList')):
            qid = q.get('questionId')
            qtype = q.get('questionTypeId')
            opts_list = q.get('optionList') or []
            is_fill = qtype == 3
            is_choice = qtype in (1, 2, 4) or bool(opts_list)
            is_subjective = (not is_fill) and (not is_choice)
            if is_fill:
                n_blank = len(opts_list)
                tpl['answers'].append({'questionId': qid, 'result': [''] * n_blank})
                print('[填空] %s   %d 空   %s 分' % (qid, n_blank, q.get('score')))
                n_fill += 1
            elif is_subjective:
                # 简答/论述/主观题：平台按文本数组保存，直接填在 result[0]。
                tpl['answers'].append({'questionId': qid, 'result': ['']})
                print('[简答/主观] %s   %s 分' % (qid, q.get('score')))
                n_subjective += 1
            else:
                tpl['answers'].append({'questionId': qid, 'answer': ''})
                opts = ' '.join('%s.%s' % (o.get('orderNo'), str(o.get('content'))[:18])
                                for o in opts_list)
                print('[选择] %s   %s 分   %s' % (qid, q.get('score'), opts[:70]))
                n_choice += 1
            print('       %s' % str(q.get('content'))[:90].replace('\n', ' '))
    print('-' * 60)
    print('合计: 填空 %d 题 / 简答 %d 题 / 选择 %d 题' % (n_fill, n_subjective, n_choice))

    if out_file:
        with open(out_file, 'w', encoding='utf-8') as fh:
            json.dump(tpl, fh, ensure_ascii=False, indent=1)
        print('模板已写入 %s' % out_file)
    return tpl


def _paper_questions(quest_list):
    """展平试卷题目。

    阅读理解(typeId=9)这类大题的题干在父级，真正可作答的是 childList 里的子题。
    这里把子题展开，并带上父题题干作为材料（material），供 App 展示和 AI 作答。
    返回 [(题目 dict, 父题 dict 或 None)]。
    """
    out = []
    for q in (quest_list or []):
        kids = q.get('childList') or []
        if kids:
            for ch in kids:
                out.append((ch, q))
        else:
            out.append((q, None))
    return out


def _load_ctx(info, course, hw):
    """建立作业上下文：详情 + 试卷 + optionId 映射表 + 题型

    optmap : {questionId: {字母: optionId}}
    qtypes : {questionId: (questionTypeId, 选项数)}
    letters: {questionId: {optionId: 字母}}   反向查找，用于从标准答案反推字母
    """
    d = hw_detail(info['cookie'], course, hw)
    sq = d.get('selectQuestionVO') or {}
    paper = sq.get('paperId')
    exam = sq.get('examId')
    class_id = d.get('classId') or ''
    p = hw_paper(info['cookie'], course, hw, paper, exam)
    optmap, qtypes, letters = {}, {}, {}
    child_parent, parent_children = {}, {}
    for g in ((p.get('paperContent') or {}).get('groupList') or []):
        for q, _parent in _paper_questions(g.get('questList')):
            qid = q.get('questionId')
            opts = q.get('optionList') or []
            m = {o.get('orderNo'): o.get('optionId') for o in opts}
            optmap[qid] = m
            letters[qid] = {v: k for k, v in m.items()}
            qtypes[qid] = (q.get('questionTypeId'), len(opts))
            if _parent is not None:
                # 阅读理解等大题：子题答案要挂在父题下面提交，平台才认。
                pid = _parent.get('questionId')
                child_parent[qid] = pid
                parent_children.setdefault(pid, []).append(qid)
    return {
        'detail': d, 'paper': paper, 'exam': exam,
        'class_id': class_id, 'optmap': optmap,
        'qtypes': qtypes, 'letters': letters,
        'child_parent': child_parent, 'parent_children': parent_children,
        # 浏览器 login 得到的 cookie 可能不含 nid token（cookie_identity 解析不到）；
        # 此时用作业详情接口返回的 studentId 兜底，否则 save/submit 会拿空 studentId。
        'student_id': info.get('nid') or d.get('studentId') or '',
    }


def _assess_paper(ctx):
    """判断作业规模，决定是否需要差异化答案

    返回 dict:
      total   : 题目总数
      choice  : 选择题数量
      fill    : 填空题数量
      need_diff : 是否建议差异化（题多且以选择题为主 → True）
    """
    qtypes = ctx['qtypes']
    total = len(qtypes)
    fill = sum(1 for t, n in qtypes.values() if t == 3)
    choice = total - fill
    # 题少（<=10）或填空占比过半 → 开放题为主，答案可相同
    need_diff = total > 10 and choice > total * 0.5
    return {'total': total, 'choice': choice, 'fill': fill, 'need_diff': need_diff}


def _auto_wrong(n_total, seed, base=None):
    """按题量反推错题数，保证得分 ≥85 分（允许满分 100）

    旧实现用固定 6% + max(2,...) 下限，小卷子会崩：
      11 题 → 错 3 题 → 72.7 分（远低于 85）
      15 题 → 错 3 题 → 80 分
    现改为按「目标得分」反推，题量再小也不会掉到 85 以下。

    区间 85%~100%，即错 0 题（满分）也允许。直接 uniform 会让多人撞分，
    所以先列出「得分不重复」的全部错题档位，再用 seed 挑一档，
    不同人的分数必然不同（题量太少、档位不够时才可能重复）。
    """
    if base is not None:
        return base
    import random as _random
    if n_total <= 0:
        return 0
    rnd = _random.Random(seed if seed is not None else 0)
    # 收集所有「得分 >= 85」的合法错题数（含 0 = 满分）
    # 分率用四舍五入到 0.1 判断，避免浮点误差误杀刚好 85.0 的档位
    cands = []
    lo = min(n_total, int(n_total * 0.15) + 1)   # 最多错 ~15%
    for k in range(0, lo + 2):
        if k > n_total:
            break
        score = (n_total - k) * 100.0 / n_total
        if score >= 85.0 - 1e-9:
            cands.append(k)
    if not cands:
        return 0
    return rnd.choice(cands)


def _build_std_answers(ctx, std, wrong=0, seed=None):
    """由平台标准答案构造作答列表，可故意错 wrong 题

    std   : {questionId: ['A','C']}
    wrong : 故意答错的题数（只从单选题里挑，避免多选改错失分过重）
    seed  : 随机种子，不同人用不同种子可保证错题位置不同
    """
    import random as _random
    optmap, qtypes = ctx['optmap'], ctx['qtypes']
    answers = []
    picks = []
    if wrong > 0:
        # 只从「单选」里挑：标准答案恰好 1 个字母。
        # 原写法用 n == 2 判断，含义是「选项数为 2」（纯判断题），
        # 导致 4 选项单选题一道都挑不到，--auto 的差异化实际从未生效。
        # 另外要求该题至少有 2 个可选项，否则没有「错误答案」可填。
        singles = [q for q, (t, n) in qtypes.items()
                   if len(std.get(q, [])) == 1 and len(optmap.get(q, {})) >= 2]
        rnd = _random.Random(seed if seed is not None else 0)
        picks = rnd.sample(singles, min(wrong, len(singles)))
        picks_set = set(picks)
    else:
        picks_set = set()

    for qid, correct in std.items():
        letters = list(correct)
        if qid in picks_set:
            others = [x for x in optmap.get(qid, {}) if x not in letters]
            if others:
                letters = [others[0]]
        answers.append({'questionId': qid, 'answer': ''.join(sorted(letters))})
    return answers, picks


def _load_answer_file(json_file, auto):
    """加载并校验答案文件，返回 (answers, err)

    - answers 为 None 表示出错，err 是给用户看的错误信息
    - 文件不存在 / 非合法 JSON / 结构不对 / 空文件 / 条目缺 questionId → 一律报错，
      绝不静默降级成「零答案」
    - 指定了 --auto 时答案文件按约定会被忽略，这里只提示，不报错
    """
    answers = []
    if not json_file:
        if not auto:
            return None, '没有答案可保存：请提供答案文件，或加 --auto'
        return answers, ''
    if auto:
        print('⚠️ 已指定 --auto，答案文件 %s 将被忽略' % json_file)
        return answers, ''
    if not os.path.exists(json_file):
        return None, '答案文件不存在: %s' % json_file
    try:
        with open(json_file, encoding='utf-8') as f:
            answers = json.load(f)
    except ValueError as e:
        return None, '答案文件不是合法 JSON: %s（%s）' % (json_file, str(e)[:60])
    if isinstance(answers, dict):
        answers = answers.get('answers') or []
    if not isinstance(answers, list):
        return None, '答案文件格式不正确：应为数组 [...] 或 {"answers": [...]}'
    if not answers:
        return None, '答案文件里没有答案: %s' % json_file
    for i, a in enumerate(answers):
        if not isinstance(a, dict) or not a.get('questionId'):
            return None, '答案文件第 %d 条缺少 questionId: %s' % (i + 1, json_file)
    return answers, ''


def cmd_save(account, idx_or_id, json_file=None, auto=False, dry=False,
             wrong=None, seed=None, workers=None):
    """只保存不提交（examInit + saveAnswer + 验证落库）

    支持三种答案格式：
      选择题  {'questionId':..,'answer':'AC'}          → 转成 optionId 数组
      填空题  {'questionId':..,'result':['文本',...]}   → 直接传文本数组
      简答/主观 {'questionId':..,'result':['文本']}     → 同样按文本数组保存

    答案文件不存在 / 非合法 JSON / 空文件 → 直接报错中止，不会静默降级。
    --auto 时答案文件会被忽略（会提示），改用平台标准答案。

    --auto 时是否故意错题由题型自动判定：
      题多且以选择题为主→ 自动差异化，避免多人答案雷同
      题少或以填空/开放题为主（如英语）→ 全用标准答案，答案可相同
    也可用 --wrong N 手动指定（--wrong 0 表示强制全对）。
    """
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    answers, ans_err = _load_answer_file(json_file, auto)
    if answers is None:
        print('❌ %s' % ans_err)
        return False
    # 序号解析内部已完成「新列表 vs 落盘快照」比对，错位会直接返回 None
    course, hw, todo = _resolve_hw(info, idx_or_id)
    if not hw:
        if _hw_not_open(todo):
            _print_hw_not_open(todo)
        else:
            print('找不到该作业（或序号校验未通过，见上方提示）')
        return False
    workers = workers or SAVE_WORKERS

    ctx = _load_ctx(info, course, hw)
    d, paper, exam = ctx['detail'], ctx['paper'], ctx['exam']
    optmap, student_id = ctx['optmap'], ctx['student_id']

    print('学生: %s  studentId=%s  classId=%s' % (d.get('stuName'), student_id, ctx['class_id']))
    print('作业: %s   status=%s' % (d.get('homeworkName'), d.get('status')))
    print('paperId=%s  examId=%s' % (paper, exam))
    print('答案条数: %d   试卷选项表: %d 题' % (len(answers), len(optmap)))

    if auto:
        print('')
        print('★ auto：拉取平台标准答案...')

        # 填空题没有标准答案，提前拦截，避免把空位标记当成答案
        n_fill = sum(1 for t, n in ctx['qtypes'].values() if t == 3)
        if n_fill and n_fill == len(ctx['qtypes']):
            print('   ❌ 这是纯填空题作业（%d 题），平台不提供填空题标准答案。' % n_fill)
            print('      请改用答案文件：hike.py save <账号> <序号> 答案.json')
            print('      可先用 template 命令生成空白模板。')
            return False
        if n_fill:
            print('   ⚠️ 含 %d 道填空题，--auto 只能覆盖选择题部分' % n_fill)

        std = hw_std_answers(info['cookie'], course, exam)
        print('   标准答案: %d 题' % len(std))
        if len(std) < len(optmap):
            print('   ⚠️ 标准答案不全（%d/%d），中止' % (len(std), len(optmap)))
            return False

        # 按题型自动判断是否需要差异化
        info_paper = _assess_paper(ctx)
        print('   题型: 选择 %d / 填空 %d / 合计 %d'
              % (info_paper['choice'], info_paper['fill'], info_paper['total']))

        eff_wrong = wrong
        if wrong is None:
            # 未显式指定：选择题为主的卷子自动差异化，开放题为主则全用标准答案
            if info_paper['need_diff']:
                eff_wrong = _auto_wrong(info_paper['total'], seed)
                print('   → 题多且以选择题为主，自动差异化：错 %d 题' % eff_wrong)
            else:
                eff_wrong = 0
                print('   → 题少/以开放题为主，答案可与他人相同（不设错题）')
        elif wrong == 0:
            print('   → 手动指定 --wrong 0，全部使用标准答案')

        answers, picks = _build_std_answers(ctx, std, wrong=eff_wrong, seed=seed)
        if picks:
            n_total = len(answers)
            print('   故意错 %d 题（种子 %s），预期 %d/%d 题正确'
                  % (len(picks), seed, n_total - len(picks), n_total))
        else:
            print('   全部使用标准答案，共 %d 题' % len(answers))

    if not answers:
        print('❌ 没有答案可保存（--auto 未取到可用标准答案）')
        return False

    if dry:
        print('')
        print('--dry 仅预览：')
        for a in answers[:5]:
            qid = a['questionId']
            if 'result' in a:
                print('  %s  %s' % (qid, a.get('result')))
            else:
                letters = a.get('answer') or ''
                ids = [optmap.get(qid, {}).get(x) for x in letters]
                print('  %s  %s -> %s' % (qid, letters, ids))
        return True

    # ① examInit
    print('')
    print('① examInit...')
    j = hw_exam_init(info['cookie'], course, hw, student_id, paper, exam)
    print('   code=%s msg=%s' % (j.get('code'), str(j.get('msg') or '')[:50]))
    if j.get('code') != 200:
        print('   ❌ 会话建立失败，中止')
        return False

    # ② saveAnswer（并发）
    def _ids_of(a):
        """逐题判断：填空题用 result 文本，选择题用 optionId 列表。

        同一份作业可以混合选择题和填空题，不能再用整卷 is_fill 判断。
        """
        qid = a['questionId']
        if 'result' in a:
            return qid, (a.get('result') or [])
        letters = a.get('answer') or ''
        return qid, [x for x in (optmap.get(qid, {}).get(c) for c in letters) if x]
    tasks = [_ids_of(a) for a in answers]
    # 阅读理解等大题：子题答案必须合并成一次「父题 + child 数组」提交，
    # 否则平台能收下但评分时按父题找不到答案，直接判 0 分。
    child_parent = ctx.get('child_parent') or {}
    parent_children = ctx.get('parent_children') or {}
    grouped, direct, empty = {}, [], []
    for qid, ids in tasks:
        if not ids:
            empty.append(qid)
            continue
        pid = child_parent.get(qid)
        if pid:
            grouped.setdefault(pid, {})[qid] = ids
        else:
            direct.append((qid, ids))
    todo = [(qid, ids, None) for qid, ids in direct]
    for pid, m in grouped.items():
        rows = [{'questionId': cid, 'result': m[cid], 'fileList': [], 'child': []}
                for cid in parent_children.get(pid, []) if cid in m]
        if rows:
            todo.append((pid, [], rows))
    print('② saveAnswer... 共 %d 项（其中 %d 个大题含子题），并发 %d 路'
          % (len(todo), len(grouped), workers))
    t0 = time.time()
    ok, fail = 0, []
    lock = threading.Lock()
    done = [0]

    def _one(qid, ids, child=None, retry=1):
        last = None
        for attempt in range(retry + 1):
            try:
                j = hw_save_answer(info['cookie'], course, hw, student_id, qid, ids,
                                   paper, exam, child=child)
                if j.get('code') == 200:
                    return True, None
                last = str(j.get('msg') or j.get('code'))[:40]
            except Exception as e:
                last = str(e)[:40]
            if attempt < retry:
                time.sleep(0.3 * (attempt + 1))
        return False, last

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(_one, qid, ids, child): qid for qid, ids, child in todo}
        for f in as_completed(futs):
            qid = futs[f]
            try:
                good, err = f.result()
            except Exception as e:
                good, err = False, str(e)[:40]
            with lock:
                if good:
                    ok += 1
                else:
                    fail.append((qid, err))
                done[0] += 1
                if done[0] % 20 == 0:
                    print('   已保存 %d/%d' % (done[0], len(todo)))

    cost = time.time() - t0
    for qid in empty:
        fail.append((qid, '答案为空'))
    print('   返回200: %d 条   耗时 %.1fs（%.2fs/题）'
          % (ok, cost, cost / max(len(todo), 1)))
    if fail:
        print('   失败 %d 条: %s' % (len(fail), fail[:5]))

    # ③ 验证 + 查缺补写
    # 并发保存偶尔会静默丢题；更危险的是题目已有旧答案时，
    # 只检查“题目存在”会误判成功，最终交卷混入旧 AI 答案。
    # 因此这里逐题比对本次期望答案，缺失或不一致都要补写。
    print('③ examAnswersQuery 验证...')
    amap = {a['questionId']: a for a in answers}
    expected = {}
    for a in answers:
        qid, ids = _ids_of(a)
        if ids:
            expected[qid] = [str(x) for x in ids]
    for round_no in range(1, MAX_FILL_ROUNDS + 1):
        q = hw_my_answers(info['cookie'], course, hw, student_id, paper, exam)
        got = {}
        for it in (q.get('data') or []):
            res = it.get('result')
            if isinstance(res, list):
                vals = [str(x) for x in res if x is not None and str(x).strip()]
                if vals:
                    got[it.get('questionId')] = vals
        missing = [qid for qid in expected if qid not in got]
        wrong = [
            qid for qid, exp in expected.items()
            if qid in got and set(got[qid]) != set(exp)
        ]
        bad = missing + wrong
        print('   第 %d 轮核验: 正确 %d / %d 题（缺失 %d，内容不一致 %d）'
              % (round_no, len(expected) - len(bad), len(expected),
                 len(missing), len(wrong)))
        if not bad:
            print('   ✅ 全部答案已按本次内容落库')
            return True
        if round_no >= MAX_FILL_ROUNDS:
            print('   ❌ 补写 %d 轮后仍有 %d 题不一致: %s'
                  % (round_no, len(bad), bad[:5]))
            return False
        # 串行补写缺失或内容不一致的题，下一轮重新比对
        print('   ⚠️ 需要补写 %d 题，第 %d 轮串行补写...' % (len(bad), round_no))
        filled = 0
        for qid in bad:
            _q, ids = _ids_of(amap[qid])
            if not ids:
                print('     跳过 %s：无有效答案' % qid)
                continue
            try:
                j = hw_save_answer(info['cookie'], course, hw, student_id, qid, ids, paper, exam)
                if j.get('code') == 200:
                    filled += 1
            except Exception as e:
                print('     补写异常 %s: %s' % (qid, str(e)[:40]))
            time.sleep(0.2)
        print('   补写提交 %d / %d 条，重新核验...' % (filled, len(bad)))
    return False


def cmd_commit(account, idx_or_id, force=False):
    """只提交不答题（要求答案已保存）。未答满默认中止，需 --force。"""
    label, allc = find_account(account)
    if not label:
        print('账号不存在: %s' % account)
        return False
    info = allc[label]
    course, hw, todo = _resolve_hw(info, idx_or_id)
    if not hw:
        if _hw_not_open(todo):
            _print_hw_not_open(todo)
        else:
            print('找不到该作业（或序号校验未通过，见上方提示）')
        return False

    ctx = _load_ctx(info, course, hw)
    d, paper, exam = ctx['detail'], ctx['paper'], ctx['exam']
    student_id = ctx['student_id']

    print('作业: %s   status=%s   absScore=%s' % (d.get('homeworkName'), d.get('status'), d.get('absScore')))
    if d.get('status') not in ('draft', 'unReview'):
        print('⚠️ 状态为 %s，可能已提交过。若要重做请先执行 redo 命令' % d.get('status'))
        return False

    # 提交前先确认答案在服务端
    q = hw_my_answers(info['cookie'], course, hw, student_id, paper, exam)
    raw = q.get('data') or []
    # 有实际内容的才算答过：选择/填空都是数组，空数组或全空串视为未答
    optmap = ctx['optmap']
    got = []
    for it in raw:
        qid = it.get('questionId')
        res = it.get('result') or []
        kids = it.get('child') or []
        answered = isinstance(res, list) and any(str(x).strip() for x in res if x is not None)
        if kids and any((k.get('result') or []) for k in kids):
            answered = True
        if qid in optmap and answered:
            got.append(it)
    total = len(ctx['optmap'])
    print('服务端已答: %d / %d 题' % (len(got), total))
    if not got:
        print('❌ 服务端无有效答案，拒绝提交空答卷')
        return False
    if len(got) < total:
        print('')
        print('❌ 中止：还有 %d 题没有有效答案，直接提交会丢分。' % (total - len(got)))
        print('   建议先用 save --auto / save 补全答案，再提交。')
        if not force:
            print('   确实要提交这份残缺答卷，请加 --force')
            return False
        print('   ⚠️ --force 已指定，继续提交残缺答卷')

    print('')
    print('④ submitHomework...')
    j = hw_submit(info['cookie'], course, hw, ctx['class_id'])
    print('   code=%s msg=%s data=%s' % (j.get('code'), str(j.get('msg') or '')[:40],
                                         json.dumps(j.get('data'), ensure_ascii=False)[:200]))

    print('')
    d2 = hw_detail(info['cookie'], course, hw)
    print('提交后: status=%s  absScore=%s  submitTime=%s'
          % (d2.get('status'), d2.get('absScore'), d2.get('submitTime')))
    for it in (d2.get('itemScoreVOList') or []):
        print('   %s: 已答 %s/%s  得分 %s/%s'
              % (it.get('itemName'), it.get('itemQuestionCount'), it.get('totalQuestionCount'),
                 it.get('itemScore'), it.get('totalScore')))
    return j.get('code') == 200


def cmd_submit(account, idx_or_id, json_file, dry=False, save_only=False, auto=False,
               force=False, wrong=None, seed=None, workers=None):
    """完整流程 = cmd_save + cmd_commit"""
    ok = cmd_save(account, idx_or_id, json_file, auto=auto, dry=dry,
                  wrong=wrong, seed=seed, workers=workers)
    if not ok or dry:
        return bool(ok)
    if save_only:
        print('')
        print('--save-only：已保存未提交。核对无误后执行 commit 单独提交。')
        return True
    print('')
    return cmd_commit(account, idx_or_id, force=force)


def _str_opt(argv, flag, default=None):
    """从 argv 里取 --flag VALUE 的字符串值"""
    if flag in argv:
        i = argv.index(flag)
        if i + 1 < len(argv):
            return argv[i + 1]
        return default
    return default


def _int_opt(argv, flag, default=0, none_if_absent=False):
    """从 argv 里取 --flag N 的整数值

    none_if_absent=True 时，未指定返回 None（用于区分「没给」和「给了 0」）
    """
    if flag in argv:
        i = argv.index(flag)
        if i + 1 < len(argv):
            try:
                return int(argv[i + 1])
            except ValueError:
                pass
        return default
    return None if none_if_absent else default


def _pos_args(argv, value_flags=()):
    """取位置参数，同时跳过带值 flag 的值。

    例：exam submit 账号 课程 --achieve 10 第三章
    → 位置参数 [课程, 第三章]，不会把 10 当成章节名。
    """
    out = []
    i = 0
    while i < len(argv):
        x = argv[i]
        if x in value_flags:
            i += 2
            continue
        if x.startswith('--'):
            i += 1
            continue
        out.append(x)
        i += 1
    return out


def usage():
    print(__doc__)


def main():
    a = sys.argv[1:]
    if not a:
        usage()
        return
    # 全局 --json：把人类可读输出收进 logs，最终输出结构化结果
    global JSON_MODE
    if '--json' in a:
        JSON_MODE = True
        a = [x for x in a if x != '--json']
        if not a:
            usage()
            return
        globals()['print'] = jprint
    cmd = a[0]
    _JSON_CMD[0] = cmd
    rc = True
    if cmd == 'import':
        label = a[1] if len(a) >= 2 and not a[1].startswith('--') else None
        rest = a[2:] if label else a[1:]
        ff = _str_opt(rest, '--from-file')
        fs = _str_opt(rest, '--from-string')
        rc = cmd_import(label, from_file=ff, from_string=fs, force=('--force' in a))
    elif cmd == 'login':
        label = a[1] if len(a) >= 2 and not a[1].startswith('--') else None
        rest = a[2:] if label else a[1:]
        rc = cmd_login(label,
                       browser=_str_opt(rest, '--browser'),
                       browser_path=_str_opt(rest, '--browser-path')
                       or _str_opt(rest, '--browser-exe'),
                       timeout=_int_opt(rest, '--timeout', 300),
                       keep_open=('--keep-open' in a),
                       headless=('--headless' in a))
    elif cmd == 'whoami':
        cmd_whoami()
    elif cmd == 'sync':
        rc = cmd_sync()
    elif cmd == 'status':
        cmd_status()
    elif cmd == 'info' and len(a) >= 2:
        rc = cmd_info(a[1])
    elif cmd == 'tree' and len(a) >= 3:
        rc = cmd_tree(a[1], a[2])
    elif cmd == 'run' and len(a) >= 3:
        video_limit = _int_opt(a, '--videos', None, none_if_absent=True)
        if video_limit is not None and video_limit < 1:
            print('--videos 必须是大于 0 的整数')
            rc = False
        elif a[2].startswith('http'):
            rc = cmd_run(a[1], a[2], dry=('--dry' in a), video_limit=video_limit)
        else:
            # 传课程名：先反查 URL 参数再刷
            lb, ac = find_account(a[1])
            if not lb:
                print('账号不存在: %s' % a[1])
                rc = False
            else:
                r = resolve_course(ac[lb]['cookie'], a[2])
                if not r:
                    print('找不到课程: %s' % a[2])
                    print('可用: python3 hike.py courses %s' % a[1])
                    rc = False
                elif not r['lib'] or not r['cls']:
                    print('该课程无法定位章节（共享课或未开放）: %s' % r['name'])
                    rc = False
                else:
                    print('课程: %s (%s)' % (r['name'], r['courseId']))
                    left = push_resources(
                        ac[lb]['cookie'], r['courseId'], r['lib'], r['cls'],
                        dry=('--dry' in a), video_limit=video_limit,
                    )
                    rc = True if ('--dry' in a) else (left == 0)
    elif cmd == 'runall' and len(a) >= 2:
        video_limit = _int_opt(a, '--videos', None, none_if_absent=True)
        if video_limit is not None and video_limit < 1:
            print('--videos 必须是大于 0 的整数')
            rc = False
        else:
            only = None
            pos = _pos_args(a[2:], ('--videos',))
            if pos:
                only = pos[0]
            rc = cmd_runall(
                a[1], dry=('--dry' in a), only=only, video_limit=video_limit,
            )
    elif cmd == 'tasks' and len(a) >= 2:
        rc = cmd_tasks(a[1]) is not None
    elif cmd == 'hwstatus' and len(a) >= 3:
        rc = cmd_hwstatus(a[1], a[2])
    elif cmd == 'history' and len(a) >= 2:
        pos = [x for x in a[2:] if not x.startswith('--')]
        rc = cmd_history(a[1], pos[0] if pos else None)
    elif cmd == 'topics' and len(a) >= 2:
        pos = [x for x in a[2:] if not x.startswith('--')]
        rc = cmd_topics(a[1], pos[0] if pos else None)
    elif cmd == 'topic' and len(a) >= 4:
        rc = cmd_topic(a[1], a[2], a[3],
                       page=_int_opt(a, '--page', 1), size=_int_opt(a, '--size', 10))
    elif cmd == 'topic-reply' and len(a) >= 4:
        content = _str_opt(a, '--content')
        if not content:
            print('用法: hike.py topic-reply <账号> <课程名> <topicId> --content "回复内容" [--force]')
            rc = False
        else:
            rc = cmd_topic_reply(a[1], a[2], a[3], content,
                                 dry=('--dry' in a),
                                 force=('--force' in a))
    elif cmd == 'task' and len(a) >= 3:
        rc = cmd_task(a[1], a[2], show_all=('--all' in a))
    elif cmd == 'hwjson' and len(a) >= 4:
        rc = cmd_hwjson_by_name(a[1], a[2], ' '.join(a[3:]))
    elif cmd == 'hwjson' and len(a) >= 3:
        rc = cmd_hwjson(a[1], a[2])
    elif cmd == 'stdanswers' and len(a) >= 3:
        title = ' '.join(a[3:]) if len(a) >= 4 else ''
        out = a[-1] if len(a) >= 5 and not a[-1].startswith('--') else None
        if out:
            title = ' '.join(a[3:-1])
        rc = cmd_stdanswers(a[1], a[2], title, out)
    elif cmd == 'stdreplace' and len(a) >= 3:
        rc = cmd_stdreplace(a[1], a[2], ' '.join(a[3:]).strip())
    elif cmd == 'answers' and len(a) >= 3:
        out = a[3] if len(a) > 3 and not a[3].startswith('--') else None
        rc = cmd_answers(a[1], a[2], out) is not None
    elif cmd == 'template' and len(a) >= 3:
        out = a[3] if len(a) > 3 and not a[3].startswith('--') else None
        rc = cmd_template(a[1], a[2], out) is not None
    elif cmd == 'scores' and len(a) >= 2:
        rc = cmd_scores(a[1], mode='all')
    elif cmd == 'elect' and len(a) >= 2:
        # 兼容旧入口：elect 等价于 exam list
        rc = exam_cmd_list(a[1])
    elif cmd == 'risk' and len(a) >= 2:
        rc = cmd_risk(a[1], a[2:])
    elif cmd == 'pump' and len(a) >= 3:
        # pump <账号> <课程名> [章节关键词]  [--dry] [--fast] [--max-fail N]
        if len(a) < 3:
            print('用法: hike.py pump <账号> <课程名> [章节关键词] [--dry] [--fast]')
            rc = False
        else:
            course = a[2]
            rest = _pos_args(a[3:], ('--max-fail',))
            chap = rest[0] if rest else None
            fast = '--fast' in a
            rc = exam_pump(
                a[1], course, chap,
                delay=(2, 3) if fast else (4, 7),
                pause_every=(999, 999) if fast else (3, 4),
                pause_sec=(0, 0) if fast else (15, 40),
                dry_run=('--dry' in a or '--dry-run' in a),
                max_fail=_int_opt(a, '--max-fail', 3),
            )
    elif cmd == 'exam' and len(a) >= 3:
        rc = cmd_exam(a[2], a[1], a[3:])
    elif cmd == 'exam' and len(a) >= 2:
        # exam 后面缺参数
        print('用法:')
        print('  python3 hike.py exam list   <账号>')
        print('  python3 hike.py exam pending <账号> <课程名>')
        print('  python3 hike.py exam verify  <账号> <课程名> [章节]')
        print('  python3 hike.py exam show   <账号> <课程名> [测试名关键词]')
        print('  python3 hike.py exam export <账号> <课程名> [测试名关键词]')
        rc = False
    elif cmd == 'courses' and len(a) >= 2:
        rc = cmd_courses(a[1], verbose=('-v' in a or '--all' in a))
    elif cmd == 'redo' and len(a) >= 3:
        rc = cmd_redo(a[1], a[2])
    elif cmd == 'save' and len(a) >= 3:
        rest = a[3:]
        pos = _pos_args(rest, ('--wrong', '--seed', '--workers'))
        rc = cmd_save(a[1], a[2], pos[0] if pos else None,
                      auto=('--auto' in a), dry=('--dry' in a),
                      wrong=_int_opt(a, '--wrong', none_if_absent=True),
                      seed=_int_opt(a, '--seed', none_if_absent=True),
                      workers=_int_opt(a, '--workers', SAVE_WORKERS))
    elif cmd == 'commit' and len(a) >= 3:
        rc = cmd_commit(a[1], a[2], force=('--force' in a))
    elif cmd == 'submit' and len(a) >= 3:
        rest = a[3:]
        pos = _pos_args(rest, ('--wrong', '--seed', '--workers'))
        rc = cmd_submit(a[1], a[2], pos[0] if pos else None,
                        dry=('--dry' in a), save_only=('--save-only' in a),
                        auto=('--auto' in a), force=('--force' in a),
                        wrong=_int_opt(a, '--wrong', none_if_absent=True),
                        seed=_int_opt(a, '--seed', none_if_absent=True),
                        workers=_int_opt(a, '--workers', SAVE_WORKERS))
    else:
        # 区分「命令不存在」和「参数不全」，避免只甩一大段帮助让人猜
        known = KNOWN_CMDS
        if cmd and cmd not in known:
            print('未知命令: %s' % cmd)
            print('可用命令: %s' % ', '.join(sorted(known)))
            print('用 python3 hike.py 查看完整用法。')
        elif cmd:
            print('命令 %s 的参数不全。' % cmd)
            print('用 python3 hike.py 查看该命令的完整用法。')
        usage()
        rc = False
    if JSON_MODE:
        json_emit(rc)
    else:
        # 非 JSON 模式也用同样的成败判断设置退出码（0=成功，1=失败），
        # 方便脚本用 $? 判断，不再出现「出错却 exit 0」
        sys.exit(0 if rc else 1)


if __name__ == '__main__':
    main()