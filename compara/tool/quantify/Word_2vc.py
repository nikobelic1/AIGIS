import json
import numpy as np
from gensim.models import Word2Vec
from sklearn.metrics.pairwise import cosine_similarity
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import nltk

# 加载 JSON 数据
def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)

# 提取 Subtasks 描述文本
def extract_subtasks_text(data):
    return [item["Subtasks"] for item in data]

# 预处理文本（去除停用词和标点符号）
def preprocess_text(text):
    stop_words = set(stopwords.words('english'))
    tokens = word_tokenize(text)
    filtered_tokens = [word.lower() for word in tokens if word.isalnum() and word.lower() not in stop_words]
    return filtered_tokens

# 计算文本的 Word2Vec 向量
def get_word2vec_embedding(text, model):
    tokens = preprocess_text(text)
    embeddings = [model.wv[word] for word in tokens if word in model.wv]
    if embeddings:
        embedding = np.mean(embeddings, axis=0)
    else:
        embedding = np.zeros(model.vector_size)  # 当所有词都不在模型中时，返回零向量
    return embedding

# 计算两个文本之间的余弦相似度
def calculate_cosine_similarity(text1, text2, model):
    embedding1 = get_word2vec_embedding(text1, model)
    embedding2 = get_word2vec_embedding(text2, model)
    cosine_sim = cosine_similarity([embedding1], [embedding2])
    return cosine_sim[0][0]

# 训练 Word2Vec 模型
def train_word2vec_model(texts):
    processed_texts = [preprocess_text(text) for text in texts]
    model = Word2Vec(sentences=processed_texts, vector_size=100, window=5, min_count=1, workers=4)
    return model

# 主函数
def main():
    # 加载数据
    gpt_4_data = load_json('gpt-4-turbo_preBLEU.json')
    mistral_data = load_json('mistral_example_1.5w_preBLEU.json')
    deepseek_data = load_json('deepseek_preBLEU.json')
    gpt_data = load_json('gpt-3.5-turbo_preBLEU.json')
    
    # 提取文本
    gpt_4_texts = extract_subtasks_text(gpt_4_data)
    mistral_texts = extract_subtasks_text(mistral_data)
    deepseek_texts = extract_subtasks_text(deepseek_data)
    gpt_texts = extract_subtasks_text(gpt_data)
    
    # 确保两个列表长度相等或处理长度不等的情况
    min_length = min(len(gpt_4_texts), len(mistral_texts), len(deepseek_texts), len(gpt_texts))

    # 分别训练 Word2Vec 模型
    model_1 = train_word2vec_model(gpt_4_texts + mistral_texts)
    model_2 = train_word2vec_model(gpt_4_texts + deepseek_texts)
    model_3 = train_word2vec_model(gpt_4_texts + gpt_texts)
    
    # 计算相同索引位置文本之间的余弦相似度
    total_similarity_1 = 0
    total_similarity_2 = 0
    total_similarity_3 = 0
    
    for i in range(min_length):
        similarity_1 = calculate_cosine_similarity(gpt_4_texts[i], mistral_texts[i], model_1)
        similarity_2 = calculate_cosine_similarity(gpt_4_texts[i], deepseek_texts[i], model_2)
        similarity_3 = calculate_cosine_similarity(gpt_4_texts[i], gpt_texts[i], model_3)
        
        total_similarity_1 += similarity_1
        total_similarity_2 += similarity_2
        total_similarity_3 += similarity_3
    
    # 计算平均相似度
    if min_length > 0:
        average_similarity_1 = total_similarity_1 / min_length
        average_similarity_2 = total_similarity_2 / min_length
        average_similarity_3 = total_similarity_3 / min_length
        print(f"Average Cosine Similarity between corresponding texts from gpt4 and mistral: {average_similarity_1}")
        print(f"Average Cosine Similarity between corresponding texts from gpt4 and Deepseek: {average_similarity_2}")
        print(f"Average Cosine Similarity between corresponding texts from gpt4 and gpt3.5: {average_similarity_3}")
    else:
        print("No texts to compare.")

if __name__ == "__main__":
    main()

