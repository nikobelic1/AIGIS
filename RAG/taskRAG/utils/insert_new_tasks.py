#!/usr/bin/env python3
"""Insert new task decomposition examples into taskRAG Milvus collection."""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from _insertData import MilvusDataInserter, read_json_file

inserter = MilvusDataInserter(
    milvus_uri="http://10.195.196.211:19530",
    db_name="taskRAG",
    openai_base_url="https://yunwu.ai/v1",
    openai_api_key="sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf"
)

file_path = os.path.join(os.path.dirname(__file__), "..", "data", "613.json")
json_data = read_json_file(file_path)

if json_data is not None:
    print(f"Loaded {len(json_data)} documents")
    for i, doc in enumerate(json_data):
        print(f"\n  Entry {i}: {doc['Task'][:80]}...")

    result = inserter.batch_insert_documents(
        collection_name="taskRAG_collection",
        documents=json_data,
        batch_size=10
    )

    print(f"\n=== Insert Result ===")
    for k, v in result.items():
        print(f"  {k}: {v}")

    if result['success']:
        print("\n✅ All documents inserted successfully!")
    else:
        print(f"\n⚠️  Partial failure: {len(result.get('failed_documents', []))} documents failed")
else:
    print("Failed to read JSON file")
