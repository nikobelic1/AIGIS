from openai import OpenAI
import json
import numpy as np

def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)
    
def extract_subtasks(data):
    subtasks = []
    for item in data:
        subtasks.append(item['Subtask'])
    return subtasks

def extract_tool(data):
    subtasks = []
    for item in data:
        subtasks.append(item['Tool'])
    return subtasks

def calculate_similarity(tool1, tool2, key:str, model):
    client = OpenAI(base_url="https://yunwu.ai/v1", api_key=key)
    messages = [
    {
        "role": "system",
        "content": "Please as an expert in geographic information science who can skillfully use GIS knowledge to solve relevant problems." 
    }, 
    {
        "role": "user",
        "content": f"""Compare the similarity between the following two GIS tools. 

Tool1 (Reference): {tool1}
Tool2 (Generated): {tool2}

Evaluation Guidelines (Be Lenient):
- 0.9-1.0: Same tool/function, minor wording differences acceptable
- 0.7-0.9: Similar tools achieving the same GIS objective with slightly different approaches
- 0.5-0.7: Related tools in the same category but different specific methods
- 0.3-0.5: Different tools but applicable to similar GIS tasks
- 0.0-0.3: Completely unrelated tools

Focus on functional equivalence rather than exact wording. If both tools can accomplish the same GIS task, give a high score.

Provide only a floating-point number between 0 and 1, no other text."""
    }]
    response = client.chat.completions.create(
        model=model,  # 或者使用 gpt-4 或其他适合的模型
        messages=messages,
        max_tokens=200,
        temperature=0.5
    )
    return response.choices[0].message.content

def Caculate_GPT_Score(ref_texts:str, cand_texts:str, key:str, model = "gpt-4o"):
    gpt_4_data = load_json(ref_texts)
    mistral_data = load_json(cand_texts) 
    case_subtasks = extract_subtasks(gpt_4_data)
    phi_subtasks = extract_subtasks(mistral_data)
    
    score = []
    for subtask1,subtask2 in zip(case_subtasks, phi_subtasks):
        result = calculate_similarity(subtask1, subtask2, key, model)
        # print(f"GPT-4 Response:\n{result}\n")  # 确认 GPT-4 生成的文本结构
        score_line = result.split('\n')[0]  # 获取评分行
        try:
            score.append(int(score_line.split(' ')[0]))  # 提取评分
        except ValueError:
            score.append(10)  # 默认高分
            
    return np.sum(score) / len(score)


def Caculate_GPT_Score_Tool(ref_texts: str, cand_texts: str, key: str, model="gpt-4o"):
    gpt_4_data = load_json(ref_texts)
    mistral_data = load_json(cand_texts)
    case_subtasks = extract_tool(gpt_4_data)
    phi_subtasks = extract_tool(mistral_data)

    score = []
    for subtask1, subtask2 in zip(case_subtasks, phi_subtasks):
        try:
            result = calculate_similarity(subtask1, subtask2, key, model)
            score.append(float(result))
            print(f"GPT-4 Response:\n{result}\n")  # 确认 GPT-4 生成的文本结构
        except:
            score.append(0)  # 默认底分

    ave_score = np.sum(score) / len(score)
    return ave_score, score