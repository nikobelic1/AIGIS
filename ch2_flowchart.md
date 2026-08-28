# 第二章 GIS复杂任务智能分解方法 —— 执行流程图

```mermaid
flowchart TB
    %% ==================== 样式定义 ====================
    classDef inputStyle fill:#d5f5d0,stroke:#4caf50,stroke-width:2.5px
    classDef outputStyle fill:#a5d6a7,stroke:#2e7d32,stroke-width:3px
    classDef cylStyle fill:#bbdefb,stroke:#1565c0
    classDef stepStyle fill:#f5f5f5,stroke:#616161
    classDef modelStyle fill:#ffe0b2,stroke:#e65100
    classDef judgeStyle fill:#e8daef,stroke:#8e44ad
    classDef mergeStyle fill:#b3e5fc,stroke:#0277bd
    classDef kbStyle fill:#fff9c4,stroke:#f9a825

    %% ================================================================
    %% 阶段一：语料准备与知识增强（离线构建）
    %% 对应论文 2.1 + 2.2.1 + 2.2.2 节
    %% ================================================================
    subgraph OFFLINE["<b>阶段一：语料准备与知识增强（离线一次性构建）</b>"]
        direction LR

        %% ---- 2.1 GIS任务分解语料生成 ----
        subgraph SEC21["<b>2.1 语料生成</b>"]
            direction LR
            src[("GIS教材<br/>QGIS文档")]:::cylStyle
            s1["手工构建<br/>典型案例<br/>39条"]:::stepStyle
            s2["GPT-4o<br/>多轮迭代生成<br/>4492条"]:::stepStyle
            s3["自动校验<br/>人工抽检<br/>去重筛选"]:::stepStyle
            kb1[("GIS任务分解<br/>语料库<br/>3538条")]:::kbStyle
            src --> s1 --> s2 --> s3 --> kb1
        end

        %% ---- 2.2.1 小模型微调 ----
        subgraph SEC221["<b>2.2.1 小模型微调</b>"]
            direction TB
            s4["对话格式转换<br/>Tokenizer<br/>Label Masking"]:::stepStyle
            s5["LoRA微调训练<br/>Phi-3-Small<br/>r=16 α=32<br/>交叉熵损失"]:::modelStyle
            m1[("微调后模型<br/>Phi-3-Small<br/>-LoRA")]:::modelStyle
            s4 --> s5 --> m1
        end

        %% ---- 2.2.2 知识库构建 ----
        subgraph SEC222["<b>2.2.2 知识库构建</b>"]
            direction TB
            s6["文本向量化<br/>embedding-3-small<br/>dim=1536"]:::stepStyle
            s7["数据库模式设计<br/>Task/SubTasks<br/>/Content字段<br/>密集向量索引"]:::stepStyle
            vdb[("Milvus向量数据库<br/>GIS任务分解知识库")]:::cylStyle
            s6 --> s7 --> vdb
        end

        kb1 --> s4
        kb1 --> s6
    end

    %% ================================================================
    %% 阶段二：GIS复杂任务层级分解推理（在线执行）
    %% 对应论文 2.2.2(检索) + 2.2.3(协同) + 2.3(层级分解) 节
    %% ================================================================
    subgraph ONLINE["<b>阶段二：GIS复杂任务层级分解推理（在线逐任务执行）</b>"]
        direction TB

        %% ---- 输入 ----
        input(["<b>用户输入GIS复杂任务</b><br/>具备三级层级结构<br/>需≥5个GIS工具协同完成"]):::inputStyle

        %% ---- 2.2.2 两阶段知识检索 ----
        subgraph RETRIEVAL["<b>2.2.2 两阶段知识检索</b>"]
            direction TB
            r1["向量化编码<br/>embedding-3-small"]:::stepStyle
            r2["<b>第一阶段：密集向量检索</b><br/>Task字段余弦相似度<br/>精确最近邻 Top-5"]:::stepStyle
            r3["<b>第二阶段：跨编码器重排序</b><br/>BGE-reranker-v2-m3<br/>Content联合语义编码<br/>输出相关性得分 [0,1]"]:::stepStyle
            r4[("检索案例<br/>Top-1最相关<br/>含Task+SubTasks")]:::cylStyle
            r1 --> r2 --> r3 --> r4
        end

        %% ---- 2.2.3 微调+RAG协同推理 ----
        subgraph COLLAB["<b>2.2.3 微调+RAG协同</b>"]
            direction TB
            p1["提示词模板拼接<br/>任务描述 + 检索案例<br/>+ 子任务生成约束"]:::stepStyle
            p2["<b>微调模型协同推理</b><br/>微调内化知识→理解任务意图<br/>检索案例→提供场景参照<br/>二者互补抑制幻觉"]:::modelStyle
            p1 --> p2
        end

        %% ---- 2.3 层级分解 ----
        subgraph HIERARCHY["<b>2.3 层级任务分解</b>"]
            direction TB
            l1[("一级分解结果<br/>覆盖完整工作流的<br/>子任务阶段列表")]:::kbStyle
            judge{"<b>子任务粒度评估</b><br/>检索相关性s≥τ=0.60?<br/>微调模型二分类判定<br/>仅输出 YES/NO"}:::judgeStyle
            l2a["<b>二级任务分解</b><br/>检索案例<br/>+一级分解上下文<br/>+二级分解提示词<br/>+微调模型推理"]:::modelStyle
            l2b[("二级细化子任务<br/>可执行粒度的<br/>GIS操作单元")]:::kbStyle
            keep[("直接保留<br/>已具备可执行粒度")]:::cylStyle
            merge["汇总所有子任务<br/>按GIS工作流<br/>执行顺序排列"]:::mergeStyle

            l1 -->|"逐个子任务"| judge
            judge -->|"YES 继续分解"| l2a --> l2b
            judge -->|"NO 粒度合适"| keep
            l2b --> merge
            keep --> merge
        end

        %% ---- 输出 ----
        output(["<b>GIS子任务序列</b><br/>可直接映射到工具执行的<br/>可执行子任务单元列表"]):::outputStyle

        %% ---- 在线阶段内部连接 ----
        input --> r1
        input --> p1
        r4 -->|"检索案例注入"| p1
        p2 --> l1
        merge --> output
    end

    %% ============ 跨阶段连接：离线产物 → 在线使用 ============
    m1 -.->|"<b>加载微调权重</b>"| p2
    vdb -.->|"<b>向量检索查询</b>"| r2
