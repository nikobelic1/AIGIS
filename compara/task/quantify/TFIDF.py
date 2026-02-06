# TF-IDF（Term Frequency-Inverse Document Frequency）是一种在信息检索和文本挖掘中广泛使用的权重计算方法。
# 它通过评估一个词在文档集合或语料库中的重要性来工作。
# TF-IDF的值随着单词在文档中出现次数的增加而增大，同时随着单词在语料库中出现的频率增多而减小。
# 这种方法可以帮助识别文档中的关键术语，并在搜索引擎优化、文本挖掘、文档分类和聚类等领域有着广泛的应用。

import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# 加载 JSON 数据
def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)

# 提取 Subtasks 描述文本
def extract_subtasks_text(data):
    return [item["SubTasks"] for item in data]

def extract_tool_text(data):
    return [item["Tool"] for item in data]

# 计算两个文本之间的余弦相似度
def calculate_cosine_similarity(text1, text2):
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform([text1, text2])
    cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
    return cosine_sim[0][0]

# 主函数
def Caculate_TFIDF_Score(ref_texts:str, cand_texts:str):
    # 加载数据    
    gpt_4_data = load_json(ref_texts)
    mistral_data = load_json(cand_texts)    
    # 提取文本
    gpt_4_texts = extract_subtasks_text(gpt_4_data)
    mistral_texts = extract_subtasks_text(mistral_data)    
    # 确保两个列表长度相等或处理长度不等的情况
    min_length = min(len(gpt_4_texts), len(mistral_texts))    
    # 计算相同索引位置文本之间的余弦相似度
    total_similarity_1 = 0
    
    scores = []
    for i in range(min_length):        
        similarity_1 = calculate_cosine_similarity(gpt_4_texts[i], mistral_texts[i])  
        scores.append(similarity_1)      
        total_similarity_1 += similarity_1
    
    # 计算平均相似度
    if min_length > 0:
        average_similarity_1 = total_similarity_1 / min_length
        return average_similarity_1, scores
    else:
        print("No texts to compare.")


def Caculate_TFIDF_Score_Tool(ref_texts: str, cand_texts: str):
    # 加载数据
    gpt_4_data = load_json(ref_texts)
    mistral_data = load_json(cand_texts)
    # 提取文本
    gpt_4_texts = extract_tool_text(gpt_4_data)
    mistral_texts = extract_tool_text(mistral_data)
    # 确保两个列表长度相等或处理长度不等的情况
    min_length = min(len(gpt_4_texts), len(mistral_texts))
    # 计算相同索引位置文本之间的余弦相似度
    total_similarity_1 = 0

    scores = []
    for i in range(min_length):
        similarity_1 = calculate_cosine_similarity(gpt_4_texts[i], mistral_texts[i])
        scores.append(similarity_1)
        total_similarity_1 += similarity_1

    # 计算平均相似度
    if min_length > 0:
        average_similarity_1 = total_similarity_1 / min_length
        return average_similarity_1, scores
    else:
        print("No texts to compare.")

