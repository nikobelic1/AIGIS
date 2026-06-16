#!/usr/bin/env python
# -*- coding: utf-8 -*-
# paraphrase-MiniLM-L6-v2 是一个由 sentence-transformers 提供的预训练模型，它能够将句子和段落映射到一个384维的密集向量空间，这使得它非常适合用于聚类或语义搜索等任务。
# 这个模型是基于 MiniLM-L6-H384-uncased 预训练模型，并在超过10亿句子对的数据集上进行了微调，使用了对比学习目标，以便模型能够预测出给定句子对中哪两个句子实际上是配对的 

from tqdm import tqdm
from sentence_transformers import SentenceTransformer, util
import json

model = SentenceTransformer('paraphrase-MiniLM-L6-v2', device='cuda:5')

def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)

def extract_subtasks_text(data):
    return [item["SubTasks"] for item in data]

def extract_tool_text(data):
    return [item["Tool"] for item in data]

def Caculate_COSIN_Score(ref_texts:str, cand_texts:str):
    gpt_4_data = load_json(ref_texts)
    mistral_data = load_json(cand_texts) 
    # 提取文本
    gpt_4_texts = extract_subtasks_text(gpt_4_data)
    mistral_texts = extract_subtasks_text(mistral_data)
    min_length = min(len(gpt_4_texts), len(mistral_texts))
    total_similarity_1 = 0

    for i in range(min_length):
        e1 = model.encode(gpt_4_texts[i], convert_to_tensor=True)
        e2 = model.encode(mistral_texts[i], convert_to_tensor=True)

        total_similarity_1 += util.pytorch_cos_sim(e1, e2)
    
    if min_length > 0:
        average_similarity_1 = total_similarity_1 / min_length
        return average_similarity_1.tolist()[0][0]
    else:
        print("No texts to compare.")


def Caculate_COSIN_Score_Tool(ref_texts: str, cand_texts: str):
    gpt_4_data = load_json(ref_texts)
    mistral_data = load_json(cand_texts)
    # 提取文本
    gpt_4_texts = extract_tool_text(gpt_4_data)
    mistral_texts = extract_tool_text(mistral_data)
    min_length = min(len(gpt_4_texts), len(mistral_texts))
    total_similarity_1 = 0

    scores = []
    for i in range(min_length):
        e1 = model.encode(gpt_4_texts[i].lower(), convert_to_tensor=True)
        e2 = model.encode(mistral_texts[i].lower(), convert_to_tensor=True)

        total_similarity_1 += util.pytorch_cos_sim(e1, e2)
        scores.append(util.pytorch_cos_sim(e1, e2).tolist()[0][0])

    if min_length > 0:
        average_similarity_1 = total_similarity_1 / min_length
        return average_similarity_1.tolist()[0][0], scores
    else:
        print("No texts to compare.")