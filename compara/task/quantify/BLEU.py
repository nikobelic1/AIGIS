# BLEU（Bilingual Evaluation Understudy）是一种广泛使用的机器翻译评估指标，它通过比较机器翻译输出与人工翻译的参考文本之间的相似度来评分。
# BLEU得分范围从0到1，得分越高，表示机器翻译的质量越接近人工翻译的水平。

import json
import nltk
from nltk.translate.bleu_score import sentence_bleu,SmoothingFunction
from nltk.tokenize import word_tokenize

# 读取JSON文件
def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)
    
def Caculate_BLEU_Score(ref_texts:str, cand_texts:str):
    # print("######################Read File###############################")
    # ref_texts = load_json('./Data/case_test2.json')
    # cand_texts = load_json('./Data/phi-3-r-2.json')
    ref_texts = load_json(ref_texts)
    cand_texts = load_json(cand_texts)
    # print("######################Success Read File#######################")

    smoothie = SmoothingFunction().method4
    scores = []
    for i in range(len(ref_texts)):
        reference = [word_tokenize(ref_texts[i]['SubTasks'])]  # 对参考文本进行分词
        candidate = word_tokenize(cand_texts[i]['SubTasks'])  # 对第一个候选文本进行分词
        # 计算BLEU分数
        # 计算BLEU分数，仅使用unigram , 同时转化为百分比形式
        bleu_score = sentence_bleu(reference, candidate, weights=(1, 0, 0, 0) , 
                                   smoothing_function=SmoothingFunction().method4)
        # print(bleu_score1)
        scores.append(bleu_score)
    avg_bleu = sum(scores) / len(scores)

    # print("######################Scores#######################")
    # print(str(avg_bleu))
    
    return avg_bleu, scores


def Caculate_BLEU_Score_Tool(ref_texts: str, cand_texts: str):
    # print("######################Read File###############################")
    ref_texts = load_json(ref_texts)
    cand_texts = load_json(cand_texts)
    # print("######################Success Read File#######################")

    smoothie = SmoothingFunction().method4
    scores = []
    for i in range(len(ref_texts)):
        reference = [word_tokenize(ref_texts[i]['Tool'])]  # 对参考文本进行分词
        candidate = word_tokenize(cand_texts[i]['Tool'])  # 对第一个候选文本进行分词
        # 计算BLEU分数
        # 计算BLEU分数，仅使用unigram , 同时转化为百分比形式
        bleu_score = sentence_bleu(reference, candidate, weights=(1, 0, 0, 0),
                                   smoothing_function=SmoothingFunction().method4)
        scores.append(bleu_score)
    avg_bleu = sum(scores) / len(scores)

    # print("######################Scores#######################")
    # print(str(avg_bleu))

    return avg_bleu, scores