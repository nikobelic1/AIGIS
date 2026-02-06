# -*- coding: utf-8 -*-
"""
Created on Wed Jul 10 10:25:58 2024

@author: 10175
"""
import sys
sys.path.append('/home/fj/.local/my_lib/Python/AI GIS System')

import json
import os
import torch

from langchain_openai import ChatOpenAI
from Multi_task_function import generate_subtasks_1, generate_subtasks_2, generate_subtasks_3, react_subtasks, react_thebest, react_plans, react_thebest_plan
from Phi3MiniLLM import Phi3Mini_LLM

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
lora_path = "/data/fj/finetuning/Phi-3-mini-4k-instruct/FinetuneModel/" # lora权重路径
base_path = "/home/fj/.local/my_lib/Python/AI GIS System/"

llm = Phi3Mini_LLM(model_path, lora_path)

#print("####################### the model availiable test ######################")
# 仅供测试模型正确使用
# response = llm("Extracting water bodies from Landsat-8 image.")
# print(response)
#####################

First_task = ""
# 打开文件
with open(os.path.join(base_path, "Quesstion//GIS Competition//First_Task.txt"), 'r', encoding='utf-8') as file:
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
Tools_Path = os.path.join(base_path, "demo//tools//Tools_json") 
file_path = os.path.join(base_path, "demo//tools//toolsets.json")
toolsets = ""
with open(file_path, 'r', encoding='UTF-8') as file:
    toolsets = str(json.load(file))
    file.close()
print("##################################toolsets############################")
print(toolsets)    
# ##################################################################################
# #+++++++++++++++++++++++++++++++++++一级任务分解+++++++++++++++++++++++++++++++++++
# ##################################################################################    
# res_1 = generate_subtasks_1(First_task, llm)   
# print("################################rect_judgement########################")    
# react_Flag = 1
# while True:
#     isRight = react_subtasks(First_task, res_1, llm)
#     print(isRight)
#     if(isRight.find('Yes') != -1 or isRight.find('yes') != -1 or react_Flag == 4):
#         res_2 = generate_subtasks_1(First_task, llm)
#         for i in range(2):
#             Best = react_thebest(First_task, res_1, res_2, llm)
#             print(Best)
#             if(Best == '1'): res_1 = res_1
#             else: res_1 = res_2
#             res_2 = generate_subtasks_1(First_task, llm)
            
#         break
#     else:
#         res_1 = generate_subtasks_1(First_task, llm)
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
# with open(os.path.join(base_path, "temp//Task_list_level1.json"), 'w') as file_w:
#     file_w.write(json_data)
#     file_w.close()
# ##################################################################################
# #+++++++++++++++++++++++++++++++++++二级任务分解+++++++++++++++++++++++++++++++++++
# ################################################################################## 
with open(os.path.join(base_path, "temp//Task_list_level1.json"), 'r') as file_r:
    Task_list = json.load(file_r)
    file_r.close()
index = 0
for A_task in Task_list['A_Subtasks']:
    task2 = A_task['Task']
    task1 = Task_list['Task']
    res_1 = generate_subtasks_2(task1, task2, toolsets, llm)
    react_Flag = 1
    while True:
        isRight = react_subtasks(task2, res_1, llm)
        print(isRight.content)
        if(isRight.content == 'Yes' or isRight.content == 'yes' or react_Flag == 4):
            res_2 = generate_subtasks_2(task1, task2, toolsets, llm)
            for i in range(2):
                Best = react_thebest(task2, res_1, res_2, llm)
                print(Best.content)
                if(Best.content == '1'): res_1 = res_1
                else: res_1 = res_2
                res_2 = generate_subtasks_2(task1, task2, toolsets, llm)               
            break
        else:
            res_1 = generate_subtasks_2(task1, task2, toolsets, llm)
            react_Flag = react_Flag + 1
    if(react_Flag == 4):
        print("#####################Break Information############################")
        print("总任务-子任务：拆解错误。")
    print("##################################subtasks############################")
    print(res_1['subtasks'])
    Level = 3
    ID = 1
    B_Subtasks=[]
    for i in res_1['subtasks']:
        tep={'Task':i['task_description'],
              'ID':ID,
              'Level':Level,
              'Toolset_choose':i['toolset_choose'],
            }
        B_Subtasks.append(tep)
        ID = ID + 1
    Task_list['A_Subtasks'][index].update({'B_Subtasks': B_Subtasks,})
    index = index + 1
json_data = json.dumps(Task_list, indent=4)# 将字典转换为 JSON 格式的字符串
# 写入文件
with open(os.path.join(base_path, "temp//Task_list_level2.json"), 'w') as file_w:
    file_w.write(json_data)
    file_w.close()
    
# ##################################################################################
# #+++++++++++++++++++++++++++三级任务分解（工具匹配）++++++++++++++++++++++++++++++#
# ##################################################################################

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




