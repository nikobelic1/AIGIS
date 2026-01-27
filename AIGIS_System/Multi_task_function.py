# -*- coding: utf-8 -*-
"""
Created on Sat Jul 20 15:09:34 2024

@author: 10175
"""

from langchain_openai import ChatOpenAI
from typing import List, Optional
from langchain_core.tools import BaseTool
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, PromptTemplate
import pandas as pd
import json
import os


class DataInformation(BaseModel):
    path: str = Field(description="the path of the data.")
    resource_type: str = Field(description="the file is the input or output for the task. Should only be input or output.")
    description : str = Field(description="description of the file.")
    fields: dict = Field(description="the fields of the data or the file")
    
class Subtask(BaseModel):
    id: int = Field(description="the subtask id. Start from 1.")
    task_description: str = Field(description="subtask description.")
    toolset_choose: List[str] = Field(description="toolset name.")
    dependency: List[int] = Field(description="the ids of previous tasks which generates a new source upon which the current task relies")
    # files: List[DataInformation] = Field(description="the data current task relies. Notice that some task may not generate new files.")
    
class Subtasks(BaseModel):
    subtasks: List[Subtask] = Field(description="the subtasks splitted from origin task.")
    
class SubtaskAndFileInformation(BaseModel):
    subtasks: List[Subtask] = Field(description="the subtasks splitted from origin task.")
    # data_information: List[DataInformation] = Field(description="the paths to the data involved in the subtasks")
    
class Plan(BaseModel):
    id: int = Field(description="the id of the plan. Start from 1.")
    plan: str = Field(description="one plan of the subtask.A plan should only invoke one tool.")
    tool: str = Field(description="the name of the tool to use to solve the plan, if can not find the suitable one, using 'None' instead.")
    # args: List[str] = Field(description="parameters used by the tool, need to be consistent with those in the tool's parameter description.")
class SubtaskPlans(BaseModel):
    subtasks: str = Field(description="current subtask.")
    plans: List[Plan] = Field(description="the plans that can solve the problem step by step.")
class Reflection(BaseModel):
    reason: str = Field(description="the reason of the judgement.")
    reflection: bool = Field(description="whether the task can be solved by a single tool.")


def generate_reflection(task: str, data_info: dict, tools, llm):
    reflection_prompt_template = """
    You are a helpful GIS assistant.
    Your objective is to judge whether the given task can be solved by invoking a single tool.
    Return True if a single tool can solve the task, return False if not.
    Please return the judgement reason as well.
    
    You can only use following tools:
    {tools}

    {format_instructions}
        
    Begin! 
    Describe your reflection and reason with rich details. 
    Remeber to ouput a JSON object.

    Task: {task}
    
    Please complete this task. The data you have is shown below:
    {data_info}
    """
    
    parser = JsonOutputParser(pydantic_object=Reflection)

    prompt = PromptTemplate(
        template=reflection_prompt_template,
        input_variables=["task", "data_info"],
        partial_variables={"format_instructions": parser.get_format_instructions(),"tools":tools},
    )

    chain = prompt | llm | parser
    return chain.invoke({
        "task":task,
        "data_info":data_info
    })

#整合工具信息
def render_text_description_and_args(tools: List[BaseTool]) -> str:
    """Render the tool name, description, and args in plain text.

    Output will be in the format of:

    .. code-block:: markdown

        search: This tool is used for search, args: {"query": {"type": "string"}}
        calculator: This tool is used for math, \
args: {"expression": {"type": "string"}}
    """
    tool_strings = []
    for tool in tools:
        args_schema = str(tool.args)
        tool_strings.append(f"{tool.name}: {tool.description}, args: {args_schema}")
    return "\n".join(tool_strings)

#创建一级子任务
def generate_subtasks_1(task: str, toolsets: str, llm):
    task_split_prompt_template = """
    You are a helpful GIS assistant.
    Your objective is to break the task down into multiple subtasks, with fewer than three subtasks.
    
    You can only use following toolsets, but no limt one:
    {toolsets}

    {format_instructions}
        
    Begin! 
    Describe subtasks in as much detail and logic as possible. Do not response anything unrelated to the subtask. Please keep important informations such as computing formula... 
    Remeber to ouput a JSON object.

    Task: {task}
    
    Please complete this task. 
    """
    
    parser = JsonOutputParser(pydantic_object=SubtaskAndFileInformation)

    prompt = PromptTemplate(
        template=task_split_prompt_template,
        input_variables=["task"],
        partial_variables={"format_instructions": parser.get_format_instructions(),"toolsets":toolsets},
    )

    chain = prompt | llm | parser
    return chain.invoke({
        "task":task
    })
#创建二级子任务
def generate_subtasks_2(task: str, toolsets: str, llm):
    task_split_prompt_template = """
    You are a helpful GIS assistant.
    Your objective is to is to make a plan to solve the task step by step, and all steps must less than 3. 
    
    You can only use following toolsets, but no limt one:
    {toolsets}

    {format_instructions}
        
    Begin! 
    Describe subtasks in as much detail and logic as possible. Do not response anything unrelated to the subtask. Please keep important informations but no tool names... 
    Remeber to ouput a JSON object.

    Task: {task}
    
    Please complete this task. 
    """
    
    parser = JsonOutputParser(pydantic_object=SubtaskAndFileInformation)

    prompt = PromptTemplate(
        template=task_split_prompt_template,
        input_variables=["task"],
        partial_variables={"format_instructions": parser.get_format_instructions(),"toolsets":toolsets},
    )

    chain = prompt | llm | parser
    return chain.invoke({
        "task":task
    })
#创建三级子任务
def generate_subtasks_3(origin_task:str, current_task:str, scratchpad:str, tool_list:str, llm):
    task_split_prompt_template = """
    You are a helpful geographic assistant. 
    For the origin task, I have spliited it into subtasks.
    Now I want you to solve the following subtask. Previous compeleted subtasks and plans are shown in 'Scratchpad'. Do not implement them again.
    For the following current subtask, make plans that can solve the problem step by step. 
    For each plan, indicate which external tool to retrieve evidence.  
    
    You can only use following tools:
    {tool_list}

    {format_instructions}
        
    Begin! 
    Describe your plans with rich details. Do not response anything unrelated to the task, subtask or plans. Each plan should only invoke one tool.
    Don't duplicate work, each subtask's plans should only solve the current subtask.
    Remember the output should be a JSON object.

    Scratchpad: {scratchpad}

    Origin task: {origin_task}
    
    Current subtask: {current_subtask}
    
    Please complete this task. 
    """
    
    parser = JsonOutputParser(pydantic_object=SubtaskPlans)

    prompt = PromptTemplate(
        template=task_split_prompt_template,
        input_variables=["scratchpad", "origin_task", "current_subtask",],
        partial_variables={"format_instructions": parser.get_format_instructions(),"tool_list":tool_list,},
    )

    chain = prompt | llm | parser
    return chain.invoke({        
        "scratchpad": scratchpad,
        "origin_task": origin_task,
        "current_subtask": current_task,
    })


#创建任务规划
def generate_plans(origin_task: str, current_task: str, scratchpad: List[Subtask], data_info: List[dict], tools: str, llm):

    subtask_prompt_template = """
    You are a helpful geographic assistant. 
    For the origin task, I have spliited it into subtasks.
    Now I want you to solve the following subtask. Previous compeleted subtasks and plans are shown in 'Scratchpad'. Do not implement them again.
    For the following current subtask, make plans that can solve the problem step by step. 
    The data you might need are in Data Information.
    For each plan, indicate which external tool to retrieve evidence.  

    Tools can be one of the following:
    {tools}

    {format_instructions}

    Begin! 
    Describe your plans with rich details. Do not response anything unrelated to the task, subtask or plans. Each plan should only invoke one tool.
    Don't duplicate work, each subtask's plans should only solve the current subtask.
    Remember the output should be a JSON object.

    Origin task: {origin_task}
    
    Scratchpad: {scratchpad}

    Current subtask: {current_subtask}

    Data Information:
    {data_info}"""

    parser = JsonOutputParser(pydantic_object=SubtaskPlans)

    prompt = PromptTemplate(
        template=subtask_prompt_template,
        input_variables=["scratchpad","current_subtask", "data_info"],
        partial_variables={
            "format_instructions": parser.get_format_instructions(),
            "tools": render_text_description_and_args(tools),
            "origin_task": origin_task
            },
    )

    chain = prompt | llm | parser
    return chain.invoke({
        "current_subtask":current_task,
        "scratchpad":scratchpad,
        "data_info":data_info
    })
#工具映射
def react_subtasks(Task: str, Subtasks: dict, llm):
    subtask_str = ""
    flag = 1
    for i in Subtasks['subtasks']:
        subtask_str = subtask_str + str(flag) + "." + i['task_description'] + '\n'
        flag = flag + 1
        
    reflection_prompt_template = """
    You are a helpful GIS assistant.
    Your object is to determine whether the GIS task decomposition is reasonable.
    
    GIS task:
        {Task}
    Subtasks:
        {Subtasks}
    
    Requirements:Determine whether the GIS task can be completed based on subtasks. Answer yes or no.
    """

    prompt = PromptTemplate(
        template=reflection_prompt_template,
        input_variables=["Task", "Subtasks"],
    )

    chain = prompt | llm
    return chain.invoke({
        "Task":Task,
        "Subtasks":subtask_str
    })

def react_plans(Task: str, Plans: dict, llm):
    Plans_str = ""
    flag = 1
    for i in Plans['plans']:
        Plans_str = Plans_str + str(flag) + "." + i['plan'] + '\n'
        flag = flag + 1
        
    reflection_prompt_template = """
    You are a helpful GIS assistant.
    Your object is to determine whether the GIS task decomposition is reasonable.
    
    GIS task:
        {Task}
    Plans:
        {Plans}
    
    Requirements:Determine whether the GIS task can be completed based on plans. Only need to answer yes or no.
    """

    prompt = PromptTemplate(
        template=reflection_prompt_template,
        input_variables=["Task", "Plans"],
    )

    chain = prompt | llm
    return chain.invoke({
        "Task":Task,
        "Plans":Plans_str
    })

def react_thebest(Task: str, Subtasks1: dict, Subtasks2: dict, llm):
    subtask_str1 = ""
    flag = 1
    for i in Subtasks1['subtasks']:
        subtask_str1 = subtask_str1 + str(flag) + "." + i['task_description'] + '\n'
        flag = flag + 1
    subtask_str2 = ""
    flag = 1
    for i in Subtasks2['subtasks']:
        subtask_str2 = subtask_str2 + str(flag) + "." + i['task_description'] + '\n'
        flag = flag + 1
        
    reflection_prompt_template = """
    You are a helpful GIS assistant.
    Your object is to determine which the GIS task decomposition is more reasonable.
    
    GIS task:
        {Task}
    The first decomposition Subtasks1:
        {Subtasks1}
    The second decomposition Subtasks2:
        {Subtasks2}
    
    Requirements:Determine which set of GIS subtasks is more appropriate for the GIS task. Answer 1 or 2.
    """

    prompt = PromptTemplate(
        template=reflection_prompt_template,
        input_variables=["Task", "Subtasks1", "Subtasks2"],
    )

    chain = prompt | llm
    return chain.invoke({
        "Task":Task,
        "Subtasks1":subtask_str1,
        "Subtasks2":subtask_str2,
    })

def react_thebest_plan(Task: str, plan1: dict, plan2: dict, llm):
    plan1_str = ""
    flag = 1
    for i in plan1['plans']:
        plan1_str = plan1_str + str(flag) + "." + i['plan'] + '\n'
        flag = flag + 1
    plan2_str = ""
    flag = 1
    for i in plan2['plans']:
        plan2_str = plan2_str + str(flag) + "." + i['plan'] + '\n'
        flag = flag + 1
        
    reflection_prompt_template = """
    You are a helpful GIS assistant.
    Your object is to determine which the GIS task decomposition is more reasonable.
    
    GIS task:
        {Task}
    The first decomposition Plan 1:
        {Plan1}
    The second decomposition Plan 2:
        {Plan2}
    
    Requirements:Determine which set of GIS subtasks is more appropriate for the GIS task. Only need to answer 1 or 2.
    """

    prompt = PromptTemplate(
        template=reflection_prompt_template,
        input_variables=["Task", "Plan1", "Plan2"],
    )

    chain = prompt | llm
    return chain.invoke({
        "Task":Task,
        "Plan1":plan1_str,
        "Plan2":plan2_str,
    })