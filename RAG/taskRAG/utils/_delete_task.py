#!/usr/bin/env python3
"""Delete a specific task from taskRAG Milvus collection by matching Task text."""

from pymilvus import connections, Collection, db

TARGET_TASK = "Raster to vector conversion of the identified suitable habitat cells."

# 连接到Milvus
print("🔗 连接到Milvus...")
connections.connect(host='10.195.196.211', port='19530')
db.using_database('taskRAG')

collection = Collection('taskRAG_collection')
collection.load()

print(f"📊 当前记录数: {collection.num_entities}\n")

# 查询匹配的记录
print("🔍 搜索匹配的Task...")
results = collection.query(
    expr=f'Task == "{TARGET_TASK}"',
    output_fields=['id', 'Task', 'SubTasks', 'Content'],
    limit=10
)

if not results:
    print("❌ 未找到匹配的记录！")
    # 尝试模糊搜索 - 用部分关键字
    print("\n🔍 尝试用关键字搜索...")
    results = collection.query(
        expr='id >= 0',
        output_fields=['id', 'Task', 'SubTasks', 'Content'],
        limit=10000
    )
    keyword = "fynbos"
    matches = [r for r in results if keyword.lower() in r.get('Task', '').lower()]
    if matches:
        print(f"找到 {len(matches)} 条包含 '{keyword}' 的记录:")
        for m in matches:
            print(f"  ID: {m['id']}, Task: {m['Task'][:100]}...")
    else:
        print(f"未找到包含 '{keyword}' 的记录")
    connections.disconnect('default')
    exit(1)

print(f"\n✅ 找到 {len(results)} 条匹配记录:\n")
for r in results:
    print(f"  ID: {r['id']}")
    print(f"  Task: {r['Task'][:120]}...")
    print(f"  SubTasks: {r['SubTasks'][:120]}...")
    print(f"  Content: {r['Content'][:120]}...")
    print()

# 确认删除
response = input("⚠️  确认删除以上记录？(yes/no): ")
if response.lower() != 'yes':
    print("❌ 操作已取消")
    connections.disconnect('default')
    exit(0)

# 删除
to_delete_ids = [r['id'] for r in results]
print(f"\n🗑️  正在删除 {len(to_delete_ids)} 条记录...")
expr = f"id in {to_delete_ids}"
result = collection.delete(expr)
print(f"删除结果: {result}")

# 刷新
print("💾 刷新数据到磁盘...")
collection.flush()

import time
print("⏳ 等待删除操作完成...")
time.sleep(3)

# 重新加载
print("🔄 重新加载collection...")
collection.release()
time.sleep(2)
collection.load()
time.sleep(2)

print(f"\n📊 删除后记录数: {collection.num_entities}")
print("✅ 删除完成！")

connections.disconnect('default')
