#!/usr/bin/env python3
"""
Script to generate Parameters and Reason fields for parameters.json
"""

import json

# Define parameter templates and reasons for each tool type
TOOL_CONFIGS = {
    "Hillshade": {
        "params": {
            "INPUT": "Please input DEM raster layer path",
            "OUTPUT": "Please input output hillshade raster path"
        },
        "reasons": {
            "default": "Creates 3D terrain visualization with simulated lighting to enhance interpretation of elevation features.",
            "dam_site": "Creates clear topographic visualization showing elevation transitions and terrain features around dam site, facilitating impact assessment of reservoir flooding extent and landscape alteration.",
            "trails": "Provides intuitive 3D-like basemap highlighting terrain challenges (ridges, valleys, elevation changes) helping trail users visualize route difficulty and scenic features for recreation planning.",
            "drainage": "Visual izes valley networks and topographic depressions where water concentrates, revealing natural drainage patterns and flow directions across the river basin landscape.",
            "archaeological": "Reveals topographic features (ridges, cliffs, valleys) serving as natural fortifications or barriers, helping archaeologists understand site selection and defensive strategies of ancient settlements.",
            "microclimate": "Identifies sheltered valleys versus exposed slopes through shadow patterns, indicating microclimate variations in solar radiation, temperature, and precipitation - critical for forest ecology studies.",
            "solar": "Highlights elevated, exposed terrain receiving maximum sunlight based on simulated illumination patterns, helping identify optimal solar panel locations with minimal shading from surrounding topography."
        }
    },
    "Hypsometric curves": {
        "params": {
            "INPUT_DEM": "Please input DEM raster layer path",
            "STEP": 100,
            "USE_PERCENTAGE": True,
            "OUTPUT_DIRECTORY": "Please input output folder path"
        },
        "reason": "Analyzes elevation distribution with STEP intervals to understand terrain morphometry. USE_PERCENTAGE=true displays area as percentages for comparative analysis across different elevation zones."
    },
    "Relief": {
        "params": {
            "INPUT": "Please input DEM raster layer path",
            "AUTO_COLORS": True,
            "OUTPUT": "Please input output relief map path"
        },
        "reason": "Generates color-coded relief map with AUTO_COLORS=true for automatic elevation classification, enhancing visual identification of terrain features and geological structures."
    },
    "Ruggedness index": {
        "params": {
            "INPUT": "Please input DEM raster layer path",
            "OUTPUT": "Please input output ruggedness raster path"
        },
        "reason": "Calculates terrain complexity using 3×3 window elevation variance. Higher values indicate rougher terrain affecting water flow, soil stability, accessibility, and habitat suitability."
    },
    "Slope": {
        "params": {
            "INPUT": "Please input DEM raster layer path",
            "OUTPUT": "Please input output slope raster path"
        },
        "reason": "Computes terrain steepness in degrees to identify drainage patterns, erosion risk, landslide susceptibility, and land use suitability constraints."
    },
    "Raster calculator": {
        "params": {
            "LAYERS": ["Please input raster layer paths"],
            "EXPRESSION": "Define calculation expression based on analysis requirements",
            "OUTPUT": "Please input output raster path"
        },
        "reason": "Performs multi-layer mathematical operations to combine datasets for complex spatial analysis, creating derived layers based on user-defined expressions."
    }
}

def load_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(filepath, data):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def add_parameters_and_reason(tasks):
    """Add Parameters and Reason fields to tasks that don't have them"""
    for task in tasks:
        tool = task.get('Tool')
        
        # Skip if already has Parameters and Reason
        if 'Parameters' in task and 'Reason' in task:
            continue
            
        if tool in TOOL_CONFIGS:
            config = TOOL_CONFIGS[tool]
            
            # Add Parameters
            task['Parameters'] = config['params'].copy()
            
            # Add appropriate Reason
            if tool == "Hillshade":
                # Try to match specific reason based on subtask keywords
                subtask_lower = task['Subtask'].lower()
                if 'dam' in subtask_lower:
                    task['Reason'] = config['reasons']['dam_site']
                elif 'trail' in subtask_lower or 'biking' in subtask_lower:
                    task['Reason'] = config['reasons']['trails']
                elif 'drainage' in subtask_lower or 'river basin' in subtask_lower:
                    task['Reason'] = config['reasons']['drainage']
                elif 'archaeological' in subtask_lower:
                    task['Reason'] = config['reasons']['archaeological']
                elif 'microclimate' in subtask_lower:
                    task['Reason'] = config['reasons']['microclimate']
                elif 'solar' in subtask_lower:
                    task['Reason'] = config['reasons']['solar']
                else:
                    task['Reason'] = config['reasons']['default']
            else:
                task['Reason'] = config['reason']
                
    return tasks

def main():
    input_file = '/home/wzy/大论文实验补齐/参数填写/data/parameters.json'
    output_file = '/home/wzy/大论文实验补齐/参数填写/data/parameters_updated.json'
    
    # Load existing data
    tasks = load_json(input_file)
    
    # Add Parameters and Reason
    updated_tasks = add_parameters_and_reason(tasks)
    
    # Save updated data
    save_json(output_file, updated_tasks)
    
    print(f"Updated {len(updated_tasks)} tasks")
    print(f"Output saved to: {output_file}")

if __name__ == "__main__":
    main()
