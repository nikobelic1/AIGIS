import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from scipy import ndimage
import math
import os

def generate_dem(width, height, bounds):
    """
    生成用于地形分析的DEM数据
    包含平缓、中等和陡峭各种地形
    """
    # 创建坐标网格
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    X, Y = np.meshgrid(x, y)
    
    # 基础高程
    base_elevation = 600.0
    
    # 创建大尺度地形变化
    terrain = base_elevation + 400 * np.sin(X * 2.5 * np.pi) * np.cos(Y * 2 * np.pi)
    
    # 添加陡峭山峰（增加高度差来产生更大坡度）
    peak1 = 600 * np.exp(-((X - 0.25)**2 + (Y - 0.3)**2) / 0.08)  # 更陡峭
    peak2 = 550 * np.exp(-((X - 0.75)**2 + (Y - 0.7)**2) / 0.06)  # 更陡峭
    peak3 = 450 * np.exp(-((X - 0.5)**2 + (Y - 0.5)**2) / 0.10)
    terrain += peak1 + peak2 + peak3
    
    # 添加深河谷
    valley1 = -200 * np.exp(-((X - 0.4)**2 + (Y - 0.8)**2) / 0.05)
    valley2 = -180 * np.exp(-((X - 0.6)**2 + (Y - 0.2)**2) / 0.06)
    terrain += valley1 + valley2
    
    # 添加陡坡带
    ridge = 300 * np.exp(-((Y - 0.6)**2) / 0.02) * np.sin(X * 5 * np.pi)
    terrain += ridge
    
    # 添加大尺度坡度趋势
    slope_trend = 150 * X + 100 * Y
    terrain += slope_trend
    
    # 轻微平滑（保留陡峭特征）
    terrain = ndimage.gaussian_filter(terrain, sigma=1.2)
    
    # 添加小噪声
    np.random.seed(50)
    noise = np.random.normal(0, 2.0, (height, width))
    terrain += noise
    
    # 最终平滑
    terrain = ndimage.gaussian_filter(terrain, sigma=0.5)
    
    # 确保合理范围
    terrain = np.clip(terrain, 100, 2200)
    terrain = np.nan_to_num(terrain, nan=600, posinf=2200, neginf=100)
    
    return terrain.astype(np.float32)

def calculate_slope(dem, cell_size_x, cell_size_y):
    """
    计算坡度 (度)
    Test #1, #9 需要
    """
    # 计算梯度 - 考虑地理坐标系单位转换
    # 1度经度约111km，1度纬度约111km
    meters_per_degree = 111000
    dx = np.gradient(dem, axis=1) / (cell_size_x * meters_per_degree)
    dy = np.gradient(dem, axis=0) / (cell_size_y * meters_per_degree)
    
    # 计算坡度（度）
    slope_rad = np.arctan(np.sqrt(dx**2 + dy**2))
    slope_deg = np.degrees(slope_rad)
    
    return slope_deg.astype(np.float32)

def calculate_aspect(dem, cell_size_x, cell_size_y):
    """
    计算坡向 (0-360度)
    Test #2, #4 需要
    """
    # 计算梯度 - 考虑地理坐标系单位
    meters_per_degree = 111000
    dx = np.gradient(dem, axis=1) / (cell_size_x * meters_per_degree)
    dy = np.gradient(dem, axis=0) / (cell_size_y * meters_per_degree)
    
    # 计算坡向（从北开始顺时针）
    aspect_rad = np.arctan2(-dx, dy)
    aspect_deg = np.degrees(aspect_rad)
    
    # 转换到0-360度范围
    aspect_deg = np.where(aspect_deg < 0, 360 + aspect_deg, aspect_deg)
    
    # 平坦区域设为-1
    slope = np.sqrt(dx**2 + dy**2)
    aspect_deg = np.where(slope < 0.001, -1, aspect_deg)
    
    return aspect_deg.astype(np.float32)

def calculate_ruggedness(dem):
    """
    计算地形粗糙度指数 (TRI)
    Test #6 需要
    """
    # 使用3x3窗口计算标准差
    tri = ndimage.generic_filter(dem, np.std, size=3, mode='reflect')
    
    return tri.astype(np.float32)

def calculate_hillshade(dem, azimuth=300, altitude=40):
    """
    计算山体阴影
    Test #10 需要
    azimuth: 太阳方位角 (0-360度，0=北)
    altitude: 太阳高度角 (0-90度)
    """
    # 转换角度为弧度
    azimuth_rad = np.radians(360 - azimuth + 90)
    altitude_rad = np.radians(altitude)
    
    # 计算梯度
    dx = np.gradient(dem, axis=1)
    dy = np.gradient(dem, axis=0)
    
    # 计算坡度和坡向
    slope = np.arctan(np.sqrt(dx**2 + dy**2))
    aspect = np.arctan2(-dx, dy)
    
    # 计算山体阴影
    hillshade = 255 * (
        (np.cos(altitude_rad) * np.cos(slope)) +
        (np.sin(altitude_rad) * np.sin(slope) * np.cos(azimuth_rad - aspect))
    )
    
    # 限制在0-255范围
    hillshade = np.clip(hillshade, 0, 255)
    
    return hillshade.astype(np.uint8)

def calculate_rainfall(width, height, bounds):
    """
    生成降雨量栅格 (mm)
    Test #3 需要
    """
    np.random.seed(51)
    
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    X, Y = np.meshgrid(x, y)
    
    # 基础降雨模式 (800-1400mm)
    rainfall = 900 + 300 * np.sin(X * 2 * np.pi) * np.cos(Y * 1.5 * np.pi)
    
    # 添加高降雨区域
    high_rain = 400 * np.exp(-((X - 0.6)**2 + (Y - 0.5)**2) / 0.2)
    rainfall += high_rain
    
    # 平滑
    rainfall = ndimage.gaussian_filter(rainfall, sigma=5)
    
    # 添加噪声
    noise = np.random.normal(0, 30, (height, width))
    rainfall += noise
    
    # 限制范围
    rainfall = np.clip(rainfall, 600, 1600)
    
    return rainfall.astype(np.float32)

def save_raster(data, output_path, bounds, description='', data_type='float32'):
    """
    保存栅格为GeoTIFF
    """
    height, width = data.shape
    crs = 'EPSG:4326'
    transform = from_bounds(bounds[0], bounds[1], bounds[2], bounds[3], width, height)
    
    # 确定数据类型
    if data_type == 'uint8':
        dtype = rasterio.uint8
    elif data_type == 'int16':
        dtype = rasterio.int16
    else:
        dtype = rasterio.float32
    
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
        compress='lzw'
    ) as dst:
        dst.write(data, 1)
        
        dst.update_tags(
            1,
            STATISTICS_MINIMUM=float(np.min(data)),
            STATISTICS_MAXIMUM=float(np.max(data)),
            STATISTICS_MEAN=float(np.mean(data)),
            STATISTICS_STDDEV=float(np.std(data))
        )
        
        dst.update_tags(
            DESCRIPTION=description,
            TIFFTAG_SOFTWARE='Python Terrain Analysis Data Generator'
        )
    
    print(f"  ✓ {output_path}")
    print(f"    范围: {np.min(data):.2f} - {np.max(data):.2f}, 平均: {np.mean(data):.2f}")

def main():
    """主函数"""
    
    # 参数设置
    width = 500
    height = 400
    bounds = (116.0, 39.0, 116.3, 39.24)  # (minx, miny, maxx, maxy)
    
    # 计算像元大小
    cell_size_x = (bounds[2] - bounds[0]) / width
    cell_size_y = (bounds[3] - bounds[1]) / height
    
    print("=" * 70)
    print("生成地形分析测试数据集")
    print("=" * 70)
    
    # 1. 生成DEM
    print("\n[1] 生成DEM (数字高程模型)...")
    dem = generate_dem(width, height, bounds)
    save_raster(dem, 'dem_terrain.tif', bounds, 
                description='Digital Elevation Model for terrain analysis')
    
    # 2. 生成Slope (Test #1, #9)
    print("\n[2] 计算坡度 Slope (Test #1, #9)...")
    slope = calculate_slope(dem, cell_size_x, cell_size_y)
    save_raster(slope, 'slope.tif', bounds,
                description='Slope in degrees (0-90)')
    
    # 3. 生成Aspect (Test #2, #4)
    print("\n[3] 计算坡向 Aspect (Test #2, #4)...")
    aspect = calculate_aspect(dem, cell_size_x, cell_size_y)
    save_raster(aspect, 'aspect.tif', bounds,
                description='Aspect in degrees (0-360, -1 for flat areas)')
    
    # 4. 生成Rainfall (Test #3)
    print("\n[4] 生成降雨量 Rainfall (Test #3)...")
    rainfall = calculate_rainfall(width, height, bounds)
    save_raster(rainfall, 'rainfall.tif', bounds,
                description='Annual rainfall in mm')
    
    # 5. 生成Ruggedness Index (Test #6)
    print("\n[5] 计算粗糙度指数 Ruggedness Index (Test #6)...")
    ruggedness = calculate_ruggedness(dem)
    save_raster(ruggedness, 'ruggedness.tif', bounds,
                description='Terrain Ruggedness Index (TRI)')
    
    # 6. 生成Hillshade (Test #10)
    print("\n[6] 计算山体阴影 Hillshade (Test #10)...")
    hillshade = calculate_hillshade(dem, azimuth=300, altitude=40)
    save_raster(hillshade, 'hillshade.tif', bounds,
                description='Hillshade (azimuth=300, altitude=40)',
                data_type='uint8')
    
    print("\n" + "=" * 70)
    print("生成完成！")
    print("=" * 70)
    
    print("\n生成的文件:")
    print("  1. dem_terrain.tif      - DEM数字高程模型 (所有测试的基础)")
    print("  2. slope.tif            - 坡度 (Test #1, #9)")
    print("  3. aspect.tif           - 坡向 (Test #2, #4)")
    print("  4. rainfall.tif         - 降雨量 (Test #3)")
    print("  5. ruggedness.tif       - 粗糙度指数 (Test #6)")
    print("  6. hillshade.tif        - 山体阴影 (Test #10)")
    
    print("\nTest #5 和 #8 (Hypsometric curves):")
    print("  - 在QGIS中打开: Processing → Toolbox → 搜索 'Hypsometric'")
    print("  - INPUT_DEM: dem_terrain.tif")
    print("  - STEP: 100 (Test #5) 或 50 (Test #8)")
    print("  - USE_PERCENTAGE: true")
    print("  - 输出为CSV文件和图表")
    
    print("\n各测试任务对应关系:")
    print("  Test #1: 坡度筛选 9-30度 → 使用 slope.tif")
    print("  Test #2: 筛选东向坡 → 使用 aspect.tif (45-135度)")
    print("  Test #3: 降雨量>1000mm → 使用 rainfall.tif")
    print("  Test #4: 坡向分析(太阳能板) → 使用 aspect.tif")
    print("  Test #5: 高程分布(农业) → 使用 dem_terrain.tif")
    print("  Test #6: 粗糙度(城市开发) → 使用 ruggedness.tif")
    print("  Test #8: 高程分布(水文) → 使用 dem_terrain.tif")
    print("  Test #9: 坡度分析(铁路) → 使用 slope.tif")
    print("  Test #10: 山体阴影可视化 → 使用 hillshade.tif")
    
    print("\n验证数据:")
    print(f"  坡度在9-30度的区域: {np.sum((slope >= 9) & (slope <= 30))} 像元")
    print(f"  东向坡(45-135度): {np.sum((aspect >= 45) & (aspect <= 135))} 像元")
    print(f"  降雨>1000mm区域: {np.sum(rainfall > 1000)} 像元")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
