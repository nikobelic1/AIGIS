#!/usr/bin/env python3
"""Convert all INPUT/OUTPUT parameters to array format in parameters.json"""

import json

def convert_params_to_array(params):
    """Convert string parameters to array format"""
    converted = {}
    for key, value in params.items():
        # Skip non-string values (like STEP, USE_PERCENTAGE, AUTO_COLORS, EXPRESSION, LAYERS)
        if key in ['STEP', 'USE_PERCENTAGE', 'AUTO_COLORS', 'EXPRESSION']:
            converted[key] = value
        elif key == 'LAYERS':
            # LAYERS should already be an array, but ensure it is
            if isinstance(value, str):
                converted[key] = [value]
            else:
                converted[key] = value
        elif isinstance(value, str):
            # Convert all other string parameters to arrays
            converted[key] = [value]
        else:
            converted[key] = value
    return converted

def main():
    input_file = '/home/wzy/大论文实验补齐/参数填写/data/parameters.json'
    output_file = '/home/wzy/大论文实验补齐/参数填写/data/parameters_array_format.json'
    
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Convert all parameters
    for task in data:
        if 'Parameters' in task:
            task['Parameters'] = convert_params_to_array(task['Parameters'])
    
    # Write output
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    
    print(f"✓ Converted {len(data)} tasks")
    print(f"✓ Output saved to: {output_file}")

if __name__ == '__main__':
    main()
