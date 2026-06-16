"""
直接从toolRAG数据库中删除重复记录
保留每个Subtask的第一条记录，删除其余重复项
"""

from pymilvus import connections, Collection, db
from collections import defaultdict
from tqdm import tqdm
import time

# 连接到Milvus
print("🔗 连接到Milvus...")
connections.connect(host='10.195.196.211', port='19530')
db.using_database('toolRAG')

collection = Collection('toolRAG_collection')
collection.load()

print(f"📊 原始记录数: {collection.num_entities}\n")

# 查询所有记录（分批查询避免超过limit限制）
print("🔍 读取所有数据...")
all_results = []
batch_size = 10000
offset = 0

while True:
    batch = collection.query(
        expr='id >= 0',
        output_fields=['id', 'Tool', 'Subtask', 'Content'],
        limit=batch_size,
        offset=offset
    )
    if not batch:
        break
    all_results.extend(batch)
    offset += len(batch)
    print(f"   已读取 {len(all_results)} 条...")
    if len(batch) < batch_size:
        break

print(f"✅ 读取了 {len(all_results)} 条记录\n")

# 按Subtask分组，找出重复记录
print("🔍 分析重复数据...")
subtask_records = defaultdict(list)
for record in all_results:
    subtask = record['Subtask']
    subtask_records[subtask].append(record)

# 统计重复情况
duplicate_subtasks = {subtask: records for subtask, records in subtask_records.items() if len(records) > 1}
print(f"⚠️  发现 {len(duplicate_subtasks)} 个重复的Subtask")
print(f"📋 唯一Subtask数量: {len(subtask_records)}\n")

if not duplicate_subtasks:
    print("✅ 没有发现重复数据！")
    connections.disconnect('default')
    exit(0)

# 显示重复最多的前5个Subtask
print("📊 重复次数最多的Subtask:")
sorted_duplicates = sorted(duplicate_subtasks.items(), key=lambda x: len(x[1]), reverse=True)
for i, (subtask, records) in enumerate(sorted_duplicates[:5], 1):
    subtask_preview = subtask[:60] + '...' if len(subtask) > 60 else subtask
    print(f"   {i}. [{len(records):2d}次] {subtask_preview}")

# 收集要删除的ID
to_delete_ids = []
kept_count = 0

print("\n🗑️  准备删除重复记录...")
for subtask, records in duplicate_subtasks.items():
    # 保留第一条，删除其余
    kept_count += 1
    to_delete = records[1:]  # 跳过第一条
    to_delete_ids.extend([r['id'] for r in to_delete])

print(f"   保留记录: {kept_count + (len(subtask_records) - len(duplicate_subtasks))} 条")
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
print(f"唯一Subtask数量: {len(subtask_records)}")
print("="*60)

connections.disconnect('default')
