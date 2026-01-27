# -*- coding: utf-8 -*-
"""
Created on Tue Dec 23 15:33:59 2025

@author: 10175
"""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from typing import List
from langchain_core.pydantic_v1 import BaseModel, Field
import json

class Subtask(BaseModel):
    id: int = Field(description="The subtask id. Start from 1.")
    task_description: str = Field(description="Task description.")
    tool_name: str = Field(description="Tool name.")
    
class Subtasks(BaseModel):
    taskList: List[Subtask] = Field(description="Subtask node.")

def generate_plans(origin_task: str, llm):

    subtask_prompt_template = """
    你是一个专业的地理信息助手，
    你需要帮助我完成以下任务：
    任务：{task}

    {format_instructions}

    要求如下： 
    1、创建一个任务链，完成用户任务；
    2、每个任务环节包括1个任务描述、1个工具名称；
    3、每个任务环节都可以单工具完成；
    4、不要回答和任务无关的任何内容。
    5、请严格按照JSON形式进行输出.
    """

    parser = JsonOutputParser(pydantic_object=Subtasks)

    prompt = PromptTemplate(
        template=subtask_prompt_template,
        input_variables=["task"],
        partial_variables={
            "format_instructions": parser.get_format_instructions(),
            },
    )

    chain = prompt | llm | parser
    return chain.invoke({
        "task":origin_task,
    })

# 函数入口
api_key = "sk-DZpw1WsCsTHfV9iUhnI094CGctxcF4Ai5rREOsVmYRQ84aRt"
base_url = "https://api.moonshot.cn/v1"

openai_llm_4 = ChatOpenAI(model_name = "kimi-k2-turbo-preview",
                          api_key = api_key, base_url = base_url)
llm = openai_llm_4

Task = "请帮忙从PNG图像中提取出水域部分"
response = generate_plans(Task, llm)
print(response)

json_data = json.dumps(response, indent=4, ensure_ascii=False)
with open('./Test.json', 'w', encoding='utf-8') as file_w:
    file_w.write(json_data)
    file_w.close()




