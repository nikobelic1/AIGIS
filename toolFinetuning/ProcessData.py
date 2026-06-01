
class process:
    
    tokenizer=0
    
    def process_func_all_1(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Subtask: {example['Subtask']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Tool description: {example['Tool_description']}\n Tool name: {example['Tool']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }

    def process_func_all_2(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Tool description: {example['Tool_description']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Subtask: {example['Subtask']}\n Tool name: {example['Tool']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }


    def process_func_all_3(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Tool name: {example['Tool']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Subtask: {example['Subtask']}\n Tool description: {example['Tool_description']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }

    def process_func_12(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Subtask: {example['Subtask']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Tool name: {example['Tool']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }

    def process_func_21(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Tool name: {example['Tool']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Subtask: {example['Subtask']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }


    def process_func_13(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Subtask: {example['Subtask']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Tool description: {example['Tool_description']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }


    def process_func_31(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Tool description: {example['Tool_description']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Subtask: {example['Subtask']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }

    def process_func_23(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Tool description: {example['Tool_description']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Tool name: {example['Tool']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }


    def process_func_32(self, example):
        MAX_LENGTH = 1024  # 设置最大长度
        input_ids, attention_mask, labels = [], [], []    
        # 构建 instruction 部分：仅包含 Subtask 的内容
        instruction_text = f"Tool name: {example['Tool']}\n"    
        # 构建 response 部分：包含 Toolset 和 Tool
        response_text = f"Tool description: {example['Tool_description']}\n"    
        # 编码输入（Subtask）
        instruction = self.tokenizer(f"{instruction_text}", add_special_tokens=False)
        # 编码输出（Toolset 和 Tool）
        response = self.tokenizer(f"{response_text}", add_special_tokens=False)    
        # 构建 input_ids 和 attention_mask
        input_ids = instruction["input_ids"] + response["input_ids"] + [self.tokenizer.pad_token_id]
        attention_mask = instruction["attention_mask"] + response["attention_mask"] + [1]  # eot token 关注
        labels = [-100] * len(instruction["input_ids"]) + response["input_ids"] + [self.tokenizer.pad_token_id]  

        # 截断处理
        if len(input_ids) > MAX_LENGTH:
            input_ids = input_ids[:MAX_LENGTH]
            attention_mask = attention_mask[:MAX_LENGTH]
            labels = labels[:MAX_LENGTH]

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels
        }