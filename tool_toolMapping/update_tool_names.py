#!/usr/bin/env python3
"""
根据 Tool_id 从 qgis_tools_full.json 中获取 displayName 并更新 complete_mcp_tools.json 的 Tool 字段
"""
import json
import os

# 文件路径
complete_mcp_path = "/home/wzy/大论文实验补齐/tool_toolMapping/complete_mcp_tools.json"
qgis_tools_path = "/home/wzy/大论文实验补齐/parameters/qgis_tools_full.json"
output_path = "/home/wzy/大论文实验补齐/tool_toolMapping/complete_mcp_tools_updated.json"

def main():
    print("=" * 70)
    print("更新 complete_mcp_tools.json 中的 Tool 字段")
    print("=" * 70)
    
    # 1. 读取 qgis_tools_full.json
    print("\n[1/4] 读取 qgis_tools_full.json...")
    with open(qgis_tools_path, 'r', encoding='utf-8') as f:
        qgis_tools_data = json.load(f)
    
    # 创建 id -> displayName 的映射
    id_to_displayname = {}
    for tool in qgis_tools_data.get('algorithms', []):
        tool_id = tool.get('id')
        display_name = tool.get('displayName')
        if tool_id and display_name:
            id_to_displayname[tool_id] = display_name
    
    print(f"  ✓ 找到 {len(id_to_displayname)} 个 QGIS 工具")
    
    # 2. 读取 complete_mcp_tools.json
    print("\n[2/4] 读取 complete_mcp_tools.json...")
    with open(complete_mcp_path, 'r', encoding='utf-8') as f:
        mcp_data = json.load(f)
    
    total_tools = len(mcp_data.get('tools', []))
    print(f"  ✓ 找到 {total_tools} 个 MCP 工具")
    
    # 3. 更新 Tool 字段
    print("\n[3/4] 更新 Tool 字段...")
    updated_count = 0
    not_found_count = 0
    not_found_ids = []
    
    for tool in mcp_data.get('tools', []):
        tool_id = tool.get('Tool_id')
        current_tool_name = tool.get('Tool')
        
        if tool_id in id_to_displayname:
            new_display_name = id_to_displayname[tool_id]
            if current_tool_name != new_display_name:
                tool['Tool'] = new_display_name
                updated_count += 1
                print(f"  ✓ {tool_id}")
                print(f"    旧: {current_tool_name}")
                print(f"    新: {new_display_name}")
        else:
            not_found_count += 1
            not_found_ids.append(tool_id)
    
    # 4. 保存更新后的文件
    print(f"\n[4/4] 保存更新后的文件...")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(mcp_data, f, ensure_ascii=False, indent=2)
    
    print(f"  ✓ 已保存到: {output_path}")
    
    # 统计信息
    print("\n" + "=" * 70)
    print("更新完成！")
    print("=" * 70)
    print(f"\n📊 统计信息:")
    print(f"  总工具数: {total_tools}")
    print(f"  已更新: {updated_count} 个")
    print(f"  未找到匹配: {not_found_count} 个")
    
    if not_found_ids:
        print(f"\n⚠️  未找到匹配的工具 ID (前10个):")
        for tool_id in not_found_ids[:10]:
            print(f"  - {tool_id}")
        if len(not_found_ids) > 10:
            print(f"  ... 还有 {len(not_found_ids) - 10} 个")
    
    # 询问是否替换原文件
    print("\n" + "=" * 70)
    response = input("是否替换原文件? (y/n): ").strip().lower()
    if response == 'y':
        import shutil
        # 备份原文件
        backup_path = complete_mcp_path + '.backup'
        shutil.copy2(complete_mcp_path, backup_path)
        print(f"✓ 已备份原文件到: {backup_path}")
        
        # 替换原文件
        shutil.copy2(output_path, complete_mcp_path)
        print(f"✓ 已更新原文件: {complete_mcp_path}")
    else:
        print(f"✓ 更新后的文件保存在: {output_path}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
