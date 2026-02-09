#!/bin/bash
# 快速开始脚本 - 人工反馈参数生成与知识库更新系统

echo "=================================================="
echo "  人工反馈参数生成与知识库更新系统 - 快速开始"
echo "=================================================="
echo ""

# 第1步：检查依赖
echo "第1步：检查Python依赖..."
python -c "import pymilvus, openai, transformers, torch" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ 缺少依赖，正在安装..."
    pip install pymilvus openai transformers torch
else
    echo "✅ 依赖已安装"
fi
echo ""

# 第2步：配置检查
echo "第2步：请确认以下配置是否正确："
echo ""
echo "📝 需要修改 config.py 中的以下内容："
echo "  1. MODEL_CONFIG['model_path'] - LLM模型路径"
echo "  2. OPENAI_CONFIG['api_key'] - OpenAI API密钥"
echo "  3. DATA_CONFIG['tools_library_path'] - 工具库JSON路径"
echo ""
read -p "配置已完成？(y/n): " config_done
if [ "$config_done" != "y" ]; then
    echo "⚠️ 请先编辑 config.py 文件"
    exit 1
fi
echo ""

# 第3步：Milvus连接检查
echo "第3步：检查Milvus连接..."
python -c "from pymilvus import MilvusClient; client = MilvusClient(uri='http://localhost:19530', db_name='exampleRAG'); print('✅ Milvus连接成功')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Milvus连接失败，请确保Milvus服务正在运行"
    echo "提示: docker ps | grep milvus"
    exit 1
fi
echo ""

# 第4步：选择运行模式
echo "第4步：选择运行模式"
echo ""
echo "1) 交互式模式 - 逐个生成参数并获取人工反馈"
echo "2) 批量处理模式 - 从JSON文件批量处理"
echo "3) 测试示例数据 - 使用example_tasks.json测试"
echo ""
read -p "请选择 (1/2/3): " mode

case $mode in
    1)
        echo ""
        echo "启动交互式模式..."
        python human_feedback_workflow.py
        ;;
    2)
        echo ""
        read -p "请输入JSON文件路径: " json_file
        read -p "是否保存到知识库？(y/n): " save_kb
        if [ "$save_kb" == "n" ]; then
            python batch_processing.py "$json_file" --no-kb
        else
            python batch_processing.py "$json_file"
        fi
        ;;
    3)
        echo ""
        echo "使用示例数据测试（仅验证，不保存到知识库）..."
        python batch_processing.py example_tasks.json --no-kb
        ;;
    *)
        echo "❌ 无效选择"
        exit 1
        ;;
esac

echo ""
echo "=================================================="
echo "  完成！ 查看日志文件了解详细信息"
echo "=================================================="
