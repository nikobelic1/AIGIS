# -*- coding: utf-8 -*-
"""
Milvus知识库更新模块
用于将人工反馈的参数数据插入到Milvus向量数据库
"""

import json
import logging
import time
import random
from typing import List, Dict, Any
from pymilvus import MilvusClient
from openai import OpenAI

from config import MILVUS_CONFIG, OPENAI_CONFIG

logger = logging.getLogger(__name__)


class MilvusUpdater:
    """Milvus知识库更新器"""
    
    def __init__(self):
        self.milvus_client = None
        self.openai_client = None
        self._init_clients()
    
    def _init_clients(self):
        """初始化Milvus和OpenAI客户端"""
        try:
            logger.info("正在初始化客户端连接...")
            
            # 初始化OpenAI客户端（用于生成向量嵌入）
            self.openai_client = OpenAI(
                base_url=OPENAI_CONFIG["base_url"],
                api_key=OPENAI_CONFIG["api_key"]
            )
            logger.info("✅ OpenAI客户端初始化成功")
            
            # 初始化Milvus客户端
            self.milvus_client = MilvusClient(
                uri=MILVUS_CONFIG["uri"],
                db_name=MILVUS_CONFIG["db_name"]
            )
            
            # 检查集合是否存在
            if not self.milvus_client.has_collection(MILVUS_CONFIG["collection_name"]):
                raise ValueError(f"集合 '{MILVUS_CONFIG['collection_name']}' 不存在")
            
            logger.info(f"✅ Milvus客户端初始化成功，连接到集合: {MILVUS_CONFIG['collection_name']}")
            
        except Exception as e:
            logger.error(f"❌ 客户端初始化失败: {e}")
            raise
    
    def emb_text(self, text: str, max_retries: int = 3) -> List[float]:
        """
        生成文本的向量嵌入
        
        Args:
            text: 要嵌入的文本
            max_retries: 最大重试次数
        
        Returns:
            文本的向量嵌入
        """
        if not text or not isinstance(text, str):
            logger.warning("输入文本为空或非字符串类型，返回零向量")
            return [0.0] * 1536
        
        # 文本长度检查和截断
        if len(text) > 5000:
            logger.warning(f"文本长度 {len(text)} 超过限制，将截断到5000字符")
            text = text[:5000]
        
        for attempt in range(max_retries):
            try:
                response = self.openai_client.embeddings.create(
                    input=text,
                    model=OPENAI_CONFIG["embedding_model"]
                )
                
                embedding = response.data[0].embedding
                logger.debug(f"成功生成 {len(embedding)} 维向量")
                return embedding
                
            except Exception as e:
                logger.warning(f"生成嵌入向量失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    logger.info(f"等待 {wait_time:.2f} 秒后重试...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"生成嵌入向量最终失败，返回随机向量")
                    return [random.random() for _ in range(1536)]
    
    def insert_document(self, doc_data: Dict[str, Any]) -> bool:
        """
        插入单个文档到Milvus知识库
        
        Args:
            doc_data: 文档数据，必须包含以下字段：
                - Subtask: 子任务描述
                - Tool: 工具名称
                - Tool_description: 工具描述
                - Parameters: 参数（dict或str）
                - Reason: 原因/解释
        
        Returns:
            是否插入成功
        """
        try:
            logger.info("开始处理文档数据...")
            
            # 将Parameters转为字符串（如果是dict）
            params_str = json.dumps(doc_data['Parameters'], ensure_ascii=False) if isinstance(doc_data['Parameters'], dict) else str(doc_data['Parameters'])
            
            # 生成密集向量嵌入
            logger.info("正在生成向量嵌入...")
            subtask_dense = self.emb_text(doc_data['Subtask'])
            tool_desc_dense = self.emb_text(doc_data['Tool_description'])
            
            # 构造插入数据（与exampleRAG collection schema一致）
            document_data = {
                "docId": f"human_feedback_{int(time.time())}",  # 使用时间戳生成唯一ID
                "Subtask": str(doc_data['Subtask'])[:1000],
                "Tool": str(doc_data['Tool'])[:1000],
                "Tool_description": str(doc_data['Tool_description'])[:1000],
                "Parameters": params_str[:5000],
                "Reason": str(doc_data['Reason'])[:5000],
                "Subtask_dense": subtask_dense,
                "Tool_description_dense": tool_desc_dense
                # Subtask_sparse, Tool_sparse, Tool_description_sparse 由BM25函数自动生成
            }
            
            # 插入到Milvus
            logger.info("正在插入数据到Milvus...")
            result = self.milvus_client.insert(
                collection_name=MILVUS_CONFIG["collection_name"],
                data=[document_data]
            )
            
            logger.info(f"✅ 文档插入成功！docId: {document_data['docId']}")
            return True
            
        except Exception as e:
            logger.error(f"❌ 文档插入失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def insert_batch(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        批量插入文档到Milvus知识库
        
        Args:
            documents: 文档数据列表
        
        Returns:
            插入结果统计
        """
        try:
            logger.info(f"开始批量处理 {len(documents)} 个文档...")
            
            all_documents = []
            failed_count = 0
            
            for idx, doc_data in enumerate(documents):
                try:
                    # 将Parameters转为字符串
                    params_str = json.dumps(doc_data['Parameters'], ensure_ascii=False) if isinstance(doc_data['Parameters'], dict) else str(doc_data['Parameters'])
                    
                    # 生成向量嵌入
                    subtask_dense = self.emb_text(doc_data['Subtask'])
                    tool_desc_dense = self.emb_text(doc_data['Tool_description'])
                    
                    # 构造文档数据
                    document_data = {
                        "docId": f"human_feedback_{int(time.time())}_{idx}",
                        "Subtask": str(doc_data['Subtask'])[:1000],
                        "Tool": str(doc_data['Tool'])[:1000],
                        "Tool_description": str(doc_data['Tool_description'])[:1000],
                        "Parameters": params_str[:5000],
                        "Reason": str(doc_data['Reason'])[:5000],
                        "Subtask_dense": subtask_dense,
                        "Tool_description_dense": tool_desc_dense
                    }
                    
                    all_documents.append(document_data)
                    logger.info(f"文档 {idx + 1}/{len(documents)} 处理完成")
                    
                except Exception as e:
                    logger.error(f"处理文档 {idx} 时出错: {e}")
                    failed_count += 1
                    continue
            
            if not all_documents:
                logger.error("没有有效的文档需要插入")
                return {
                    "total": len(documents),
                    "success": 0,
                    "failed": failed_count
                }
            
            # 批量插入
            logger.info(f"正在批量插入 {len(all_documents)} 个文档...")
            result = self.milvus_client.insert(
                collection_name=MILVUS_CONFIG["collection_name"],
                data=all_documents
            )
            
            logger.info(f"✅ 批量插入完成！成功: {len(all_documents)}, 失败: {failed_count}")
            
            return {
                "total": len(documents),
                "success": len(all_documents),
                "failed": failed_count
            }
            
        except Exception as e:
            logger.error(f"❌ 批量插入失败: {e}")
            import traceback
            traceback.print_exc()
            return {
                "total": len(documents),
                "success": 0,
                "failed": len(documents)
            }


if __name__ == "__main__":
    # 测试示例
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # 测试单个文档插入
    test_data = {
        "Subtask": "过滤坡度在9到30度之间的区域。",
        "Tool": "Raster calculator",
        "Tool_description": "QGIS中的栅格计算器是一个强大的工具，用于对栅格数据层执行高级数学运算。",
        "Parameters": {
            "LAYERS": ["path/to/slope.tif"],
            "EXPRESSION": "(\"slope@1\" >= 9) AND (\"slope@1\" <= 30)",
            "OUTPUT": ["path/to/output.tif"]
        },
        "Reason": "表达式使用逻辑AND运算符过滤坡度值在9到30度之间的区域。LAYERS指定坡度栅格作为输入，输出为满足坡度条件的二进制栅格。"
    }
    
    updater = MilvusUpdater()
    success = updater.insert_document(test_data)
    
    if success:
        print("✅ 测试插入成功！")
    else:
        print("❌ 测试插入失败！")
