# ROUGE（Recall-Oriented Understudy for Gisting Evaluation）是一套常用于评估自动文摘和机器翻译质量的评价指标。
# 它通过比较生成的摘要或翻译与参考摘要（通常是人工生成的）之间的重叠词语或短语来衡量它们之间的相似度。
# ROUGE指标的计算基于召回率，即生成文本覆盖参考文本内容的程度。

import json
from rouge_score import rouge_scorer

# 读取JSON文件
def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)
   
def Calculate_Rouge_Score(ref_texts: str, cand_texts: str):
    scorer = rouge_scorer.RougeScorer(['rouge1'], use_stemmer=True)
    scores = {'precision': 0, 'recall': 0, 'fmeasure': 0}
    
    ref_texts = load_json(ref_texts)
    cand_texts = load_json(cand_texts)
    count = len(ref_texts)

    final_score = {}
    final_score['precision'] = []
    final_score['recall'] = []
    final_score['fmeasure'] = []
    for ref, cand in zip(ref_texts, cand_texts):
        score = scorer.score(ref['SubTasks'], cand['SubTasks'])
        score = score['rouge1']
        final_score['precision'].append(score.precision)
        final_score['recall'].append(score.recall)
        final_score['fmeasure'].append(score.fmeasure)
        scores['precision'] += score.precision
        scores['recall'] += score.recall
        scores['fmeasure'] += score.fmeasure

    # 计算平均值
    avg_scores = {key: val / count for key, val in scores.items()}
    return avg_scores, final_score

def Calculate_Rouge_Score_Tool(ref_texts: str, cand_texts: str):
    scorer = rouge_scorer.RougeScorer(['rouge1'], use_stemmer=True)
    scores = {'precision': 0, 'recall': 0, 'fmeasure': 0}
    ref_texts = load_json(ref_texts)
    cand_texts = load_json(cand_texts)
    count = len(ref_texts)

    final_score = {}
    final_score['precision'] = []
    final_score['recall'] = []
    final_score['fmeasure'] = []
    for ref, cand in zip(ref_texts, cand_texts):
        score = scorer.score(ref['Tool'], cand['Tool'])
        score = score['rouge1']
        final_score['precision'].append(score.precision)
        final_score['recall'].append(score.recall)
        final_score['fmeasure'].append(score.fmeasure)
        scores['precision'] += score.precision
        scores['recall'] += score.recall
        scores['fmeasure'] += score.fmeasure

    # 计算平均值
    avg_scores = {key: val / count for key, val in scores.items()}
    return avg_scores, final_score