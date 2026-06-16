"""
直接从Milvus数据库中删除重复记录
保留每个Task的第一条记录，删除其余重复项
"""

from pymilvus import connections, Collection, db
from collections import defaultdict
from tqdm import tqdm

# 连接到Milvus
print("🔗 连接到Milvus...")
connections.connect(host='10.195.196.211', port='19530')
db.using_database('taskRAG')

collection = Collection('taskRAG_collection')
collection.load()

print(f"📊 原始记录数: {collection.num_entities}\n")

# 查询所有记录
print("🔍 读取所有数据...")
all_results = collection.query(
    expr='id >= 0',
    output_fields=['id', 'Task', 'SubTasks', 'Content'],
    limit=10000
)

print(f"✅ 读取了 {len(all_results)} 条记录\n")

# 按Task分组，找出重复记录
print("🔍 分析重复数据...")
task_records = defaultdict(list)
for record in all_results:
    task = record['Task']
    task_records[task].append(record)

# 统计重复情况
duplicate_tasks = {task: records for task, records in task_records.items() if len(records) > 1}
print(f"⚠️  发现 {len(duplicate_tasks)} 个重复的Task")
print(f"📋 唯一Task数量: {len(task_records)}\n")

if not duplicate_tasks:
    print("✅ 没有发现重复数据！")
    connections.disconnect('default')
    exit(0)

# 显示重复最多的前5个Task
print("📊 重复次数最多的Task:")
sorted_duplicates = sorted(duplicate_tasks.items(), key=lambda x: len(x[1]), reverse=True)
for i, (task, records) in enumerate(sorted_duplicates[:5], 1):
    task_preview = task[:60] + '...' if len(task) > 60 else task
    print(f"   {i}. [{len(records):2d}次] {task_preview}")

# 收集要删除的ID
to_delete_ids = []
kept_count = 0

print("\n🗑️  准备删除重复记录...")
for task, records in duplicate_tasks.items():
    # 保留第一条，删除其余
    kept_count += 1
    to_delete = records[1:]  # 跳过第一条
    to_delete_ids.extend([r['id'] for r in to_delete])

print(f"   保留记录: {kept_count + (len(task_records) - len(duplicate_tasks))} 条")
print(f"   删除记录: {len(to_delete_ids)} 条\n")

# 确认删除
response = input("⚠️  确认删除这些重复记录？(yes/no): ")
if response.lower() != 'yes':
    print("❌ 操作已取消")
    connections.disconnect('default')
    exit(0)

# 批量删除
print("\n🗑️  开始删除重复记录...")
batch_size = 500
deleted_count = 0

for i in tqdm(range(0, len(to_delete_ids), batch_size), desc="删除进度"):
    batch_ids = to_delete_ids[i:i+batch_size]
    expr = f"id in {batch_ids}"
    result = collection.delete(expr)
    deleted_count += len(batch_ids)

# 刷新collection（强制写入）
print("\n💾 刷新数据到磁盘...")
collection.flush()

# 等待删除完成
import time
print("⏳ 等待删除操作完成...")
time.sleep(3)

# 释放并重新加载
print("🔄 释放并重新加载collection...")
collection.release()
time.sleep(2)
collection.load()
time.sleep(2)

final_count = collection.num_entities

print("\n" + "="*60)
print("✅ 清理完成！")
print("="*60)
print(f"清理前: {len(all_results)} 条")
print(f"清理后: {final_count} 条")
print(f"删除了: {len(all_results) - final_count} 条重复数据")
print(f"唯一Task数量: {len(task_records)}")
print("="*60)

connections.disconnect('default')
