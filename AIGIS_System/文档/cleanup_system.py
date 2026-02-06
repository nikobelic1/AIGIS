#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统文件清理工具
Clean up unnecessary files for GIS Task Decomposition System
"""

import os
import shutil
from pathlib import Path

# 定义文件分类
CORE_FILES = {
    "hierarchical_task_decomposition.py": "主系统文件",
    "config.py": "配置文件", 
    "RAG.py": "RAG知识检索模块",
    "start_gis_task_decomposer.py": "交互式启动器"
}

EXAMPLE_FILES = {
    "example_usage.py": "使用示例",
    "example_human_feedback.py": "人工反馈示例",
    "test_hierarchical_decomposition.py": "测试模块"
}

REMOVABLE_FILES = {
    "Test.py": "旧版测试文件",
    "Multi_task_function.py": "旧版功能文件",
    "Multi-task-GIS-phi3-2.py": "旧版系统",
    "LLama3-8bLLM.py": "其他模型文件",
    "Phi3MiniLLM.py": "其他模型文件", 
    "debug_model_output.py": "调试文件",
    "simulation_test_results.json": "测试结果文件"
}

DOCUMENTATION_FILES = {
    "README.md": "系统说明文档",
    "INDEX.md": "索引文档",
    "QUICK_START.md": "快速开始指南",
    "SYSTEM_SUMMARY.md": "系统总结",
    "PROJECT_COMPLETION_CHECKLIST.md": "项目完成清单",
    "RAG_INTEGRATION_NOTES.md": "RAG集成说明",
    "多智能体架构设计说明.md": "架构设计说明",
    "工作完成总结.md": "工作总结",
    "快速参考.txt": "快速参考",
    "论文内容速查手册.md": "论文手册",
    "人工反馈集成总结.md": "人工反馈总结",
    "系统文件清单.txt": "文件清单"
}

def print_banner():
    """打印横幅"""
    print("\n" + "="*70)
    print("🧹 GIS任务分解系统 - 文件清理工具")
    print("="*70)

def analyze_files():
    """分析当前目录的文件"""
    current_dir = Path(".")
    py_files = list(current_dir.glob("*.py"))
    other_files = [f for f in current_dir.iterdir() if f.is_file() and f.suffix != '.py']
    
    print("\n📊 **当前文件分析**:")
    print("-" * 50)
    
    # 核心文件
    print("\n✅ **核心文件** (必需保留):")
    for file, desc in CORE_FILES.items():
        if Path(file).exists():
            print(f"   ✓ {file} - {desc}")
        else:
            print(f"   ❌ {file} - {desc} (缺失!)")
    
    # 示例文件  
    print("\n📚 **示例文件** (可选保留):")
    for file, desc in EXAMPLE_FILES.items():
        if Path(file).exists():
            print(f"   📄 {file} - {desc}")
    
    # 可删除文件
    print("\n🗑️ **可删除文件**:")
    removable_found = []
    for file, desc in REMOVABLE_FILES.items():
        if Path(file).exists():
            removable_found.append((file, desc))
            print(f"   🗑️ {file} - {desc}")
    
    # 文档文件
    print("\n📖 **文档文件** (根据需要保留):")
    doc_found = []
    for file, desc in DOCUMENTATION_FILES.items():
        if Path(file).exists():
            doc_found.append((file, desc))
            print(f"   📖 {file} - {desc}")
    
    # 其他Python文件
    other_py = [f.name for f in py_files if f.name not in {**CORE_FILES, **EXAMPLE_FILES, **REMOVABLE_FILES}]
    if other_py:
        print(f"\n❓ **其他Python文件** (需要手动检查):")
        for file in other_py:
            print(f"   ❓ {file}")
    
    # 其他类型文件
    json_files = [f.name for f in other_files if f.suffix == '.json']
    if json_files:
        print(f"\n📄 **JSON文件**:")
        for file in json_files:
            print(f"   📄 {file}")
    
    return removable_found, doc_found

def confirm_deletion(files, file_type):
    """确认删除文件"""
    if not files:
        return []
    
    print(f"\n❓ 是否删除以下{file_type}? (共{len(files)}个)")
    for file, desc in files:
        print(f"   🗑️ {file} - {desc}")
    
    while True:
        choice = input(f"\n删除这些{file_type}? (y/n/s=选择性删除): ").strip().lower()
        if choice in ['y', 'yes', '是']:
            return [f[0] for f in files]
        elif choice in ['n', 'no', '否']:
            return []
        elif choice in ['s', 'select', '选择']:
            selected = []
            for file, desc in files:
                while True:
                    delete_choice = input(f"删除 {file}? (y/n): ").strip().lower()
                    if delete_choice in ['y', 'yes', '是']:
                        selected.append(file)
                        break
                    elif delete_choice in ['n', 'no', '否']:
                        break
                    print("请输入 y 或 n")
            return selected
        print("请输入 y, n 或 s")

def delete_files(files_to_delete):
    """删除文件"""
    if not files_to_delete:
        print("📋 没有文件需要删除。")
        return
    
    deleted = []
    failed = []
    
    for file in files_to_delete:
        try:
            if Path(file).is_file():
                os.remove(file)
                deleted.append(file)
                print(f"✅ 已删除: {file}")
            elif Path(file).is_dir():
                shutil.rmtree(file)
                deleted.append(file)
                print(f"✅ 已删除目录: {file}")
            else:
                print(f"⚠️ 文件不存在: {file}")
        except Exception as e:
            failed.append((file, str(e)))
            print(f"❌ 删除失败: {file} - {e}")
    
    print(f"\n📊 **清理结果**:")
    print(f"   ✅ 成功删除: {len(deleted)} 个文件")
    if failed:
        print(f"   ❌ 删除失败: {len(failed)} 个文件")
        for file, error in failed:
            print(f"      - {file}: {error}")

def create_minimal_structure():
    """创建最小化系统结构"""
    print("\n🏗️ **创建最小化系统结构**:")
    
    # 检查核心文件
    missing_core = []
    for file in CORE_FILES:
        if not Path(file).exists():
            missing_core.append(file)
    
    if missing_core:
        print(f"❌ 缺失核心文件: {missing_core}")
        print("请确保所有核心文件都存在!")
        return False
    
    # 创建运行目录结构
    directories = ["results", "logs"]
    for dir_name in directories:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            dir_path.mkdir()
            print(f"✅ 创建目录: {dir_name}/")
    
    print("✅ 最小化系统结构创建完成!")
    return True

def main():
    """主函数"""
    print_banner()
    
    # 分析文件
    removable_found, doc_found = analyze_files()
    
    print("\n" + "="*70)
    print("🧹 **开始清理流程**")
    print("="*70)
    
    # 确认删除可删除文件
    files_to_delete = confirm_deletion(removable_found, "可删除文件")
    
    # 确认删除文档文件
    if doc_found:
        doc_to_delete = confirm_deletion(doc_found, "文档文件")
        files_to_delete.extend(doc_to_delete)
    
    # 执行删除
    if files_to_delete:
        print(f"\n🗑️ **开始删除** {len(files_to_delete)} 个文件...")
        delete_files(files_to_delete)
    else:
        print("\n📋 用户取消删除操作。")
    
    # 创建最小化结构
    create_minimal_structure()
    
    print("\n" + "="*70)
    print("✅ **清理完成!** 系统现在只包含必要的文件。")
    print("🚀 您可以使用以下命令启动系统:")
    print("   python start_gis_task_decomposer.py")
    print("="*70)

if __name__ == "__main__":
    main()