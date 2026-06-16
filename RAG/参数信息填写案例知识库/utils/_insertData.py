from pymilvus import MilvusClient, DataType, Function, FunctionType
from openai import OpenAI
from tqdm import tqdm
from typing import List, Dict, Any, Optional
import logging
import os
import time
import random
import json

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('exampleRAG_insertData.log'),     # 保存到文件
        logging.StreamHandler()             # 控制台显示
    ]
)
logger = logging.getLogger(__name__)


class MilvusDataInserter:
    """Milvus数据插入管理器，提供完整文档插入功能（无分块）"""

    def __init__(self,
                 milvus_uri: str = "http://10.195.196.211:19530",
                 db_name: str = "exampleRAG",
                 openai_base_url: str = "https://yunwu.ai/v1",
                 openai_api_key: str = "sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf"):
        """
        初始化数据插入管理器

        Args:
            milvus_uri: Milvus服务器地址
            db_name: 数据库名称
            openai_base_url: OpenAI API基础URL
            openai_api_key: OpenAI API密钥
        """
        self.milvus_uri = milvus_uri
        self.db_name = db_name
        self.milvus_client = None
        self.openai_client = None

        # 初始化客户端
        self._init_clients(openai_base_url, openai_api_key)

    def _init_clients(self, openai_base_url: str, openai_api_key: str) -> None:
        """
        初始化Milvus和OpenAI客户端

        Args:
            openai_base_url: OpenAI API基础URL
            openai_api_key: OpenAI API密钥
        """
        try:
            # 验证参数
            if not self.milvus_uri or not isinstance(self.milvus_uri, str):
                raise ValueError("Milvus URI不能为空且必须是字符串类型")

            if not self.db_name or not isinstance(self.db_name, str):
                raise ValueError("数据库名称不能为空且必须是字符串类型")

            if not openai_api_key or not isinstance(openai_api_key, str):
                raise ValueError("OpenAI API密钥不能为空且必须是字符串类型")

            logger.info("正在初始化客户端连接...")

            # 初始化OpenAI客户端
            self.openai_client = OpenAI(
                base_url=openai_base_url,
                api_key=openai_api_key
            )
            logger.info("OpenAI客户端初始化成功")

            # 初始化Milvus客户端
            self.milvus_client = MilvusClient(
                uri=self.milvus_uri,
                db_name=self.db_name
            )

            # 测试Milvus连接
            collections = self.milvus_client.list_collections()
            logger.info(f"Milvus客户端初始化成功，当前集合数量: {len(collections)}")

        except Exception as e:
            logger.error(f"客户端初始化失败: {e}")
            raise

    def emb_text(self, text: str, model: str = "text-embedding-3-small", max_retries: int = 3) -> List[float]:
        """
        生成文本的向量嵌入

        Args:
            text: 要嵌入的文本
            model: 使用的嵌入模型
            max_retries: 最大重试次数

        Returns:
            List[float]: 文本的向量嵌入
        """
        if not text or not isinstance(text, str):
            logger.warning("输入文本为空或非字符串类型，返回零向量")
            return [0.0] * 1536  # 返回默认维度的零向量

        # 文本长度检查和截断
        if len(text) > 5000:  # 调整为与Content字段限制一致
            logger.warning(f"文本长度 {len(text)} 超过限制，将截断到5000字符")
            text = text[:5000]

        for attempt in range(max_retries):
            try:
                logger.debug(f"正在为文本生成嵌入向量 (尝试 {attempt + 1}/{max_retries})")

                response = self.openai_client.embeddings.create(
                    input=text,
                    model=model
                )

                embedding = response.data[0].embedding
                logger.debug(f"成功生成 {len(embedding)} 维向量")
                return embedding

            except Exception as e:
                logger.warning(f"生成嵌入向量失败 (尝试 {attempt + 1}/{max_retries}): {e}")

                if attempt < max_retries - 1:
                    # 指数退避重试
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    logger.info(f"等待 {wait_time:.2f} 秒后重试...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"生成嵌入向量最终失败，返回随机向量")
                    # 返回随机向量作为备选
                    return [random.random() for _ in range(1536)]

    def validate_document(self, doc_data: Dict[str, Any], doc_idx: int) -> bool:
        """
        验证文档数据的完整性

        Args:
            doc_data: 文档数据字典
            doc_idx: 文档索引

        Returns:
            bool: 验证是否通过
        """
        try:
            # 验证必需字段 - 根据exampleRAG schema调整
            required_fields = ['Subtask', 'Tool', 'Tool_description', 'Parameters', 'Reason']

            for field in required_fields:
                if field not in doc_data:
                    logger.error(f"文档 {doc_idx} 缺少必需字段: {field}")
                    return False

                if not doc_data[field]:
                    logger.warning(f"文档 {doc_idx} 的字段 {field} 为空")

            # 验证字段类型和长度
            if not isinstance(doc_data['Subtask'], str) or len(doc_data['Subtask']) > 1000:
                logger.error(f"文档 {doc_idx} 的Subtask字段无效")
                return False

            if not isinstance(doc_data['Tool'], str) or len(doc_data['Tool']) > 1000:
                logger.error(f"文档 {doc_idx} 的Tool字段无效")
                return False

            if not isinstance(doc_data['Tool_description'], str) or len(doc_data['Tool_description']) > 1000:
                logger.error(f"文档 {doc_idx} 的Tool_description字段无效")
                return False

            # Parameters字段需要转为字符串形式（如果是dict，转为JSON格式）
            if isinstance(doc_data['Parameters'], dict):
                params_str = json.dumps(doc_data['Parameters'], ensure_ascii=False)
            else:
                params_str = str(doc_data['Parameters'])
            
            if len(params_str) > 5000:
                logger.warning(f"文档 {doc_idx} 的Parameters字段过长，将被截断")

            if not isinstance(doc_data['Reason'], str) or len(doc_data['Reason']) > 5000:
                logger.warning(f"文档 {doc_idx} 的Reason字段过长，将被截断")

            return True

        except Exception as e:
            logger.error(f"验证文档 {doc_idx} 时出错: {e}")
            return False

    def batch_insert_documents(self,
                               collection_name: str,
                               documents: List[Dict[str, Any]],
                               batch_size: int = 20) -> Dict[str, Any]:
        """
        批量将完整文档插入到集合中

        Args:
            collection_name: 集合名称
            documents: 文档数据列表
            batch_size: 批量插入的大小，默认20

        Returns:
            Dict: 插入结果统计信息
        """
        try:
            # 参数验证
            if not collection_name or not isinstance(collection_name, str):
                raise ValueError("集合名称不能为空且必须是字符串类型")

            if not documents or not isinstance(documents, list):
                logger.warning("没有文档需要插入")
                return {"total_documents": 0, "inserted_documents": 0, "success": True}

            if batch_size <= 0:
                raise ValueError("batch_size必须大于0")

            # 检查集合是否存在
            if not self.milvus_client.has_collection(collection_name):
                raise ValueError(f"集合 '{collection_name}' 不存在")

            all_documents = []
            failed_documents = []

            logger.info(f"开始处理 {len(documents)} 个文档...")

            # 使用进度条处理每个文档
            for doc_idx, doc_data in enumerate(tqdm(documents, desc="处理文档")):
                try:
                    # 验证文档数据
                    if not self.validate_document(doc_data, doc_idx):
                        failed_documents.append(doc_idx)
                        continue

                    # 生成文档唯一ID
                    doc_id = f"example_doc_{doc_idx}"

                    # 将Parameters转为JSON字符串（如果是dict）
                    params_str = json.dumps(doc_data['Parameters'], ensure_ascii=False) if isinstance(doc_data['Parameters'], dict) else str(doc_data['Parameters'])

                    # 生成密集向量嵌入
                    subtask_dense = self.emb_text(doc_data['Subtask'])
                    tool_desc_dense = self.emb_text(doc_data['Tool_description'])

                    # 构造插入数据 - 根据exampleRAG collection schema调整字段
                    document_data = {
                        # id字段是自动生成的，不需要手动设置
                        "docId": doc_id,
                        "Subtask": str(doc_data['Subtask'])[:1000],  # 确保不超过长度限制
                        "Tool": str(doc_data['Tool'])[:1000],        # 确保不超过长度限制
                        "Tool_description": str(doc_data['Tool_description'])[:1000],  # 确保不超过长度限制
                        "Parameters": params_str[:5000],  # 确保不超过长度限制
                        "Reason": str(doc_data['Reason'])[:5000],  # 确保不超过长度限制
                        "Subtask_dense": subtask_dense,
                        "Tool_description_dense": tool_desc_dense
                        # Subtask_sparse, Tool_sparse, Tool_description_sparse 由BM25函数自动生成
                    }

                    all_documents.append(document_data)
                    logger.debug(f"文档 {doc_idx} 处理完成")

                except Exception as e:
                    logger.error(f"处理文档 {doc_idx} 时出错: {e}")
                    failed_documents.append(doc_idx)
                    continue

            if not all_documents:
                logger.error("没有有效的文档需要插入")
                return {
                    "total_documents": len(documents),
                    "inserted_documents": 0,
                    "failed_batches": 0,
                    "failed_documents": failed_documents,
                    "success": False
                }

            # 批量插入数据
            logger.info(f"开始批量插入 {len(all_documents)} 个文档...")

            total_inserted = 0
            failed_batches = []

            # 使用进度条分批插入
            for i in tqdm(range(0, len(all_documents), batch_size), desc="插入数据"):
                batch_data = all_documents[i:i + batch_size]

                try:
                    result = self.milvus_client.insert(
                        collection_name=collection_name,
                        data=batch_data
                    )
                    total_inserted += len(batch_data)
                    logger.info(f"批次 {(i // batch_size) + 1}: 成功插入 {len(batch_data)} 个文档")
                except Exception as e:
                    logger.error(f"批次 {(i // batch_size) + 1} 插入失败: {e}")
                    failed_batches.append((i // batch_size) + 1)
                    continue

            logger.info("=== 批量插入完成 ===")
            logger.info(f"总文档数: {len(documents)}")
            logger.info(f"处理文档数: {len(all_documents)}")
            logger.info(f"成功插入数: {total_inserted}")
            logger.info(f"失败文档数: {len(failed_documents)}")
            logger.info(f"失败批次数: {len(failed_batches)}")

            return {
                "total_documents": len(documents),
                "processed_documents": len(all_documents),
                "inserted_documents": total_inserted,
                "failed_batches": len(failed_batches),
                "failed_documents": failed_documents,
                "success": len(failed_batches) == 0 and len(failed_documents) == 0
            }

        except Exception as e:
            logger.error(f"批量插入失败: {e}")
            return {
                "total_documents": len(documents),
                "inserted_documents": 0,
                "failed_batches": 0,
                "failed_documents": [],
                "success": False
            }


def read_json_file(file_path: str) -> Optional[List[Dict[str, Any]]]:
    """
    读取JSON文件

    Args:
        file_path: 文件路径

    Returns:
        Optional[List[Dict[str, Any]]]: JSON数据，失败时返回None
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            logger.info(f"成功读取JSON文件，包含 {len(data)} 个文档")
            return data
    except FileNotFoundError:
        logger.error(f"错误：文件 {file_path} 未找到")
        return None
    except json.JSONDecodeError:
        logger.error(f"错误：文件 {file_path} 包含无效的 JSON 格式")
        return None
    except Exception as e:
        logger.error(f"错误：发生意外错误：{str(e)}")
        return None


if __name__ == "__main__":
    # 实例化插入管理器 - 使用exampleRAG配置
    inserter = MilvusDataInserter(
        milvus_uri="http://10.195.196.211:19530",
        db_name="exampleRAG",  # 参数信息填写案例知识库
        openai_base_url="https://yunwu.ai/v1",
        openai_api_key="sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf"
    )

    # 指定你的数据文件路径
    file_path = os.path.join(os.path.dirname(__file__), "..", "data", "菲波_tool_selection.json")

    # 读取JSON文件
    json_data = read_json_file(file_path)

    if json_data is not None:
        # 显示数据样例
        logger.info("数据样例:")
        for i, doc in enumerate(json_data[:2]):  # 显示前2个文档
            logger.info(f"文档 {i}: {doc}")

        # 执行批量插入 - 使用exampleRAG集合名称
        insert_result = inserter.batch_insert_documents(
            collection_name="exampleRAG_collection",
            documents=json_data,
            batch_size=20
        )

        logger.info("=== 最终插入结果 ===")
        for key, value in insert_result.items():
            logger.info(f"{key}: {value}")

        if insert_result['success']:
            logger.info("🎉 所有文档插入成功！")
        else:
            logger.warning("⚠️  部分文档插入失败，请检查日志")
    else:
        logger.error("无法读取JSON文件，程序退出")