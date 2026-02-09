import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from scipy import ndimage

def generate_soil_type_raster(width, height, bounds):
    """
    生成土壤类型栅格
    值范围: 1-5 (代表不同土壤类型)
    2 = 壤土 (loam soil)
    """
    np.random.seed(40)  # 改变种子
    
    # 创建坐标网格
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    X, Y = np.meshgrid(x, y)
    
    # 使用正弦波创建模式
    pattern = np.sin(X * 3 * np.pi) * np.cos(Y * 2 * np.pi)
    
    # 添加噪声
    noise = np.random.rand(height, width)
    combined = pattern + noise * 0.5
    
    # 平滑噪声以创建连续的土壤类型区域
    smoothed = ndimage.gaussian_filter(combined, sigma=8)
    
    # 归一化
    smoothed = (smoothed - smoothed.min()) / (smoothed.max() - smoothed.min())
    
    # 转换为离散类别 (1-5) - 增加类型2的比例
    soil_type = np.zeros((height, width), dtype=np.int16)
    soil_type[smoothed < 0.15] = 1  # 砂土
    soil_type[(smoothed >= 0.15) & (smoothed < 0.60)] = 2  # 壤土 (45%)
    soil_type[(smoothed >= 0.60) & (smoothed < 0.75)] = 3  # 粘土
    soil_type[(smoothed >= 0.75) & (smoothed < 0.90)] = 4  # 砂质壤土
    soil_type[smoothed >= 0.90] = 5  # 粘质壤土
    
    return soil_type

def generate_pH_raster(width, height, bounds):
    """
    生成pH值栅格
    值范围: 4.0-8.5
    目标范围 6.0-7.5 的区域会占据一定比例
    """
    np.random.seed(43)
    
    # 创建坐标网格
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    X, Y = np.meshgrid(x, y)
    
    # 基础pH分布 - 中心区域pH较适宜
    base_pH = 6.5
    pH = base_pH + 0.8 * np.sin(X * 2 * np.pi) + 0.6 * np.cos(Y * 2 * np.pi)
    
    # 添加局部变化
    local_variation = 1.5 * np.exp(-((X - 0.5)**2 + (Y - 0.5)**2) / 0.3)
    pH += local_variation
    
    # 添加小噪声
    small_noise = np.random.normal(0, 0.2, (height, width))
    pH += small_noise
    
    # 平滑处理
    pH = ndimage.gaussian_filter(pH, sigma=3.0)
    
    # 限制范围在 4.0-8.5
    pH = np.clip(pH, 4.0, 8.5)
    
    return pH.astype(np.float32)

def generate_drainage_raster(width, height, bounds):
    """
    生成排水条件栅格
    值: 1 = 排水不良, 2 = 排水良好, 3 = 排水过快
    """
    np.random.seed(45)  # 改变种子值
    
    # 创建坐标网格
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    X, Y = np.meshgrid(x, y)
    
    # 使用多个正弦波创建变化
    pattern = np.sin(X * 4 * np.pi) + np.cos(Y * 3 * np.pi)
    
    # 添加随机噪声
    noise = np.random.rand(height, width) * 0.5
    combined = pattern + noise
    
    # 平滑
    smoothed = ndimage.gaussian_filter(combined, sigma=5)
    
    # 归一化到0-1
    smoothed = (smoothed - smoothed.min()) / (smoothed.max() - smoothed.min())
    
    # 转换为离散类别 - 确保三种类型都有
    drainage = np.zeros((height, width), dtype=np.int16)
    drainage[smoothed < 0.35] = 1  # 排水不良 (35%)
    drainage[(smoothed >= 0.35) & (smoothed < 0.70)] = 2  # 排水良好 (35%)
    drainage[smoothed >= 0.70] = 3  # 排水过快 (30%)
    
    return drainage

def save_raster(data, output_path, bounds, data_type='float32', description=''):
    """
    保存栅格数据为GeoTIFF
    """
    height, width = data.shape
    
    crs = 'EPSG:4326'
    transform = from_bounds(bounds[0], bounds[1], bounds[2], bounds[3], width, height)
    
    # 确定数据类型
    if data_type == 'int16':
        dtype = rasterio.int16
    else:
        dtype = rasterio.float32
    
    print(f"\n保存: {output_path}")
    print(f"  数据类型: {dtype}")
    print(f"  最小值: {np.min(data):.2f}")
    print(f"  最大值: {np.max(data):.2f}")
    print(f"  平均值: {np.mean(data):.2f}")
    
    with rasterio.open(
        output_path,
        'w',
        driver='GTiff',
        height=height,
        width=width,
        count=1,
        dtype=dtype,
        crs=CRS.from_string(crs),
        transform=transform,
        compress='lzw',
        nodata=None
    ) as dst:
        dst.write(data, 1)
        
        # 添加统计信息
        dst.update_tags(
            1,
            STATISTICS_MINIMUM=float(np.min(data)),
            STATISTICS_MAXIMUM=float(np.max(data)),
            STATISTICS_MEAN=float(np.mean(data)),
            STATISTICS_STDDEV=float(np.std(data))
        )
        
        dst.update_tags(
            DESCRIPTION=description,
            TIFFTAG_SOFTWARE='Python Soil Raster Generator'
        )
    
    print(f"  ✓ 已保存")

def verify_overlap(soil_path, pH_path, drainage_path):
    """
    验证满足条件的重叠区域
    """
    print("\n=== 验证数据重叠分析 ===")
    
    with rasterio.open(soil_path) as soil_src, \
         rasterio.open(pH_path) as pH_src, \
         rasterio.open(drainage_path) as drainage_src:
        
        soil = soil_src.read(1)
        pH = pH_src.read(1)
        drainage = drainage_src.read(1)
        
        # 应用表达式条件
        condition = (soil == 2) & (pH >= 6.0) & (pH <= 7.5) & (drainage == 2)
        
        total_pixels = soil.size
        suitable_pixels = np.sum(condition)
        percentage = (suitable_pixels / total_pixels) * 100
        
        print(f"总像元数: {total_pixels}")
        print(f"满足所有条件的像元数: {suitable_pixels}")
        print(f"适宜区域占比: {percentage:.2f}%")
        
        # 分别统计各条件
        soil_2 = np.sum(soil == 2)
        pH_ok = np.sum((pH >= 6.0) & (pH <= 7.5))
        drainage_2 = np.sum(drainage == 2)
        
        print(f"\n各条件满足情况:")
        print(f"  土壤类型=2 (壤土): {soil_2} ({soil_2/total_pixels*100:.1f}%)")
        print(f"  pH在6.0-7.5范围: {pH_ok} ({pH_ok/total_pixels*100:.1f}%)")
        print(f"  排水条件=2 (良好): {drainage_2} ({drainage_2/total_pixels*100:.1f}%)")

def main():
    """主函数"""
    
    # 设置参数
    width = 400
    height = 300
    bounds = (116.0, 39.0, 116.2, 39.15)  # 地理范围
    
    print("=" * 60)
    print("生成土壤适宜性分析测试栅格数据")
    print("=" * 60)
    
    # 生成土壤类型栅格
    print("\n[1/3] 生成土壤类型栅格...")
    soil_type = generate_soil_type_raster(width, height, bounds)
    soil_path = 'soil_type.tif'
    save_raster(soil_type, soil_path, bounds, data_type='int16', 
                description='Soil type: 1=sand, 2=loam, 3=clay, 4=sandy_loam, 5=clayey_loam')
    
    # 生成pH值栅格
    print("\n[2/3] 生成pH值栅格...")
    pH = generate_pH_raster(width, height, bounds)
    pH_path = 'pH.tif'
    save_raster(pH, pH_path, bounds, data_type='float32',
                description='Soil pH value (4.0-8.5)')
    
    # 生成排水条件栅格
    print("\n[3/3] 生成排水条件栅格...")
    drainage = generate_drainage_raster(width, height, bounds)
    drainage_path = 'drainage.tif'
    save_raster(drainage, drainage_path, bounds, data_type='int16',
                description='Drainage: 1=poor, 2=well-drained, 3=excessive')
    
    # 验证重叠区域
    verify_overlap(soil_path, pH_path, drainage_path)
    
    print("\n" + "=" * 60)
    print("生成完成！")
    print("=" * 60)
    print("\n生成的文件:")
    print(f"  1. {soil_path} - 土壤类型")
    print(f"  2. {pH_path} - pH值")
    print(f"  3. {drainage_path} - 排水条件")
    
    print("\n在QGIS中测试:")
    print("1. 加载这三个栅格图层")
    print("2. 打开 Raster → Raster Calculator")
    print("3. 使用表达式 (注意语法):")
    print('   ("soil_type@1" = 2) * ("pH@1" >= 6.0) * ("pH@1" <= 7.5) * ("drainage@1" = 2)')
    print('   或者更简单的写法:')
    print('   ("soil_type@1" = 2) AND ("pH@1" >= 6) AND ("pH@1" <= 7.5) AND ("drainage@1" = 2)')
    print("4. 输出路径: suitability_result.tif")
    print("5. 结果中 1=适宜, 0=不适宜")
    print("\n注意事项:")
    print("  - 双引号要用英文引号，不要用转义符")
    print("  - 图层名称格式: \"图层名@1\"")
    print("  - 比较运算符用 = 而不是 ==")
    print("  - 如果AND不行，可以用乘法 * 代替")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
