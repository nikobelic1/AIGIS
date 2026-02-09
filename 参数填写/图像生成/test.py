import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
from scipy import ndimage
import math

def generate_slope_optimized_dem(width, height, bounds):
    """
    生成专门优化用于坡度分析的DEM数据
    """
    
    # 创建坐标网格
    x = np.linspace(0, 1, width)
    y = np.linspace(0, 1, height)
    X, Y = np.meshgrid(x, y)
    
    # 基础高程 - 使用合理的海拔范围
    base_elevation = 500.0
    
    # 1. 创建平滑的地形基底
    # 使用数学函数确保连续性和可微性
    terrain = base_elevation + 200 * np.sin(X * 3 * np.pi) * np.cos(Y * 2 * np.pi)
    
    # 2. 添加大尺度地形变化 - 确保平滑
    large_scale = 300 * np.exp(-((X - 0.5)**2 + (Y - 0.4)**2) / 0.2)
    terrain += large_scale
    
    # 3. 添加第二个山峰
    peak2 = 250 * np.exp(-((X - 0.7)**2 + (Y - 0.7)**2) / 0.15)
    terrain += peak2
    
    # 4. 创建河谷 - 使用平滑函数
    valley = -100 * np.exp(-((X - 0.3)**2 + (Y - 0.8)**2) / 0.1)
    terrain += valley
    
    # 5. 添加缓坡
    slope_trend = 50 * X + 30 * Y
    terrain += slope_trend
    
    # 6. 多次平滑处理，确保没有尖锐变化
    terrain = ndimage.gaussian_filter(terrain, sigma=2.0)
    terrain = ndimage.gaussian_filter(terrain, sigma=1.0)
    
    # 7. 添加非常小的噪声（避免完全平坦）
    np.random.seed(42)
    tiny_noise = np.random.normal(0, 0.5, (height, width))
    terrain += tiny_noise
    
    # 8. 最后平滑一次
    terrain = ndimage.gaussian_filter(terrain, sigma=0.5)
    
    # 9. 确保数值在合理范围内
    terrain = np.clip(terrain, 100, 1500)  # 限制在100-1500米
    
    # 10. 检查并修复任何NaN或无限值
    terrain = np.nan_to_num(terrain, nan=base_elevation, posinf=1500, neginf=100)
    
    return terrain.astype(np.float32)

def save_slope_ready_geotiff(dem_data, output_path, bounds):
    """
    保存专门用于坡度分析的GeoTIFF
    """
    height, width = dem_data.shape
    
    # 使用地理坐标系，确保单位正确
    crs = 'EPSG:4326'
    
    transform = from_bounds(bounds[0], bounds[1], bounds[2], bounds[3], width, height)
    
    # 检查数据质量
    print(f"数据检查:")
    print(f"  最小值: {np.min(dem_data):.2f}m")
    print(f"  最大值: {np.max(dem_data):.2f}m") 
    print(f"  平均值: {np.mean(dem_data):.2f}m")
    print(f"  标准差: {np.std(dem_data):.2f}m")
    print(f"  有NaN值: {np.any(np.isnan(dem_data))}")
    print(f"  有无限值: {np.any(np.isinf(dem_data))}")
    
    with rasterio.open(
        output_path,
        'w',
        driver='GTiff',
        height=height,
        width=width,
        count=1,
        dtype='float32',  # 明确指定数据类型
        crs=CRS.from_string(crs),
        transform=transform,
        compress='none',  # 不压缩，避免精度问题
        nodata=None,  # 不设置NoData值
        tiled=False   # 不分块，简化数据结构
    ) as dst:
        
        # 写入数据
        dst.write(dem_data, 1)
        
        # 添加统计信息
        dst.update_tags(
            1,  # band 1
            STATISTICS_MINIMUM=float(np.min(dem_data)),
            STATISTICS_MAXIMUM=float(np.max(dem_data)),
            STATISTICS_MEAN=float(np.mean(dem_data)),
            STATISTICS_STDDEV=float(np.std(dem_data))
        )
        
        dst.update_tags(
            TIFFTAG_SOFTWARE='Python Slope-Optimized DEM Generator',
            AREA_OR_POINT='Area',
            DESCRIPTION='Smooth DEM optimized for slope analysis'
        )
    
    print(f"坡度优化DEM已保存: {output_path}")

def verify_dem_for_slope(dem_path):
    """
    验证DEM是否适合坡度分析
    """
    print("\n验证DEM数据质量:")
    
    with rasterio.open(dem_path) as src:
        data = src.read(1)
        
        # 计算梯度来预测坡度计算
        grad_x = np.gradient(data, axis=1)
        grad_y = np.gradient(data, axis=0)
        slope_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        print(f"  文件格式: {src.driver}")
        print(f"  数据类型: {src.dtypes[0]}")
        print(f"  坐标系: {src.crs}")
        print(f"  变换矩阵: {src.transform}")
        print(f"  预计算坡度范围: {np.min(slope_magnitude):.4f} - {np.max(slope_magnitude):.4f}")
        print(f"  梯度是否有问题: {np.any(np.isnan(slope_magnitude)) or np.any(np.isinf(slope_magnitude))}")

def main():
    """主函数"""
    
    # 使用较小的尺寸进行测试
    width = 300
    height = 200
    
    # 设置地理范围
    bounds = (116.0, 39.0, 116.1, 39.067)  # 较小的范围
    
    output_path = 'slope_ready_dem.tif'
    
    print("生成坡度分析专用DEM...")
    
    dem_data = generate_slope_optimized_dem(width, height, bounds)
    
    print("保存GeoTIFF文件...")
    
    save_slope_ready_geotiff(dem_data, output_path, bounds)
    
    # 验证生成的文件
    verify_dem_for_slope(output_path)
    
    print(f"\n测试步骤:")
    print(f"1. 在QGIS中加载: {output_path}")
    print(f"2. 检查DEM渲染是否正常")
    print(f"3. 运行坡度工具:")
    print(f"   - 输入图层: slope_ready_dem")
    print(f"   - 输出: slope_result.tif")
    print(f"   - 坡度单位: 度 (degrees)")
    print(f"4. 如果还有问题，请告诉我具体的错误信息")

if __name__ == "__main__":
    try:
        import scipy
        main()
    except ImportError:
        print("请安装: pip install rasterio numpy scipy")