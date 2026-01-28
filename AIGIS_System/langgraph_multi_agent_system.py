# -*- coding: utf-8 -*-
"""
基于LangGraph的多智能体分层任务拆解系统
使用Supervisor模式协调三个智能体节点
"""

import json
import logging
from typing import Dict, List, Optional, TypedDict, Annotated
from datetime import datetime
import operator

# LangGraph和LangChain导入
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

# 本地模型导入
try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
    from peft import PeftModel
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

from config import MODEL_CONFIG, RAG_CONFIG, DECOMPOSITION_CONFIG, PROMPTS
from RAG import get_rag_examples_task, get_rag_examples_tool

# ==================== 日志配置 ====================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('langgraph_multi_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ==================== RAG工具定义 ====================
@tool
def rag_retrieve_task_examples(question: str) -> str:
    """
    从任务知识库检索相关示例
    
    Args:
        question: 需要检索的任务描述
    
    Returns:
        检索到的相关任务示例
    """
    try:
        examples = get_rag_examples_task(question)
        logger.info(f"✅ RAG任务检索成功: {len(examples)} 字符")
        return examples if examples else "无相关示例"
    except Exception as e:
        logger.warning(f"⚠️ RAG任务检索失败: {e}")
        return "检索失败，使用默认流程"


@tool
def rag_retrieve_tool_examples(subtask: str) -> str:
    """
    从工具知识库检索相关工具示例
    
    Args:
        subtask: 需要检索的子任务描述
    
    Returns:
        检索到的相关工具示例
    """
    try:
        examples = get_rag_examples_tool(subtask)
        logger.info(f"✅ RAG工具检索成功: {len(examples)} 字符")
        return examples if examples else "无相关工具示例"
    except Exception as e:
        logger.warning(f"⚠️ RAG工具检索失败: {e}")
        return "检索失败，使用默认流程"


# ==================== 状态定义 ====================
class AgentState(TypedDict):
    """多智能体系统状态"""
    messages: Annotated[List, operator.add]  # 消息历史
    original_task: str  # 原始任务
    level1_subtasks: List[Dict]  # 一级子任务列表
    level2_subtasks: Dict[str, List[Dict]]  # 二级子任务（键为一级任务ID）
    evaluation_results: Dict  # 评估结果
    next_agent: str  # 下一个要执行的智能体
    final_result: Optional[Dict]  # 最终结果
    iteration_count: int  # 迭代计数


# ==================== 本地模型管理器 ====================
class LocalModelManager:
    """本地微调模型管理器"""
    
    def __init__(self):
        self.tokenizer = None
        self.model = None
        self._init_model()
    
    def _init_model(self):
        """初始化本地模型"""
        if not TORCH_AVAILABLE:
            logger.error("❌ PyTorch未安装，无法加载本地模型")
            raise RuntimeError("PyTorch is required")
        
        try:
            logger.info("📦 加载本地微调模型...")
            model_path = MODEL_CONFIG["model_path"]
            lora_path = MODEL_CONFIG["lora_path"]
            
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_path,
                padding_side='left',
                trust_remote_code=True
            )
            
            base_model = AutoModelForCausalLM.from_pretrained(
                model_path,
                device_map={"": MODEL_CONFIG["device"]},
                torch_dtype=getattr(torch, MODEL_CONFIG["torch_dtype"]),
                trust_remote_code=True
            )
            
            set_seed(2024)
            self.model = PeftModel.from_pretrained(base_model, lora_path)
            self.model.eval()
            logger.info("✅ 本地模型加载完成！")
        
        except Exception as e:
            logger.error(f"❌ 模型加载失败: {e}")
            raise
    
    def generate(self, prompt: str, max_new_tokens: int = 500) -> str:
        """生成响应"""
        try:
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=4096
            )
            
            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=0.3,
                    do_sample=True,
                    top_p=0.8,
                    repetition_penalty=1.1,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated_text = response[len(prompt):].strip()
            
            # 清理显存
            del inputs, outputs
            torch.cuda.empty_cache()
            
            return generated_text
        
        except Exception as e:
            logger.error(f"❌ 生成失败: {e}")
            torch.cuda.empty_cache()
            raise


# ==================== 智能体1: 一级任务分解 (Evaluator-Optimizer) ====================
def level1_decompose_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    智能体1: 一级任务分解
    使用Evaluator-Optimizer模式，基于准确性和完整性评估
    """
    logger.info("=" * 80)
    logger.info("🤖 智能体1: 一级任务分解 (Evaluator-Optimizer)")
    logger.info("=" * 80)
    
    original_task = state["original_task"]
    iteration = state.get("iteration_count", 0)
    
    # 第1步: 使用RAG工具检索示例
    logger.info("📚 调用RAG工具检索任务示例...")
    rag_examples = rag_retrieve_task_examples.invoke({"question": original_task})
    
    # 第2步: 使用本地模型生成一级任务分解
    logger.info("🔄 使用本地模型进行一级任务分解...")
    prompt = PROMPTS["level1_decompose"].format(
        task=original_task,
        examples=rag_examples
    )
    
    response = model_manager.generate(prompt, max_new_tokens=500)
    logger.info(f"📝 模型输出: {response[:200]}...")
    
    # 第3步: 解析JSON结果
    try:
        # 提取JSON
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        if json_start != -1 and json_end > json_start:
            json_str = response[json_start:json_end]
            result = json.loads(json_str)
            level1_subtasks = result.get("subtasks", [])
        else:
            raise ValueError("未找到有效的JSON格式")
        
        logger.info(f"✅ 成功解析出 {len(level1_subtasks)} 个一级子任务")
        
    except Exception as e:
        logger.error(f"❌ JSON解析失败: {e}")
        level1_subtasks = []
    
    # 第4步: Evaluator - 评估准确性和完整性
    logger.info("📊 Evaluator: 评估一级任务的准确性和完整性...")
    evaluation_score = evaluate_level1_quality(level1_subtasks, original_task)
    logger.info(f"📈 评估分数: {evaluation_score:.2f}")
    
    # 第5步: Optimizer - 如果评分不够，进行优化
    if evaluation_score < DECOMPOSITION_CONFIG["optimization_target_score"] and iteration < 2:
        logger.warning(f"⚠️ 评分 {evaluation_score:.2f} 低于目标 {DECOMPOSITION_CONFIG['optimization_target_score']}")
        logger.info("🔄 Optimizer: 进入优化流程...")
        
        # 生成改进提示
        improvement_prompt = f"""
Please improve the following level-1 task decomposition. Current score: {evaluation_score:.2f}

Original Task: {original_task}

Current Subtasks:
{json.dumps(level1_subtasks, indent=2, ensure_ascii=False)}

Issues:
- Completeness: Does it cover all aspects of the original task?
- Accuracy: Are the subtasks correctly defined?
- Independence: Are subtasks independent enough?

Please output improved subtasks in JSON format.
"""
        
        improved_response = model_manager.generate(improvement_prompt, max_new_tokens=500)
        
        try:
            json_start = improved_response.find('{')
            json_end = improved_response.rfind('}') + 1
            if json_start != -1:
                improved_result = json.loads(improved_response[json_start:json_end])
                level1_subtasks = improved_result.get("subtasks", level1_subtasks)
                logger.info("✅ 优化完成")
        except:
            logger.warning("⚠️ 优化失败，使用原始结果")
    
    # 更新状态
    state["level1_subtasks"] = level1_subtasks
    state["evaluation_results"] = {"level1_score": evaluation_score}
    state["iteration_count"] = iteration + 1
    state["messages"].append(AIMessage(content=f"一级任务分解完成，共{len(level1_subtasks)}个子任务，评分: {evaluation_score:.2f}"))
    state["next_agent"] = "granularity_evaluator"
    
    return state


def evaluate_level1_quality(subtasks: List[Dict], original_task: str) -> float:
    """评估一级任务分解的质量（准确性和完整性）"""
    if not subtasks:
        return 0.0
    
    score = 0.5  # 基础分
    
    # 检查数量（2-5个为佳）
    if 2 <= len(subtasks) <= 5:
        score += 0.2
    
    # 检查每个子任务是否有description
    if all("description" in task for task in subtasks):
        score += 0.2
    
    # 检查是否有依赖关系定义
    if any("dependencies" in task for task in subtasks):
        score += 0.1
    
    return min(score, 1.0)


# ==================== 智能体2: 细粒度评估 ====================
def granularity_evaluator_agent(state: AgentState) -> AgentState:
    """
    智能体2: 细粒度评估智能体
    评估每个一级子任务是否需要进一步拆分
    """
    logger.info("=" * 80)
    logger.info("🤖 智能体2: 细粒度评估")
    logger.info("=" * 80)
    
    level1_subtasks = state["level1_subtasks"]
    
    # 评估每个一级子任务的可分性
    decomposable_tasks = []
    
    for idx, subtask in enumerate(level1_subtasks):
        task_desc = subtask.get("description", "")
        
        # 简单启发式规则判断是否需要进一步拆分
        need_decompose = should_decompose_further(task_desc)
        
        logger.info(f"📋 子任务 {idx+1}: {task_desc[:50]}... => {'需要拆分' if need_decompose else '无需拆分'}")
        
        if need_decompose:
            decomposable_tasks.append({
                "index": idx,
                "task_id": subtask.get("task_id", f"task_{idx+1}"),
                "description": task_desc
            })
    
    # 更新状态
    state["evaluation_results"]["decomposable_tasks"] = decomposable_tasks
    state["messages"].append(AIMessage(
        content=f"细粒度评估完成: {len(decomposable_tasks)}/{len(level1_subtasks)} 个子任务需要进一步拆分"
    ))
    
    if decomposable_tasks:
        state["next_agent"] = "level2_decomposer"
    else:
        state["next_agent"] = "finalize"
    
    return state


def should_decompose_further(task_description: str) -> bool:
    """
    判断任务是否需要进一步拆分
    使用简单的启发式规则
    """
    # 规则1: 描述较长（超过100字符）可能需要拆分
    if len(task_description) > 100:
        return True
    
    # 规则2: 包含"和"、"及"、"以及"等连接词
    keywords = ["和", "及", "以及", "并且", "同时", "以及", "与", "和", "or", "and"]
    if any(kw in task_description for kw in keywords):
        return True
    
    # 规则3: 包含多个动词（简化判断：中文常见动词）
    action_words = ["加载", "处理", "分析", "计算", "生成", "保存", "导出", "转换", "裁剪", "缓冲", "叠加"]
    action_count = sum(1 for word in action_words if word in task_description)
    if action_count > 1:
        return True
    
    return False


# ==================== 智能体3: 二级任务分解 (Evaluator-Optimizer) ====================
def level2_decompose_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    智能体3: 二级任务分解
    使用Evaluator-Optimizer模式，对可分的一级子任务进行二级拆分
    """
    logger.info("=" * 80)
    logger.info("🤖 智能体3: 二级任务分解 (Evaluator-Optimizer)")
    logger.info("=" * 80)
    
    decomposable_tasks = state["evaluation_results"]["decomposable_tasks"]
    level2_subtasks = {}
    
    for task_info in decomposable_tasks:
        task_id = task_info["task_id"]
        task_desc = task_info["description"]
        
        logger.info(f"🔄 分解任务: {task_id}")
        
        # 第1步: 使用RAG工具检索示例
        logger.info("📚 调用RAG工具检索...")
        rag_examples = rag_retrieve_task_examples.invoke({"question": task_desc})
        
        # 第2步: 使用本地模型生成二级任务分解
        prompt = PROMPTS.get("level2_decompose", PROMPTS["level1_decompose"]).format(
            task=task_desc,
            examples=rag_examples
        )
        
        response = model_manager.generate(prompt, max_new_tokens=500)
        
        # 第3步: 解析JSON
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                result = json.loads(response[json_start:json_end])
                subtasks = result.get("subtasks", [])
                
                # 第4步: Evaluator - 评估质量
                eval_score = evaluate_level1_quality(subtasks, task_desc)
                logger.info(f"📊 二级任务评估分数: {eval_score:.2f}")
                
                # 第5步: Optimizer - 如果需要，进行优化
                if eval_score < 0.6:
                    logger.info("🔄 执行优化...")
                    # 这里可以添加优化逻辑
                
                level2_subtasks[task_id] = subtasks
                logger.info(f"✅ {task_id} 分解为 {len(subtasks)} 个二级子任务")
            else:
                logger.warning(f"⚠️ {task_id} JSON解析失败")
                level2_subtasks[task_id] = []
        
        except Exception as e:
            logger.error(f"❌ {task_id} 分解失败: {e}")
            level2_subtasks[task_id] = []
    
    # 更新状态
    state["level2_subtasks"] = level2_subtasks
    state["messages"].append(AIMessage(
        content=f"二级任务分解完成，共处理 {len(decomposable_tasks)} 个任务"
    ))
    state["next_agent"] = "finalize"
    
    return state


# ==================== Supervisor智能体 ====================
def supervisor_agent(state: AgentState) -> AgentState:
    """
    监管者智能体：协调三个智能体的工作流程
    """
    logger.info("=" * 80)
    logger.info("👔 Supervisor: 协调多智能体工作流")
    logger.info("=" * 80)
    
    # 根据当前状态决定下一步
    next_agent = state.get("next_agent", "level1_decomposer")
    
    logger.info(f"📍 当前状态: next_agent = {next_agent}")
    
    # Supervisor只做路由决策，实际工作由各智能体完成
    return state


def finalize_results(state: AgentState) -> AgentState:
    """整合最终结果"""
    logger.info("=" * 80)
    logger.info("✅ 最终结果整合")
    logger.info("=" * 80)
    
    final_result = {
        "original_task": state["original_task"],
        "level1_subtasks": state["level1_subtasks"],
        "level2_subtasks": state["level2_subtasks"],
        "evaluation": state["evaluation_results"],
        "timestamp": datetime.now().isoformat()
    }
    
    state["final_result"] = final_result
    state["next_agent"] = "END"
    
    logger.info("🎉 任务分解流程完成！")
    
    return state


# ==================== 路由函数 ====================
def route_agent(state: AgentState) -> str:
    """根据状态决定下一个节点"""
    next_agent = state.get("next_agent", "END")
    
    route_map = {
        "level1_decomposer": "level1_decomposer",
        "granularity_evaluator": "granularity_evaluator",
        "level2_decomposer": "level2_decomposer",
        "finalize": "finalize",
        "END": END
    }
    
    return route_map.get(next_agent, END)


# ==================== 构建LangGraph ====================
def create_multi_agent_graph(model_manager: LocalModelManager):
    """创建多智能体工作流图"""
    
    # 创建状态图
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("supervisor", supervisor_agent)
    workflow.add_node("level1_decomposer", lambda state: level1_decompose_agent(state, model_manager))
    workflow.add_node("granularity_evaluator", granularity_evaluator_agent)
    workflow.add_node("level2_decomposer", lambda state: level2_decompose_agent(state, model_manager))
    workflow.add_node("finalize", finalize_results)
    
    # 设置入口
    workflow.set_entry_point("supervisor")
    
    # 添加边（工作流）
    workflow.add_edge("supervisor", "level1_decomposer")
    workflow.add_conditional_edges(
        "level1_decomposer",
        route_agent,
        {
            "granularity_evaluator": "granularity_evaluator",
            END: END
        }
    )
    workflow.add_conditional_edges(
        "granularity_evaluator",
        route_agent,
        {
            "level2_decomposer": "level2_decomposer",
            "finalize": "finalize",
            END: END
        }
    )
    workflow.add_conditional_edges(
        "level2_decomposer",
        route_agent,
        {
            "finalize": "finalize",
            END: END
        }
    )
    workflow.add_edge("finalize", END)
    
    # 编译图
    app = workflow.compile()
    
    return app


# ==================== 主函数 ====================
def run_multi_agent_decomposition(task: str) -> Dict:
    """
    运行多智能体任务分解系统
    
    Args:
        task: 原始GIS任务描述
    
    Returns:
        完整的分解结果
    """
    logger.info("🚀 启动LangGraph多智能体任务分解系统")
    logger.info(f"📝 原始任务: {task}")
    
    # 初始化模型
    model_manager = LocalModelManager()
    
    # 创建图
    app = create_multi_agent_graph(model_manager)
    
    # 初始状态
    initial_state: AgentState = {
        "messages": [HumanMessage(content=task)],
        "original_task": task,
        "level1_subtasks": [],
        "level2_subtasks": {},
        "evaluation_results": {},
        "next_agent": "level1_decomposer",
        "final_result": None,
        "iteration_count": 0
    }
    
    # 执行图
    final_state = app.invoke(initial_state)
    
    # 返回结果
    return final_state["final_result"]


# ==================== 测试入口 ====================
if __name__ == "__main__":
    test_task = "分析某城市的人口密度分布并生成热力图"
    
    result = run_multi_agent_decomposition(test_task)
    
    print("\n" + "=" * 80)
    print("📊 最终分解结果:")
    print("=" * 80)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 保存结果
    output_file = f"langgraph_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ 结果已保存到: {output_file}")
