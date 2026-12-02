# 接口参考

> zhihuishu_tools · 逆向接口与流程

[← 返回 README](../README.md) · [命令](COMMANDS.md) · [接口](API.md) · [踩坑](PITFALLS.md)

## 目录

- [两种题型（重要）](#两种题型重要)
- [作业提交的完整流程（2026-10 实测）](#作业提交的完整流程2026-10-实测)
- [核心接口（逆向结果）](#核心接口逆向结果)
- [课程数据](#课程数据)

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

## 作业提交的完整流程（2026-10 实测）

```text
① examInit          建立作答会话   ← 不调则答案不落库
② saveAnswer × N    逐题保存        result 为 optionId 数组
③ examAnswersQuery  验证落库        ← 必须带 studentId，否则恒返回 []
④ submitHomework    提交            ← 只需 homeworkId + classId + courseId + term
```

### 判分真假的关键

**只看 `absScore` / `itemScoreVOList`，不要信接口返回码。**

`score` 字段是**试卷满分**（恒为 100），不是得分。
`batchSaveExamAnswers` 返回 `200/data=true` 但**不写入**，是假成功，已从代码移除。

## 核心接口（逆向结果）


### 待办作业列表

```http
GET /student-course/stu/todo/findNoFinishTaskTotal?keyword=&type=&pageNum=1&pageSize=100
```

### 作业详情

```http
POST /student-homework/homeworkStudent/getStudentHomeworkDetail
Body: {"term":20271,"courseId":"...","homeworkId":"...","groupId":""}
→ stuName / classId / status / absScore / submitTime / selectQuestionVO{paperId,examId}
```

### 试卷题目

```http
POST /student-homework/homeworkStudentExam/queryExamInfo
Body: {term, courseId, homeworkId, examId, paperId, groupId}
```

### 标准答案（关键）

```http
POST /question-base-platform/paperSolidification/findSolidifyList
Body: {"ids":["<examId>"], "isNeedAnswer":true, "isNeedAnswerAnalysis":true,
       "courseId":"...", "term":20271}
→ paperContent.groupList[].questList[].optionList[] 中 isCorrect=1 即正确答案
```

### 单题保存

```http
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

```http
POST /student-homework/homeworkStudentExam/examAnswersQuery
Body: {"homeworkId","studentId","paperId","examId","courseId","term"}
→ data[] 每题的 result 和 answerScore
```

**漏掉 `studentId` 会恒返回空数组**，这是之前一直验证不了的坑。

### 提交

```http
POST /student-homework/homeworkReview/submitHomework
Body: {"homeworkId","classId","courseId","term":20271}
```

只有这 4 个字段。传 `paperId`/`examId` 会导致提交无效。

### 申请重做（需老师批准）

```http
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

```http
POST /student-course/study/student/record/report
Body: courseId, resourceId, startWatchTime, endWatchTime,
      startDate, endDate, studyTotalTime, clientType
```

服务端按 `studyTotalTime` 累加。

```http
GET /student-course/study/student/resource/detail
→ endWatchTime / completeRate / duration / isFinished
```

```http
POST /student-course/study/student/resource/queryTree
Body: {"libraryFolderId","classId","courseId","term":20271}
```

## 课程数据

课程、班级、章节和作业 ID 全部从平台接口动态读取，脚本不再内置任何账号相关课程信息。
