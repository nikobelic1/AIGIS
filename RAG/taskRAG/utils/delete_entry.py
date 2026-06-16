#!/usr/bin/env python3
"""Delete specific entries from taskRAG Milvus collection."""

from pymilvus import MilvusClient

client = MilvusClient(uri="http://10.195.196.211:19530", db_name="taskRAG")

# Delete the problematic "Raster to vector conversion with spatial filtering" entry
results = client.query(
    collection_name="taskRAG_collection",
    filter='Task like "Raster to vector conversion with spatial filtering%"',
    output_fields=["id", "Task"],
    limit=5
)
print(f"Found {len(results)} matching entries:")
for r in results:
    print(f"  id={r['id']}, Task={r['Task'][:100]}")

if results:
    ids = [r['id'] for r in results]
    client.delete(collection_name="taskRAG_collection", ids=ids)
    print(f"\n✅ Deleted {len(ids)} entries")
else:
    print("No matching entries found")
