# 基于执行反馈的GIS工具参数智能填写 — 系统流程图

## 1. 总体流程

```
                              ┌───────────────────────┐
                              │  输入: flattened.json  │
                              │  + ts_output.json      │
                              └──────────┬────────────┘
                                         │
                                         ▼
                              ┌───────────────────────┐
                              │  main()               │
                              │  ├─ init_model()      │
                              │  ├─ init_rag()        │
                              │  ├─ load_tool_library()│
                              │  └─ init_qgis()       │
                              └──────────┬────────────┘
                                         │
                              ┌──────────▼────────────┐
                              │  for each subtask:     │◄──────────────────────┐
                              │  process_subtask_with  │                       │
                              │  _feedback()           │                       │
                              └──────────┬────────────┘                       │
                                         │                                     │
                                         ▼                                     │
                    ┌────────────────────────────────────┐                     │
                    │       FEEDBACK LOOP (per subtask)  │                     │
                    │       max 4 attempts (0 + 3 retry) │                     │
                    │                                    │                     │
                    │  ┌──────────────────────────────┐  │                     │
                    │  │       see detail below       │──┼─────────────────────┤
                    │  └──────────────────────────────┘  │                     │
                    │                                    │                     │
                    └────────────────┬───────────────────┘                     │
                                     │                                         │
                                     ▼                                         │
                              ┌──────────┐                                    │
                              │ success? │                                    │
                              └────┬─────┘                                    │
                                   │                                           │
                       ┌───────────┼───────────┐                              │
                       │           │           │                              │
                       ▼           ▼           ▼                              │
                   ┌──────┐  ┌─────────┐  ┌─────────┐                        │
                   │ 成功  │  │ 重试<3  │  │ 重试=3  │                        │
                   │ 记录  │  │ 构建反馈│  │ 标记失败│                        │
                   │ →下一个│  │ 提示词  │──┤ →下一个 │                        │
                   └──────┘  └────┬────┘  └─────────┘                        │
                                  │                                           │
                                  └───────────────────────────────────────────┘

                              ┌──────────▼────────────┐
                              │  process_task()       │
                              │  输出: name_parameters │
                              │  _feedback.json        │
                              └───────────────────────┘
```

## 2. 反馈闭环详细流程

```
                    ┌─────────────────────────────────┐
                    │ process_subtask_with_feedback() │
                    └───────────────┬─────────────────┘
                                    │
                    ┌───────────────▼─────────────────┐
                    │ Step 1: 工具ID查找                │
                    │ get_tool_id_and_params()         │
                    │ displayName → tool_id            │
                    │ 如 "Raster calculator"           │
                    │    → "native:rastercalc"          │
                    └───────────────┬─────────────────┘
                                    │
                    ┌───────────────▼─────────────────┐
                    │ Step 2: RAG检索                  │
                    │ retrieve_parameter_examples()    │
                    │ ├─ Milvus search(Subtask_dense)  │
                    │ │  + filter: Tool == "tool_name" │
                    │ ├─ 召回10个候选                   │
                    │ └─ BGE Rerank → top_k 个示例     │
                    │ 返回: (examples[], example_keys) │
                    └───────────────┬─────────────────┘
                                    │
         ┌──────────────────────────┼──────────────────────────┐
         │          attempt = 0     │     attempt = 1,2,3      │
         │          (首次生成)       │     (反馈重试)            │
         ▼                          ▼                          │
┌─────────────────────┐  ┌─────────────────────────────────┐  │
│ build_initial_      │  │ build_feedback_prompt()         │  │
│ prompt()            │  │ ├─ extract_last_error_line()    │  │
│                     │  │ ├─ match_error() → rule base    │  │
│ Prompt结构:          │  │ │                               │  │
│ ##1 参数定义(过滤)    │  │ Prompt结构:                     │  │
│ ##2 任务上下文        │  │ ##1 参数定义(过滤)               │  │
│ ##3 参考示例          │  │ ##2 任务上下文                   │  │
│ ##4 推理步骤A→B→C    │  │ ##3 参考示例                     │  │
│ ##5 输出{            │  │ ##4 错误分析 ← 关键差异           │  │
└────────┬────────────┘  │ ##5 推理步骤A→B→C→D             │  │
         │               │ ##6 输出{                        │  │
         │               └──────────────┬──────────────────┘  │
         └──────────────────────────────┘                     │
                         │                                    │
                         ▼                                    │
         ┌───────────────────────────────┐                    │
         │ generate_parameters_from      │                    │
         │ _prompt()                     │                    │
         │ ├─ tokenize(prompt)           │                    │
         │ ├─ model.generate()           │                    │
         │ ├─ decode response            │                    │
         │ └─ parse_json_parameters()    │                    │
         └───────────────┬───────────────┘                    │
                         │                                    │
                         ▼                                    │
         ┌───────────────────────────────┐                    │
         │ JSON parse success?            │                   │
         └──────┬────────────┬───────────┘                    │
                │ yes        │ no                             │
                ▼            ▼                                │
         ┌──────────┐ ┌──────────────┐                       │
         │ 用户确认  │ │ error_history │                      │
         │ Y/M/S    │ │ .append()    │                       │
         └──┬──┬───┘ │ continue     │───────────────────────▶│
            │  │     └──────────────┘                        │
            │  │                                              │
      Y     │  M=修改          S=跳过                          │
      │     │  │               │                              │
      │     │  ▼               ▼                              │
      │     │ ┌─────────────────────┐ ┌──────────┐           │
      │     │ │build_user_modifi-   │ │ return   │           │
      │     │ │cation_prompt()      │ │ {skipped:│           │
      │     │ │→ 重新生成 → 再次确认│ │  true}   │──────────▶│
      │     │ └─────────────────────┘ └──────────┘           │
      │     │                                                 │
      ▼     ◄─────────────────────────────────────────────────┘
┌──────────────────────┐
│ prepare_params_for   │
│ _execution()         │
│ 数组["dem.tif"]→     │
│ 标量"dem.tif"        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ execute_with_        │
│ feedback_check()     │
│ processing.run(      │
│   tool_id, params)   │
└──────────┬───────────┘
           │
     ┌─────┴─────┐
     │           │
     ▼           ▼
 ┌──────┐  ┌──────────────────────────────┐
 │ 成功  │  │ 失败                          │
 │ break│  │ ├─ 提取最后一行错误              │
 │      │  │ ├─ match_error() → 规则库匹配   │
 │      │  │ ├─ error_history.append({     │
 │      │  │  │    category, explanation,   │
 │      │  │  │    fix_guidance, raw_error  │
 │      │  │  │   })                        │
 │      │  │ └─ 检查 attempt 次数            │
 │      │  │     ├─ <3 → 回到循环顶部       │──▶
 │      │  │     └─ =3 → break (标记失败)   │
 └──────┘  └──────────────────────────────┘
           │
           ▼
┌──────────────────────┐
│ 构建最终结果           │
│ {id, subtask, tool,  │
│  tool_id, parameters,│
│  execution_success,  │
│  attempts,           │
│  error_history}      │
└──────────────────────┘
```

## 3. 错误规则库匹配流水线

```
Raw Exception from processing.run()
│
│  _core.QgsProcessingException: Error parsing formula.
│  Traceback (most recent call last):
│    File "processing.py", line 123, in run
│  ...
│
▼
┌─────────────────────────────┐
│ extract_last_error_line()   │  ← error_rules.py:229
│ 取最后一行非空字符串          │
│ "Error parsing formula"     │
└─────────────┬───────────────┘
              │
              ▼
┌─────────────────────────────┐
│ match_error()               │  ← error_rules.py:194
│ 按优先级遍历 25 条规则        │
└─────────────┬───────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────┐
│ 规则列表 (ordered by specificity, first match wins)       │
│                                                          │
│  1. r"Error parsing formula|..."                         │
│     → Category:      "Expression Syntax Error"           │
│     → Explanation:   "The QGIS expression engine cannot  │
│                       parse the formula..."               │
│     → Fix Guidance:  "Check and fix the EXPRESSION       │
│                       syntax: ensure all field references │
│                       use double quotes like \"band@1\"..."│
│                                                          │
│  2. r"Unknown variable|Cannot find field|..."             │
│  3. r"Cannot evaluate expression|Division by zero"        │
│  ...                                                     │
│  22. r"cannot.*multi.band|wrong number of bands"         │
│  ...                                                     │
│  25. r".*"  ← fallback (catch-all)                       │
│     → Category:      "QGIS Processing Execution Error"   │
└──────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────┐
│ 匹配结果注入到反馈提示词      │
│                             │
│ ## 4. Error Analysis        │
│ Error Message:   <raw>      │
│ Error Category:  <category> │
│ Error Explanation:          │
│   <explanation>             │
│ Fix Guidance:               │
│   <fix_guidance>            │
└─────────────────────────────┘
```

## 4. 提示词设计对比

```
┌─────────────────────────────────────────────────────────────────┐
│                    初始提示词 vs 反馈提示词                        │
├────────────────────────────┬────────────────────────────────────┤
│  build_initial_prompt()    │  build_feedback_prompt()            │
│  (首次生成)                 │  (执行失败后重试)                    │
├────────────────────────────┼────────────────────────────────────┤
│                            │                                    │
│  ##1 Parameter Definitions │  ##1 Parameter Definitions          │
│  (example_keys 过滤)       │  (example_keys 过滤)                │
│                            │                                    │
│  ##2 Task Context          │  ##2 Task Context                   │
│  ├─ Overall Goal           │  ├─ Overall Goal                    │
│  └─ Current Subtask        │  └─ Current Subtask                 │
│                            │                                    │
│  ##3 Reference Example     │  ##3 Reference Example              │
│                            │                                    │
│  (无对应)                   │  ##4 Error Analysis  ← 新增        │
│                            │  ├─ Previous (FAILED) Output        │
│                            │  ├─ Error Message                   │
│                            │  ├─ Error Category                  │
│                            │  ├─ Error Explanation               │
│                            │  └─ Fix Guidance                    │
│                            │                                    │
│  ##4 Step-by-Step Reasoning│  ##5 Step-by-Step Reasoning         │
│  ├─ Step A: 确定参数keys    │  ├─ Step A: 理解错误原因 ← 变化     │
│  ├─ Step B: 确定参数值      │  ├─ Step B: 确定参数keys            │
│  │  ├─ File path: [ ]      │  ├─ Step C: 确定修正值              │
│  │  ├─ Numeric: copy示例   │  │  ├─ 被Fix Guidance点名→按指导修改│
│  │  ├─ Expression: 构造    │  │  ├─ File path: 实际文件名        │
│  │  └─ Enum: copy示例      │  │  ├─ Expression: 检查语法        │
│  └─ Step C: 自检           │  │  └─ 其他: 保持不变               │
│                            │  └─ Step D: 自检                    │
│                            │                                    │
│  ##5 Output {              │  ##6 Output {                      │
└────────────────────────────┘                                    │
```

## 5. 数据流总览

```
                    ┌─────────────┐
                    │ flattened   │  原始任务 + 子任务列表
                    │ .json       │
                    └──────┬──────┘
                           │
                    ┌──────┴──────┐
                    │ ts_output   │  每个子任务选中的工具名
                    │ .json       │
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
              ▼            ▼            ▼
        ┌─────────┐ ┌──────────┐ ┌──────────┐
        │ RAG     │ │ 工具库    │ │ QGIS     │
        │ Milvus  │ │ qgis_    │ │ headless │
        │ 知识库   │ │ tools_   │ │ 执行环境  │
        │         │ │ filtered │ │          │
        │ 参数填  │ │ .json    │ │ process- │
        │ 写案例  │ │          │ │ ing.run()│
        └────┬────┘ └────┬─────┘ └────┬─────┘
             │           │            │
             ▼           ▼            │
        ┌─────────────────────────┐  │
        │  LLM (Llama-3.1-8B)     │  │
        │  ├─ 初始提示词 → 参数生成 │  │
        │  ├─ 用户确认            │  │
        │  └─ 反馈提示词 → 重生成  │  │
        └────────────┬────────────┘  │
                     │               │
                     ▼               ▼
              ┌──────────────────────────┐
              │  QGIS Execution          │
              │  processing.run(id, p)   │
              └──────────────┬───────────┘
                             │
                    ┌────────┴────────┐
                    │                 │
                    ▼                 ▼
              ┌──────────┐    ┌──────────────┐
              │ Success  │    │ Failure       │
              │ → 记录   │    │ → 错误提取     │
              │ → 下一个 │    │ → 规则匹配     │
              └──────────┘    │ → 反馈提示词   │
                              │ → 重新生成 ──┐│
                              └──────────────┘│
                                              │
                              ┌───────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ name_parameters  │
                    │ _feedback.json   │
                    │ {                │
                    │   results: [{    │
                    │     parameters,  │
                    │     execution_   │
                    │     success,     │
                    │     attempts,    │
                    │     error_history│
                    │   }]             │
                    │ }                │
                    └──────────────────┘
```
