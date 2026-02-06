# -*- coding: utf-8 -*-
"""
Created on Sat Aug  3 15:09:43 2024

@author: 10175
"""

from langchain.llms.base import LLM
from typing import Any, List, Optional
from langchain.callbacks.manager import CallbackManagerForLLMRun
from transformers import AutoTokenizer, AutoModelForCausalLM, GenerationConfig, pipeline
from peft import PeftModel


class Phi3Small_LLM(LLM):
    # 基于本地 Phi-3-Small 自定义 LLM 类
    tokenizer: AutoTokenizer = None
    model: AutoModelForCausalLM = None
        
    def __init__(self, model_name_or_path :str, model_weight_path: str):

        super().__init__()
        print("正在从本地加载模型...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name_or_path, use_fast=False)
        self.model = AutoModelForCausalLM.from_pretrained(model_name_or_path, device_map="cuda", 
        torch_dtype="auto", 
        trust_remote_code=True,)
        self.model = PeftModel.from_pretrained(self.model, model_id=model_weight_path)
        
        self.model.generation_config = GenerationConfig.from_pretrained(model_name_or_path)
        self.model.generation_config.pad_token_id = self.model.generation_config.eos_token_id
        self.model = self.model.eval()
    
        print("完成本地模型的加载")

   
    
    def _call(self, system_content : str, user_content : str, stop: Optional[List[str]] = None,
                run_manager: Optional[CallbackManagerForLLMRun] = None,
                **kwargs: Any):
        messages = [
            {"role": "user", "content": system_content},
            {"role": "assistant", "content": "Sure, let's begin"},
            {"role": "user", "content": user_content},
                    ]
        # 调用模型进行对话生成
        # input_ids = self.tokenizer.apply_chat_template(conversation=messages, tokenize=True, add_generation_prompt=True, return_tensors='pt')
        # output_ids = self.model.generate(input_ids.to('cuda'),max_new_tokens=20480)
        # response = self.tokenizer.decode(output_ids[0][input_ids.shape[1]:], skip_special_tokens=True)
        self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
        pipe = pipeline(
        "text-generation",
        model = self.model,
        tokenizer = self.tokenizer,
        )
        generation_args = {
        "max_new_tokens": 500,
        "return_full_text": False,
        "temperature": 0.6,
        "do_sample": False,
        }
        output = pipe(messages, **generation_args)
        response = output[0]['generated_text']
        return response
        
    @property
    def _llm_type(self) -> str:
        return "Phi3Small_LLM"
    