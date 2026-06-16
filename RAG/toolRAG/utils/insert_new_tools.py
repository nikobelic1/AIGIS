#!/usr/bin/env python3
"""Insert new tool selection examples into toolRAG Milvus collection."""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from _insertData import MilvusDataInserter, read_json_file

inserter = MilvusDataInserter(
    milvus_uri="http://10.195.196.211:19530",
    db_name="toolRAG",
    openai_base_url="https://yunwu.ai/v1",
    openai_api_key="sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf"
)

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
files = [
    "阿萨姆_tool_selection.json",
    "菲波_tool_selection.json",
]

for file_name in files:
    file_path = os.path.join(data_dir, file_name)
    print(f"\n{'='*60}")
    print(f"Processing: {file_name}")
    print(f"{'='*60}")

    json_data = read_json_file(file_path)
    if json_data is None:
        print(f"❌ Failed to read {file_name}")
        continue

    print(f"Loaded {len(json_data)} documents")
    for i, doc in enumerate(json_data):
        print(f"  [{i+1}] {doc['Subtask'][:70]}... → {doc['Tool']}")

    result = inserter.batch_insert_documents(
        collection_name="toolRAG_collection",
        documents=json_data,
        batch_size=10
    )

    print(f"\n--- Result for {file_name} ---")
    for k, v in result.items():
        print(f"  {k}: {v}")

    if result['success']:
        print(f"✅ {file_name}: All {result['inserted_documents']} documents inserted!")
    else:
        print(f"⚠️  {file_name}: Partial failure — {len(result.get('failed_documents', []))} failed")

print("\nDone.")
