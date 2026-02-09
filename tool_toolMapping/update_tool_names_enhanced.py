#!/usr/bin/env python3
"""
增强版：支持跨命名空间前缀匹配
"""
import json

# 文件路径
complete_mcp_path = "/home/wzy/大论文实验补齐/tool_toolMapping/complete_mcp_tools.json"
qgis_tools_path = "/home/wzy/大论文实验补齐/parameters/qgis_tools_full.json"
output_path = "/home/wzy/大论文实验补齐/tool_toolMapping/complete_mcp_tools_fixed.json"

def find_tool_with_prefix_fallback(tool_id, id_to_displayname):
    """
    查找工具，支持跨前缀匹配
    优先级: 精确匹配 > 跨前缀匹配
    """
    # 1. 精确匹配
    if tool_id in id_to_displayname:
        return id_to_displayname[tool_id], tool_id
    
    # 2. 跨前缀匹配
    if ':' in tool_id:
        prefix, name = tool_id.split(':', 1)
        
        # 尝试其他常见前缀
        alternative_prefixes = ['native', 'qgis', 'gdal', 'grass']
        for alt_prefix in alternative_prefixes:
            if alt_prefix != prefix:
                alt_id = f"{alt_prefix}:{name}"
                if alt_id in id_to_displayname:
                    return id_to_displayname[alt_id], alt_id
    
    return None, None

def main():
    print("=" * 70)
    print("增强版：更新 complete_mcp_tools.json（支持跨前缀匹配）")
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
    print("\n[3/4] 更新 Tool 字段（支持跨前缀匹配）...")
    exact_match = 0
    cross_prefix_match = 0
    updated_count = 0
    not_found = []
    cross_prefix_updates = []
    
    for tool in mcp_data.get('tools', []):
        tool_id = tool.get('Tool_id')
        current_tool_name = tool.get('Tool')
        
        display_name, matched_id = find_tool_with_prefix_fallback(tool_id, id_to_displayname)
        
        if display_name:
            if matched_id == tool_id:
                exact_match += 1
            else:
                cross_prefix_match += 1
                cross_prefix_updates.append({
                    'mcp_id': tool_id,
                    'matched_id': matched_id,
                    'displayName': display_name
                })
            
            if current_tool_name != display_name:
                tool['Tool'] = display_name
                updated_count += 1
        else:
            not_found.append(tool_id)
    
    # 4. 保存更新后的文件
    print(f"\n[4/4] 保存更新后的文件...")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(mcp_data, f, ensure_ascii=False, indent=2)
    
    print(f"  ✓ 已保存到: {output_path}")
    
    # 统计信息
    print("\n" + "=" * 70)
    print("更新完成！")
    print("=" * 70)
    print(f"\n📊 匹配统计:")
    print(f"  总工具数: {total_tools}")
    print(f"  精确匹配: {exact_match} 个")
    print(f"  跨前缀匹配: {cross_prefix_match} 个")
    print(f"  实际更新: {updated_count} 个")
    print(f"  仍未找到: {len(not_found)} 个")
    
    if cross_prefix_updates:
        print(f"\n✨ 跨前缀匹配成功的工具 (前10个):")
        for item in cross_prefix_updates[:10]:
            print(f"\n  MCP ID: {item['mcp_id']}")
            print(f"  匹配到: {item['matched_id']}")
            print(f"  名称: {item['displayName']}")
        if len(cross_prefix_updates) > 10:
            print(f"\n  ... 还有 {len(cross_prefix_updates) - 10} 个")
    
    if not_found:
        print(f"\n⚠️  仍未找到匹配的工具ID:")
        for tool_id in not_found:
            print(f"  - {tool_id}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
