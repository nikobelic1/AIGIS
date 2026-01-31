#!/usr/bin/env python3
"""
将QGIS生成的栅格数据可视化为图片
"""
import sys
import os
from osgeo import gdal
import numpy as np
from PIL import Image

def visualize_raster(input_tif, output_png):
    """将栅格文件转换为PNG图片"""
    # 打开栅格文件
    dataset = gdal.Open(input_tif)
    if dataset is None:
        print(f"无法打开文件: {input_tif}")
        return False
    
    # 读取第一个波段
    band = dataset.GetRasterBand(1)
    data = band.ReadAsArray()
    
    # 获取数据统计信息
    nodata = band.GetNoDataValue()
    if nodata is not None:
        # 将NoData值替换为NaN
        data = data.astype(float)
        data[data == nodata] = np.nan
    
    # 归一化到0-255范围
    valid_data = data[~np.isnan(data)]
    if len(valid_data) == 0:
        print("栅格中没有有效数据")
        return False
    
    vmin, vmax = np.nanmin(data), np.nanmax(data)
    print(f"数据范围: {vmin} 到 {vmax}")
    
    # 归一化
    normalized = np.zeros_like(data)
    mask = ~np.isnan(data)
    if vmax > vmin:
        normalized[mask] = ((data[mask] - vmin) / (vmax - vmin) * 255).astype(np.uint8)
    else:
        normalized[mask] = 255
    
    # 将NaN设置为白色（255）
    normalized[~mask] = 255
    
    # 转换为图片
    img = Image.fromarray(normalized.astype(np.uint8), mode='L')
    
    # 保存
    img.save(output_png)
    print(f"已保存图片到: {output_png}")
    print(f"图片尺寸: {img.size}")
    
    dataset = None  # 关闭数据集
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python visualize_raster.py <输入.tif> [输出.png]")
        print("\n示例:")
        print("  python visualize_raster.py aspect_slope_rainfall.tif")
        print("  python visualize_raster.py aspect_slope_rainfall.tif result.png")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    # 如果没有指定输出文件，自动生成
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
    else:
        output_file = os.path.splitext(input_file)[0] + "_preview.png"
    
    if not os.path.exists(input_file):
        print(f"错误: 文件不存在: {input_file}")
        sys.exit(1)
    
    success = visualize_raster(input_file, output_file)
    sys.exit(0 if success else 1)
