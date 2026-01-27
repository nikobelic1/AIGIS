from openai import OpenAI
import json
import numpy as np

def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)
    
def extract_subtasks(data):
    subtasks = []
    for item in data:
        subtasks.append(item['SubTasks'])
    return subtasks

def extract_tool(data):
    subtasks = []
    for item in data:
        subtasks.append(item['Tool'])
    return subtasks

# def calculate_similarity(tool1, tool2, key:str, model):
#     client = OpenAI(base_url="https://yunwu.ai/v1", api_key=key)
#     messages = [
#     {
#         "role": "system",
#         "content": "Please as an expert in geographic information science who can skillfully use GIS knowledge to solve relevant problems." 
#     }, 
#     {
#         "role": "user",
#         "content": f"Compare the similarity between the following two tools. Please evaluate based on content similarity and professionalism. Tool1 is the reference text, and tool2 is the machine-generated text.\n\ntool1: {tool1}\ntool2: {tool2}\n\nPlease provide only a floating-point number between 0 and 1, with no other content."
#     }]
#     response = client.chat.completions.create(
#         model=model,  # 或者使用 gpt-4 或其他适合的模型
#         messages=messages,
#         max_tokens=200,
#         temperature=0.5
#     )
#     return response.choices[0].message.content

def calculate_similarity(tool1, tool2, key:str, model):
    client = OpenAI(base_url="https://yunwu.ai/v1", api_key=key)
    messages = [
    {
        "role": "system",
        "content": "Please as an expert in geographic information science who can skillfully use GIS knowledge to solve relevant problems." 
    }, 
    {
        "role": "user",
        "content": f"Compare the similarity between the following two GIS task decompositions. Please evaluate based on content similarity, logical flow, and technical accuracy. SubTasks1 is the reference decomposition, and SubTasks2 is the machine-generated decomposition.\n\nSubTasks1: {tool1}\n\nSubTasks2: {tool2}\n\nConsider:\n- Do both decompositions achieve the same overall goal?\n- Are the key GIS operations (buffer, overlay, selection, etc.) consistent?\n- Is the logical sequence of steps reasonable?\n- Are the technical details (distances, criteria) comparable?\n\nPlease provide only a floating-point number between 0 and 1, with no other content."
    }]
    response = client.chat.completions.create(
        model=model,  # 或者使用 gpt-4 或其他适合的模型
        messages=messages,
        max_tokens=200,
        temperature=0.5
    )
    return response.choices[0].message.content

def Caculate_GPT_Score(ref_texts:str, cand_texts:str, key:str, model = "gpt-4-turbo"):
    gpt_4_data = load_json(ref_texts)
    mistral_data = load_json(cand_texts) 
    case_subtasks = extract_subtasks(gpt_4_data)
    phi_subtasks = extract_subtasks(mistral_data)
    
    score = []
    for subtask1,subtask2 in zip(case_subtasks, phi_subtasks):
        result = calculate_similarity(subtask1, subtask2, key, model)
        # print(f"GPT-4 Response:\n{result}\n")  # 确认 GPT-4 生成的文本结构
        # score_line = result.split('\n')[0]  # 获取评分行
        try:
            cleaned_result = result.strip()
            score.append(float(cleaned_result))
        except ValueError:
            score.append(1)  # 默认高分
            
    ave_score = np.sum(score) / len(score)
    return ave_score, score


def Caculate_GPT_Score_Tool(ref_texts: str, cand_texts: str, key: str, model="gpt-4-turbo"):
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