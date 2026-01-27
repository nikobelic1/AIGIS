#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@Author: qingmu
@Date: 2024-06-24 19:42
@Description: 
"""

from tqdm import tqdm
from sentence_transformers import SentenceTransformer, util
import json

model = SentenceTransformer('paraphrase-MiniLM-L6-v2')

def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)

def extract_subtasks_text(data):
    return [item["Subtasks"] for item in data]

def
gpt_4_data = load_json('gpt-4-turbo_preBLEU.json')
mistral_data = load_json('mistral_example_1.5w_preBLEU.json')
deepseek_data = load_json('deepseek_preBLEU.json')
gpt_data = load_json('gpt-3.5-turbo_preBLEU.json')

# 提取文本
gpt_4_texts = extract_subtasks_text(gpt_4_data)
mistral_texts = extract_subtasks_text(mistral_data)
deepseek_texts = extract_subtasks_text(deepseek_data)
gpt_texts = extract_subtasks_text(gpt_data)

min_length = min(len(gpt_4_texts), len(mistral_texts), len(deepseek_texts), len(gpt_texts))

total_similarity_1 = 0
total_similarity_2 = 0
total_similarity_3 = 0

for i in range(min_length):
    e1 = model.encode(gpt_4_texts[i], convert_to_tensor=True)
    e2 = model.encode(mistral_texts[i], convert_to_tensor=True)
    e3 = model.encode(deepseek_texts[i], convert_to_tensor=True)
    e4 = model.encode(gpt_texts[i], convert_to_tensor=True)

    total_similarity_1 += util.pytorch_cos_sim(e1, e2)
    total_similarity_2 += util.pytorch_cos_sim(e1, e3)
    total_similarity_3 += util.pytorch_cos_sim(e1, e4)
    
if min_length > 0:
    average_similarity_1 = total_similarity_1 / min_length
    average_similarity_2 = total_similarity_2 / min_length
    average_similarity_3 = total_similarity_3 / min_length
    print(f"Average Cosine Similarity between corresponding texts from gpt4 and mistral: {average_similarity_1}")
    print(f"Average Cosine Similarity between corresponding texts from gpt4 and Deepseek: {average_similarity_2}")
    print(f"Average Cosine Similarity between corresponding texts from gpt4 and gpt3.5: {average_similarity_3}")
else:
    print("No texts to compare.")