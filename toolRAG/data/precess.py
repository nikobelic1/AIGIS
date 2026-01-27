import json


def add_content_field(json_file_path):
    """
    为JSON文件中的每个对象添加Content字段，合并Task和SubTasks内容
    """
    # 读取JSON文件
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 为每个对象添加Content字段
    for item in data:
        # 合并Task和SubTasks内容
        subtask = item.get('Subtask', '')
        tool = item.get('Tool', '')
        tool_description = item.get('Tool_description', '')

        # 创建Content字段：Task + SubTasks
        content = f"SubTask: {subtask}\nTool:{tool}\nTool_description: {tool_description}"

        # 添加Content字段
        item['Content'] = content

    # 保存回文件
    output_file = json_file_path.replace('.json', '_with_content.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"✅ 已添加Content字段并保存到: {output_file}")
    print(f"📊 处理了 {len(data)} 个任务条目")

    # 显示第一个示例
    if data:
        print("\n📝 示例Content字段:")
        print("-" * 50)
        print(data[0]['Content'][:200] + "...")

    return output_file


# 使用示例
if __name__ == "__main__":
    # 处理你的taskCorpus.json文件
    output_file = add_content_field('toolCorpus.json')