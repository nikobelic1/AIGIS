"""
生成多样化的DEM测试数据
为每个测试文件夹创建不同的合成地形
"""
import numpy as np
from osgeo import gdal, osr
import os

def create_synthetic_dem(output_path, width=500, height=500, base_elevation=100, 
                         terrain_type='hills', noise_level=0.3, seed=None):
    """
    创建合成DEM
    
    Parameters:
    - output_path: 输出文件路径
    - width, height: 栅格尺寸
    - base_elevation: 基础海拔
    - terrain_type: 地形类型 ('hills', 'valley', 'mountain', 'plateau', 'ridge')
    - noise_level: 噪声级别 (0-1)
    - seed: 随机种子
    """
    if seed is not None:
        np.random.seed(seed)
    
    # 创建坐标网格
    x = np.linspace(0, 10, width)
    y = np.linspace(0, 10, height)
    X, Y = np.meshgrid(x, y)
    
    # 根据地形类型生成不同的高程
    if terrain_type == 'hills':
        # 多个小山丘
        Z = base_elevation + 50 * (np.sin(X) * np.cos(Y) + np.sin(2*X) * np.cos(0.5*Y))
    elif terrain_type == 'valley':
        # U型谷
        Z = base_elevation + 80 * (X**2 + (Y-5)**2) / 25
    elif terrain_type == 'mountain':
        # 中央高峰
        Z = base_elevation + 200 * np.exp(-((X-5)**2 + (Y-5)**2) / 5)
    elif terrain_type == 'plateau':
        # 平台地形
        Z = base_elevation + 100 * (1 - np.tanh((X-5)**2 + (Y-5)**2 - 10))
    elif terrain_type == 'ridge':
        # 山脊
        Z = base_elevation + 120 * np.exp(-(Y-5)**2 / 2) * (1 + 0.3 * np.sin(3*X))
    elif terrain_type == 'cone':
        # 圆锥形
        Z = base_elevation + 150 * np.maximum(0, 1 - np.sqrt((X-5)**2 + (Y-5)**2) / 5)
    elif terrain_type == 'saddle':
        # 马鞍形
        Z = base_elevation + 60 * ((X-5)**2 - (Y-5)**2)
    elif terrain_type == 'waves':
        # 波浪形
        Z = base_elevation + 40 * (np.sin(2*X) + np.cos(2*Y))
    else:
        Z = np.ones((height, width)) * base_elevation
    
    # 添加随机噪声
    if noise_level > 0:
        noise = np.random.randn(height, width) * noise_level * 20
        Z = Z + noise
    
    # 确保高程为正值
    Z = np.maximum(Z, 0)
    
    # 创建GeoTIFF
    driver = gdal.GetDriverByName('GTiff')
    dataset = driver.Create(output_path, width, height, 1, gdal.GDT_Float32)
    
    # 设置地理转换参数 (假设每像素1米)
    geotransform = (0, 1, 0, height, 0, -1)
    dataset.SetGeoTransform(geotransform)
    
    # 设置投影 (WGS84 UTM Zone 50N - 适合中国东部)
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32650)
    dataset.SetProjection(srs.ExportToWkt())
    
    # 写入数据
    band = dataset.GetRasterBand(1)
    band.WriteArray(Z.astype(np.float32))
    band.SetNoDataValue(-9999)
    
    # 计算统计信息
    band.ComputeStatistics(False)
    
    # 关闭数据集
    dataset = None
    
    print(f"Created {terrain_type} DEM: {output_path}")
    print(f"  Elevation range: {Z.min():.1f} - {Z.max():.1f} m")
    return Z.min(), Z.max()

# 为每个文件夹生成不同的DEM
base_path = "/home/wzy/大论文实验补齐/参数填写/图像生成"

# 定义每个文件夹的地形类型
terrain_configs = {
    # 1: {'type': 'hills', 'base': 100, 'noise': 0.2, 'seed': 42},
    # 2: {'type': 'valley', 'base': 150, 'noise': 0.3, 'seed': 123},
    # 3: {'type': 'mountain', 'base': 200, 'noise': 0.25, 'seed': 456},
    # 4: {'type': 'plateau', 'base': 500, 'noise': 0.15, 'seed': 789},
    # 5: {'type': 'ridge', 'base': 300, 'noise': 0.2, 'seed': 111},
    # 6: {'type': 'cone', 'base': 250, 'noise': 0.3, 'seed': 222},
    # 7: {'type': 'saddle', 'base': 400, 'noise': 0.25, 'seed': 333},
    8: {'type': 'waves', 'base': 180, 'noise': 0.2, 'seed': 444},
    9: {'type': 'hills', 'base': 350, 'noise': 0.35, 'seed': 555},
    10: {'type': 'mountain', 'base': 600, 'noise': 0.2, 'seed': 666},
    11: {'type': 'ridge', 'base': 450, 'noise': 0.28, 'seed': 777},
    12: {'type': 'plateau', 'base': 800, 'noise': 0.18, 'seed': 888},
}

print("开始生成多样化的DEM数据...")
print("=" * 60)

for folder_num, config in terrain_configs.items():
    folder_path = os.path.join(base_path, str(folder_num))
    if os.path.exists(folder_path):
        output_file = os.path.join(folder_path, "dem_terrain.tif")
        
        # 备份原有文件
        if os.path.exists(output_file):
            backup_file = os.path.join(folder_path, "dem_terrain_backup.tif")
            if not os.path.exists(backup_file):
                os.rename(output_file, backup_file)
                print(f"Backed up original DEM to: dem_terrain_backup.tif")
        
        # 生成新DEM
        print(f"\nFolder {folder_num}:")
        create_synthetic_dem(
            output_file,
            width=500,
            height=500,
            base_elevation=config['base'],
            terrain_type=config['type'],
            noise_level=config['noise'],
            seed=config['seed']
        )

print("\n" + "=" * 60)
print("DEM生成完成!")
print("\n地形类型分布:")
for folder_num, config in terrain_configs.items():
    print(f"  文件夹 {folder_num:2d}: {config['type']:10s} (基础海拔: {config['base']:4d}m)")
