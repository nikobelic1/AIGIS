# -*- coding: utf-8 -*-
"""
Created on Tue Jul 30 10:43:01 2024

@author: 10175
"""

from transformers import LlamaTokenizer, LlamaForCausalLM, GenerationConfig, pipeline, AutoModelForCausalLM, AutoTokenizer, set_seed
from langchain.llms import HuggingFacePipeline
from langchain import PromptTemplate, LLMChain
from peft import LoraConfig, PeftModel, TaskType
from langchain_experimental.llms.ollama_functions import OllamaFunctions

import torch
import json
import os

def generate_subtasks_1(task: str, toolsets: str, llm):
    task_split_prompt_template = """
    You are a helpful GIS assistant.
    Your objective is to break the task down into multiple subtasks, and the number of sub-tasks should not exceed 5.
    
    The toolsets information is here.
    {toolsets}
    
    Begin! 
    Describe subtasks in as much detail and logic as possible. Do not response anything unrelated to the subtask. Please keep important informations such as computing formula... 
    Remeber to ouput a JSON object.
    
    Please complete this task. 
    """
    prompt = PromptTemplate(
        template=task_split_prompt_template,
        partial_variables={"toolsets":toolsets},
    )
    prompt = prompt.format()
    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": task+" Please break the task down into 3 subtasks."},
    ]
    
    pipe = pipeline( 
    "text-generation", 
    model=model, 
    tokenizer=tokenizer,
    ) 

    generation_args = { 
    "max_new_tokens": 4000, 
    "return_full_text": False, 
    "temperature": 0.9, 
    "do_sample": True, 
    } 

    output = pipe(messages, **generation_args) 
    response = output[0]['generated_text']
    print("###########################response###############################")
    print(response) 
    
    # text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
    
    # model_inputs = tokenizer([text], return_tensors="pt").to('cuda')
    
    # generated_ids = model.generate(
    #     model_inputs.input_ids,
    #     max_new_tokens=2048,
        
    #     temperature=0.6,
    #     do_sample = True,
        
    #     eos_token_id=tokenizer.encode('<|endoftext|>')[0]
    # )
    
    # outputs = generated_ids.tolist()[0][len(model_inputs[0]):]
    # response = tokenizer.decode(outputs).split('<|end|>')[0]
    # response = tokenizer.decode(list(filter(lambda x: x != -100, outputs))).split('<|end|>')[0]
    
    # outputs = model.generate(**model_inputs, do_sample=True, max_new_tokens=120)
    # response= tokenizer.decode(outputs[0], skip_special_tokens=True)
    # print("##################################################")
    # print(response)
    
if torch.cuda.is_available():
    #获取GPU设备数量
    device_count = torch.cuda.device_count()
    #列出可用GPU设备
    for i in range(device_count):
        print(f"GPU{i}:{torch.cuda.get_device_name(i)}")
else:
    print("CUDA is not available. No GPU device found.")
os.environ["CUDA_VISIBLE_DEVICES"] = '0, 1, 2, 3'
print(torch.cuda.device_count())
print("###################")


model_path = "/data/fj/model/Phi-3-mini-4k-instruct/"
lora_path = "/data/fj/finetuning/Phi-3-mini-4k-instruct/FinetuneModel" # lora权重路径

# 加载tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_path, padding_side='left')

# 加载模型
model = AutoModelForCausalLM.from_pretrained(model_path, device_map="auto",torch_dtype=torch.bfloat16,)
set_seed(2024)
llm = PeftModel.from_pretrained(model, model_id=lora_path)



First_task = ""
# 打开文件
with open('/home/fj/.local/my_lib/Python/AI GIS System/Quesstion/GIS Competition/First_Task.txt', 'r', encoding='utf-8') as file:
    # 读取文件内容
    First_task = file.read()
    file.close()
Level = 1
ID = 1
Task_list = {"Task": First_task,
             "Level":Level,
             "ID":ID,}
print("#####################################Task###############################")
print(First_task)

# data_list = [r'data\landuse.shp', 
#               r'data\river.shp',
#               r'data\road.shp',
#               r'data\mansion_and_community.shp',
#               r'data\parcel_collection_points.xls',
#               r'data\candidate_landfill.xls',
#               r'data\community_population.xls']
# print("##################################data_info############################")
# print(data_list)
# toolsets = ''
# Tools_Path = "C://Users//10175//Desktop//GPT//Python//AI GIS System//demo//tools_json"
# data = []
# for filename in os.listdir(Tools_Path):
#     # 检查文件扩展名是否为.json
#     if filename.endswith('.json'):
#         file_path = os.path.join(Tools_Path, filename)
#         # 打开并读取JSON文件
#         with open(file_path, 'r', encoding='UTF-8') as file:
#             data.append(json.load(file))
#             file.close()
#             # 处理数据
# for i in data:
#     tep_str = str(i)
#     toolsets = toolsets + tep_str
Tools_Path = "/home/fj/.local/my_lib/Python/AI GIS System/demo/tools/Tools_json"
file_path = "/home/fj/.local/my_lib/Python/AI GIS System/demo/tools/toolsets.json"
toolsets = ""
with open(file_path, 'r', encoding='UTF-8') as file:
    toolsets = str(json.load(file))
    file.close()
print("##################################toolsets############################")
print(toolsets)    
##################################################################################
#+++++++++++++++++++++++++++++++++++一级任务分解+++++++++++++++++++++++++++++++++++
##################################################################################    
res_1 = generate_subtasks_1(First_task, toolsets, llm)   
# print("################################rect_judgement########################")    
# react_Flag = 1
# while True:
#     isRight = react_subtasks(First_task, res_1, llm)
#     print(isRight.content)
#     if(isRight.content == 'Yes' or isRight.content == 'yes' or react_Flag == 4):
#         res_2 = generate_subtasks_1(First_task, toolsets, llm)
#         for i in range(2):
#             Best = react_thebest(First_task, res_1, res_2, llm)
#             print(Best.content)
#             if(Best.content == '1'): res_1 = res_1
#             else: res_1 = res_2
#             res_2 = generate_subtasks_1(First_task, toolsets, llm)
            
#         break
#     else:
#         res_1 = generate_subtasks_1(First_task, toolsets, llm)
#         react_Flag = react_Flag + 1
# if(react_Flag == 4):
#     print("#####################Break Information############################")
#     print("总任务-子任务：拆解错误。")
# print("##################################subtasks############################")
# print(res_1['subtasks'])

# Level = 2
# ID = 1
# A_Subtasks=[]
# for i in res_1['subtasks']:
#     tep={'Task':i['task_description'],
#           'ID':ID,
#           'Level':Level,
#         }
#     A_Subtasks.append(tep)
#     ID = ID + 1
# Task_list.update({'A_Subtasks': A_Subtasks,})

# json_data = json.dumps(Task_list, indent=4)# 将字典转换为 JSON 格式的字符串
# # 写入文件
# with open('/home/fj/.local/my_lib/Python/AI GIS System/temp/Task_list_level1.json', 'w') as file_w:
#     file_w.write(json_data)
#     file_w.close()
##################################################################################
#+++++++++++++++++++++++++++++++++++二级任务分解+++++++++++++++++++++++++++++++++++
################################################################################## 
# with open('C://Users//10175//Desktop//GPT//Python//AI GIS System//temp//Task_list_level1.json', 'r') as file_r:
#     Task_list = json.load(file_r)
#     file_r.close()
# index = 0
# for A_task in Task_list['A_Subtasks']:
#     task2 = A_task['Task']
#     task1 = Task_list['Task']
#     res_1 = generate_subtasks_2(task2, toolsets, llm)
#     react_Flag = 1
#     while True:
#         isRight = react_subtasks(task2, res_1, llm)
#         print(isRight.content)
#         if(isRight.content == 'Yes' or isRight.content == 'yes' or react_Flag == 4):
#             res_2 = generate_subtasks_2(task2, toolsets, llm)
#             for i in range(2):
#                 Best = react_thebest(task2, res_1, res_2, llm)
#                 print(Best.content)
#                 if(Best.content == '1'): res_1 = res_1
#                 else: res_1 = res_2
#                 res_2 = generate_subtasks_2(task2, toolsets, llm)               
#             break
#         else:
#             res_1 = generate_subtasks_2(task2, toolsets, llm)
#             react_Flag = react_Flag + 1
#     if(react_Flag == 4):
#         print("#####################Break Information############################")
#         print("总任务-子任务：拆解错误。")
#     print("##################################subtasks############################")
#     print(res_1['subtasks'])
#     Level = 3
#     ID = 1
#     B_Subtasks=[]
#     for i in res_1['subtasks']:
#         tep={'Task':i['task_description'],
#               'ID':ID,
#               'Level':Level,
#               'Toolset_choose':i['toolset_choose'],
#             }
#         B_Subtasks.append(tep)
#         ID = ID + 1
#     Task_list['A_Subtasks'][index].update({'B_Subtasks': B_Subtasks,})
#     index = index + 1
# json_data = json.dumps(Task_list, indent=4)# 将字典转换为 JSON 格式的字符串
# # 写入文件
# with open('C://Users//10175//Desktop//GPT//Python//AI GIS System//temp//Task_list_level2.json', 'w') as file_w:
#     file_w.write(json_data)
#     file_w.close()
    
##################################################################################
#+++++++++++++++++++++++++++三级任务分解（工具匹配）++++++++++++++++++++++++++++++#
##################################################################################

# with open('C://Users//10175//Desktop//GPT//Python//AI GIS System//temp//Task_list_level2.json', 'r') as file_r:
#     Task_list = json.load(file_r)
#     file_r.close()
# index = 0
# Scratchpad = ""
# task1 = Task_list['Task']
# for A_task in Task_list['A_Subtasks']:
#     task2 = A_task['Task']
#     c_index = 0
#     for B_task in A_task['B_Subtasks']:
#         task3 = B_task['Task']
#         tool_list = ""
#         for Toolset in B_task['Toolset_choose']:
#             ToolsetPath = os.path.join(Tools_Path, Toolset + '.json')
#             toolsets = []
#             with open(ToolsetPath, 'r', encoding='utf-8') as file_r:
#                 toolsets = json.load(file_r)
#                 file_r.close()
#             tool_list = tool_list + str(toolsets[0]['tools']) + '\n'
#         res_1 = generate_subtasks_3(task2, task3, Scratchpad, tool_list, llm)
#         react_Flag = 1
#         while True:
#             isRight = react_plans(task3, res_1, llm)
#             print(isRight.content)
#             if(isRight.content.find('Yes') != -1 or isRight.content.find('yes') != -1 or react_Flag == 4):
#                 # res_2 = generate_subtasks_3(task2, task3, Scratchpad, toolsets, llm)
#                 # for i in range(2):
#                 #     Best = react_thebest_plan(task3, res_1, res_2, llm)
#                 #     print(Best.content)
#                 #     if(Best.content == '1'): res_1 = res_1
#                 #     else: res_1 = res_2
#                 #     res_2 = generate_subtasks_3(task2, task3, Scratchpad, toolsets, llm)               
#                 break
#             else:
#                 res_1 = generate_subtasks_3(task2, task3, Scratchpad, toolsets, llm)
#                 react_Flag = react_Flag + 1
#         if(react_Flag == 4):
#             print("#####################Break Information########################")
#             print("总任务-子任务：拆解错误。")
#         print("##################################plans############################")
#         print(res_1['plans'])
#         Scratchpad = Scratchpad + 'Previous task: ' + res_1['subtasks'] + '\n' 
#         Scratchpad = Scratchpad + 'Previous plan: ' + str(res_1['plans'][len(res_1['plans'])-1]) + '\n'
#         Level = 4
#         ID = 1
#         C_Subtasks=[]
#         for i in res_1['plans']:
#             tep={'Task':i['plan'],
#                   'ID':ID,
#                   'Level':Level,
#                   'Tool_choose':i['tool'],
#                   # 'Args':i['args'],
#                 }
#             C_Subtasks.append(tep)
#             ID = ID + 1
#         Task_list['A_Subtasks'][index]['B_Subtasks'][c_index].update({'C_Subtasks': C_Subtasks,})
#         c_index = c_index + 1
#     index = index + 1
# json_data = json.dumps(Task_list, indent=4)# 将字典转换为 JSON 格式的字符串
# # 写入文件
# with open('C://Users//10175//Desktop//GPT//Python//AI GIS System//temp//Task_list_levle3.json', 'w') as file_w:
#     file_w.write(json_data)
#     file_w.close()





 
# print("################################Res###################################")
# print(res_2)

# subtasks = res['subtasks']
# data_info = res['data_information']
# scratchpad = []
# for subtask in subtasks:
#     plan = generate_plans(First_task, subtask, scratchpad, data_info)
#     scratchpad.extend(plan['plans'])
#     print("##############################Plan#################################")
#     print(plan)



