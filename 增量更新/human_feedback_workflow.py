# -*- coding: utf-8 -*-
"""
人工反馈参数生成与知识库更新工作流
主程序：参数生成 → 人工反馈 → 格式校验 → 知识库更新
"""

import json
import logging
import os
import torch
from datetime import datetime
from typing import Dict, Any, Optional, List
from transformers import AutoModelForCausalLM, AutoTokenizer
from pymilvus import MilvusClient, AnnSearchRequest, Function, FunctionType
from openai import OpenAI
from sentence_transformers import CrossEncoder

from config import MODEL_CONFIG, DATA_CONFIG, PROMPTS, LOGGING_CONFIG, MILVUS_CONFIG, OPENAI_CONFIG
from data_validator import validate_and_fix
from milvus_updater import MilvusUpdater

# 配置日志
logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG["level"]),
    format=LOGGING_CONFIG["format"],
    handlers=[
        logging.FileHandler(LOGGING_CONFIG["log_file"]),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ParameterGeneratorWorkflow:
    """参数生成与知识库更新工作流"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.tools_library = None
        self.milvus_updater = None
        self.rag_client = None  # RAG 检索客户端
        self.openai_client = None  # OpenAI 客户端（用于向量嵌入）
        self.bge_reranker = None  # BGE 重排序器
        self.output_dir = DATA_CONFIG["output_dir"]
        
        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)
        
        self._init_model()
        self._load_tools_library()
        self._init_rag()  # 初始化 RAG 检索
        self._init_milvus()
    
    def _init_model(self):
        """初始化LLM模型"""
        try:
            logger.info("=" * 80)
            logger.info("🔧 正在加载LLM模型...")
            logger.info("=" * 80)
            
            model_path = MODEL_CONFIG["model_path"]
            device = f"cuda:{MODEL_CONFIG['device']}"
            
            logger.info(f"模型路径: {model_path}")
            logger.info(f"设备: {device}")
            
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_path,
                trust_remote_code=True,
                padding_side='left'
            )
            
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.model = AutoModelForCausalLM.from_pretrained(
                model_path,
                torch_dtype=getattr(torch, MODEL_CONFIG["torch_dtype"]),
                device_map=device,
                trust_remote_code=True
            )
            
            self.model.eval()
            
            logger.info("✅ 模型加载成功！")
            
        except Exception as e:
            logger.error(f"❌ 模型加载失败: {e}")
            raise
    
    def _load_tools_library(self):
        """加载工具库"""
        try:
            logger.info("📚 正在加载工具库...")
            
            tools_path = DATA_CONFIG["tools_library_path"]
            with open(tools_path, 'r', encoding='utf-8') as f:
                tools_data = json.load(f)
            
            # 建立工具名到工具定义的映射
            self.tools_library = {}
            for tool in tools_data:
                display_name = tool.get('displayName', '')
                if display_name:
                    if display_name not in self.tools_library or tool.get('provider') == 'native':
                        self.tools_library[display_name] = tool
            
            logger.info(f"✅ 工具库加载完成，共 {len(self.tools_library)} 个工具")
            
        except Exception as e:
            logger.error(f"❌ 工具库加载失败: {e}")
            raise
    
    def _init_rag(self):
        """初始化 RAG 检索系统"""
        try:
            logger.info("📚 正在初始化 RAG 检索系统...")
            
            # 初始化 OpenAI 客户端（用于生成向量嵌入）
            self.openai_client = OpenAI(
                base_url=OPENAI_CONFIG["base_url"],
                api_key=OPENAI_CONFIG["api_key"]
            )
            
            # 初始化 Milvus RAG 客户端
            self.rag_client = MilvusClient(
                uri=MILVUS_CONFIG["uri"],
                db_name=MILVUS_CONFIG["db_name"]
            )
            
            # 初始化 BGE 重排序器
            self.bge_reranker = CrossEncoder('BAAI/bge-reranker-v2-m3', max_length=512, device='cuda:3')
            
            logger.info("✅ RAG 检索系统初始化成功！")
            
        except Exception as e:
            logger.error(f"❌ RAG 初始化失败: {e}")
            logger.warning("⚠️ 将使用 zero-shot 模式（无参考案例）")
            self.rag_client = None
            self.openai_client = None
            self.bge_reranker = None
    
    def _init_milvus(self):
        """初始化Milvus更新器"""
        try:
            logger.info("🗄️ 正在初始化Milvus连接...")
            self.milvus_updater = MilvusUpdater()
            logger.info("✅ Milvus连接成功！")
            
        except Exception as e:
            logger.error(f"❌ Milvus初始化失败: {e}")
            logger.warning("⚠️ 将继续运行，但无法更新知识库")
            self.milvus_updater = None
    
    def get_parameter_examples(self, subtask: str, tool_name: str, top_k: int = 1) -> List[str]:
        """
        基于精确工具匹配 + 子任务语义相似度获取参数填写案例（召回10个 → BGE重排序 → 返回top_k）
        
        Args:
            subtask: 子任务描述
            tool_name: 工具名称
            top_k: 返回top-k个案例
        
        Returns:
            格式化的案例列表
        """
        if not self.rag_client or not self.openai_client or not self.bge_reranker:
            logger.warning("⚠️ RAG 未初始化，跳过案例检索")
            return []
        
        try:
            def emb_text(text):
                return (
                    self.openai_client.embeddings.create(
                        input=text,
                        model=OPENAI_CONFIG["embedding_model"]
                    )
                    .data[0]
                    .embedding
                )
            
            # ✅ 正确逻辑：工具-工具精确匹配 + 子任务-子任务语义相似度
            # 直接使用search方法，结合filter精确匹配工具名
            res = self.rag_client.search(
                collection_name=MILVUS_CONFIG["collection_name"],
                data=[emb_text(subtask)],  # 只用子任务做语义搜索
                anns_field="Subtask_dense",  # 在子任务的dense向量字段搜索
                filter=f'Tool == "{tool_name}"',  # ✅ 精确匹配工具名（工具-工具）
                limit=10,  # 召回10个候选
                output_fields=["Subtask", "Tool", "Tool_description", "Parameters", "Reason"]
            )
            
            if not res or not res[0]:
                logger.warning(f"⚠️ 未检索到相关案例（工具名: {tool_name}）")
                return []
            
            # BGE 重排序：组合 Subtask + Tool_description + Reason 进行重排序
            documents = [
                f"{item['entity']['Subtask']} | {item['entity']['Tool_description']} | {item['entity']['Reason']}"
                for item in res[0]
            ]
            
            query_document_pairs = [[subtask, doc] for doc in documents]
            rerank_scores = self.bge_reranker.predict(query_document_pairs)
            
            # 取 top_k
            top_indices = sorted(range(len(rerank_scores)), key=lambda i: rerank_scores[i], reverse=True)[:top_k]
            
            examples = []
            for idx in top_indices:
                entity = res[0][idx]['entity']
                params_str = json.dumps(entity['Parameters'], indent=2, ensure_ascii=False)
                
                example = f"""Example {len(examples)+1}:
Subtask: {entity['Subtask']}
Tool: {entity['Tool']}
Tool Description: {entity['Tool_description']}
Parameters:
{params_str}
Reason: {entity['Reason']}
"""
                examples.append(example)
            
            logger.info(f"✅ 检索到 {len(examples)} 个相似案例")
            return examples
            
        except Exception as e:
            logger.error(f"❌ RAG 检索失败: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def generate_parameters(self, subtask: str, tool_name: str) -> Optional[Dict[str, Any]]:
        """
        生成参数
        
        Args:
            subtask: 子任务描述
            tool_name: 工具名称
        
        Returns:
            生成的参数（JSON格式），失败返回None
        """
        try:
            logger.info("=" * 80)
            logger.info("🤖 开始生成参数...")
            logger.info("=" * 80)
            logger.info(f"子任务: {subtask}")
            logger.info(f"工具: {tool_name}")
            
            # 获取工具定义
            tool_def = self.tools_library.get(tool_name)
            if not tool_def:
                logger.error(f"❌ 未找到工具: {tool_name}")
                return None
            
            tool_description = tool_def.get('description', '')
            tool_params_format = tool_def.get('parameters', {})
            
            # 【RAG检索】从知识库检索相似案例
            logger.info("📚 正在检索相似的参数填写案例...")
            examples = self.get_parameter_examples(subtask, tool_name, top_k=1)
            
            # 格式化案例用于提示词
            examples_str = "\n\n".join(examples) if examples else "No similar examples found."
            
            # 构造提示词（包含检索到的案例）
            params_format_str = json.dumps(tool_params_format, indent=2, ensure_ascii=False)
            
            prompt = f"""Role: You are an expert in raster terrain analysis and GIS (Geographic Information System).

Task: Generate parameter values for a QGIS raster terrain analysis tool based on the subtask description.

Subtask: {subtask}
Tool: {tool_name}
Tool Description: {tool_description}

Required Parameters:
{params_format_str}

Reference Example:
{examples_str}

Instructions:
1. Output ONLY the parameters that appear in the reference example
2. For INPUT/OUTPUT paths: Use format "path/to/descriptive_name.tif" (must include .tif extension for raster outputs)
3. For EXPRESSION: Construct accurate logical/mathematical expressions based on terrain analysis requirements in the subtask
4. For numeric values: Use reasonable defaults from the example that are appropriate for terrain analysis
5. Output MUST be valid JSON with double quotes

Output:
{{"""
            
            # 生成参数
            logger.info("🧠 正在调用LLM生成参数...")
            
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=8192)
            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=MODEL_CONFIG["max_new_tokens"],
                    temperature=MODEL_CONFIG["temperature"],
                    do_sample=True,
                    top_p=0.9,
                    num_return_sequences=1,
                    repetition_penalty=1.1,
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated_text = response[len(prompt):].strip()
            
            # 补上开头的 {
            if not generated_text.startswith('{'):
                generated_text = '{' + generated_text
            
            logger.info(f"📝 生成的原始文本: {generated_text[:500]}...")
            
            # 解析JSON
            parameters = self._parse_json(generated_text)
            
            if parameters:
                logger.info("✅ 参数生成成功！")
                logger.info(f"生成的参数: {json.dumps(parameters, indent=2, ensure_ascii=False)}")
            else:
                logger.error("❌ 参数解析失败")
            
            return parameters
            
        except Exception as e:
            logger.error(f"❌ 参数生成失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _parse_json(self, text: str) -> Optional[Dict]:
        """解析JSON文本"""
        try:
            # 清理特殊后缀
            for suffix in ['<|eot_id|>', '[/INST]', "'''", '```', '<|end|>', '<|endoftext|>']:
                if suffix in text:
                    text = text.split(suffix)[0]
            
            text = text.strip()
            
            # 提取JSON
            if '{' in text and '}' in text:
                start = text.find('{')
                brace_count = 0
                end = start
                
                for i, char in enumerate(text[start:], start):
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            end = i + 1
                            break
                
                json_str = text[start:end]
                return json.loads(json_str)
            
            return None
            
        except Exception as e:
            logger.error(f"JSON解析失败: {e}")
            return None
    
    def get_human_feedback(self, subtask: str, tool_name: str, generated_params: Dict) -> Dict[str, Any]:
        """
        获取人工反馈（交互式）
        
        Args:
            subtask: 子任务描述
            tool_name: 工具名称
            generated_params: 生成的参数
        
        Returns:
            人工修正后的完整数据
        """
        logger.info("=" * 80)
        logger.info("👤 等待人工反馈...")
        logger.info("=" * 80)
        
        print("\n" + "=" * 80)
        print("📋 生成的参数预览：")
        print("=" * 80)
        print(f"子任务: {subtask}")
        print(f"工具: {tool_name}")
        print(f"\n生成的参数:")
        print(json.dumps(generated_params, indent=2, ensure_ascii=False))
        print("=" * 80)
        
        # 询问是否需要修改
        while True:
            choice = input("\n是否需要修改？(y/n): ").strip().lower()
            if choice in ['y', 'n']:
                break
            print("请输入 y 或 n")
        
        if choice == 'n':
            logger.info("✅ 用户接受生成的参数，无需修改")
            final_params = generated_params
        else:
            logger.info("✏️ 用户选择修改参数")
            print("\n请输入修正后的参数（JSON格式）：")
            print("（输入完成后按 Enter，然后按 Ctrl+D (Linux) 或 Ctrl+Z 并按 Enter (Windows) 结束输入）")
            
            lines = []
            try:
                while True:
                    line = input()
                    lines.append(line)
            except (EOFError, KeyboardInterrupt):
                # 正常结束输入
                pass
            
            modified_json = '\n'.join(lines).strip()
            
            # 如果用户没有输入内容，使用原始参数
            if not modified_json:
                logger.warning("⚠️ 未输入修正内容，使用原始生成的参数")
                final_params = generated_params
            else:
                try:
                    final_params = json.loads(modified_json)
                    logger.info("✅ 用户修正的参数解析成功")
                except json.JSONDecodeError as e:
                    logger.error(f"❌ JSON格式错误: {e}")
                    logger.warning("⚠️ 使用原始生成的参数")
                    final_params = generated_params
        
        # 询问Reason
        print("\n请输入参数说明（Reason）：")
        try:
            reason = input().strip()
        except (EOFError, KeyboardInterrupt):
            reason = ""
            print()  # 换行以美化输出
        
        if not reason:
            reason = f"null"
            logger.info(f"⚠️ 未输入Reason，使用默认值")
        
        # 获取工具描述
        tool_def = self.tools_library.get(tool_name, {})
        tool_description = tool_def.get('description', f'{tool_name} tool description')
        
        # 构造完整数据
        complete_data = {
            "Subtask": subtask,
            "Tool": tool_name,
            "Tool_description": tool_description,
            "Parameters": final_params,
            "Reason": reason
        }
        
        logger.info("✅ 人工反馈收集完成")
        
        return complete_data
    
    def run_workflow(self, subtask: str, tool_name: str):
        """
        运行完整工作流
        
        Args:
            subtask: 子任务描述
            tool_name: 工具名称
        """
        logger.info("\n" + "=" * 80)
        logger.info("🚀 启动人工反馈参数生成工作流")
        logger.info("=" * 80)
        
        # Step 1: 生成参数
        generated_params = self.generate_parameters(subtask, tool_name)
        
        if generated_params is None:
            logger.error("❌ 参数生成失败，工作流终止")
            return
        
        # Step 2: 获取人工反馈
        complete_data = self.get_human_feedback(subtask, tool_name, generated_params)
        
        # Step 3: 数据格式校验
        logger.info("=" * 80)
        logger.info("🔍 正在进行格式校验...")
        logger.info("=" * 80)
        
        is_valid, fixed_data, message = validate_and_fix(complete_data)
        
        if not is_valid:
            logger.error(f"❌ 数据验证失败: {message}")
            logger.error("工作流终止")
            return
        
        logger.info(f"✅ 数据验证成功: {message}")
        
        # Step 4: 保存到本地文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = os.path.join(self.output_dir, f"human_feedback_{timestamp}.json")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(fixed_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 数据已保存到: {output_file}")
        
        # Step 5: 询问是否保存到知识库（在数据验证通过后才询问）
        print("\n" + "=" * 80)
        while True:
            save_choice = input("是否保存到Milvus知识库？(y/n): ").strip().lower()
            if save_choice in ['y', 'n']:
                break
            print("请输入 y 或 n")
        
        save_to_kb = (save_choice == 'y')
        
        # Step 6: 更新知识库
        if save_to_kb and self.milvus_updater:
            logger.info("=" * 80)
            logger.info("📤 正在更新Milvus知识库...")
            logger.info("=" * 80)
            
            success = self.milvus_updater.insert_document(fixed_data)
            
            if success:
                logger.info("✅ 知识库更新成功！")
            else:
                logger.error("❌ 知识库更新失败")
        elif save_to_kb and not self.milvus_updater:
            logger.warning("⚠️ Milvus未初始化，跳过知识库更新")
        else:
            logger.info("ℹ️ 用户选择不保存到知识库")
        
        logger.info("\n" + "=" * 80)
        logger.info("🎉 工作流完成！")
        logger.info("=" * 80)
        
        print("\n" + "=" * 80)
        print("📊 最终数据：")
        print("=" * 80)
        print(json.dumps(fixed_data, indent=2, ensure_ascii=False))
        print("=" * 80)


def main():
    """主函数 - 交互式模式"""
    print("\n" + "=" * 80)
    print("🎯 人工反馈参数生成与知识库更新系统")
    print("=" * 80)
    
    # 初始化工作流
    workflow = ParameterGeneratorWorkflow()
    
    # 交互式输入
    print("\n请输入以下信息：")
    subtask = input("子任务描述: ").strip()
    tool_name = input("工具名称: ").strip()
    
    if not subtask or not tool_name:
        print("❌ 子任务和工具名称不能为空")
        return
    
    # 运行工作流（是否保存到知识库会在流程最后询问）
    workflow.run_workflow(subtask, tool_name)


if __name__ == "__main__":
    main()
