#!/usr/bin/env python3
"""
将生成的测试数据整理到对应的测试目录
"""
import os
import shutil

# 基础目录
base_dir = "/home/wzy/大论文实验补齐/参数填写/图像生成"

# 文件迁移映射
# 格式: (源文件, [目标目录列表])
file_mappings = {
    # Test #4: Aspect (坡向分析-太阳能板)
    "aspect.tif": ["4"],
    
    # Test #5: DEM (高程分布-农业)
    # Test #6: DEM (粗糙度-城市开发) - 实际用ruggedness
    # Test #8: DEM (高程分布-水文)
    # Test #9: DEM (坡度分析-铁路) - 实际用slope
    # Test #10: DEM (山体阴影) - 实际用hillshade
    # Test #11: DEM (DTM filter)
    # Test #12: DEM (Relief)
    "dem_terrain.tif": ["5", "6", "8", "9", "10", "11", "12"],
    
    # Test #6: Ruggedness (粗糙度指数)
    "ruggedness.tif": ["6"],
    
    # Test #9: Slope (坡度分析-铁路)
    "slope.tif": ["9"],
    
    # Test #10: Hillshade (山体阴影可视化)
    "hillshade.tif": ["10"],
    
    # Test #3: Rainfall (降雨量) - 可选更新
    "rainfall.tif": ["3"],
}

def copy_files():
    """复制文件到目标目录"""
    
    print("=" * 70)
    print("整理测试数据到对应目录")
    print("=" * 70)
    
    summary = {
        "copied": [],
        "skipped": [],
        "errors": []
    }
    
    for source_file, target_dirs in file_mappings.items():
        source_path = os.path.join(base_dir, source_file)
        
        # 检查源文件是否存在
        if not os.path.exists(source_path):
            print(f"\n⚠️  源文件不存在: {source_file}")
            summary["errors"].append(f"{source_file} - 文件不存在")
            continue
        
        file_size = os.path.getsize(source_path) / 1024  # KB
        print(f"\n📄 {source_file} ({file_size:.1f} KB)")
        
        # 复制到每个目标目录
        for target_dir in target_dirs:
            target_path = os.path.join(base_dir, target_dir, source_file)
            
            # 检查目标文件是否已存在
            if os.path.exists(target_path):
                # 比较文件大小和修改时间
                target_size = os.path.getsize(target_path) / 1024
                source_mtime = os.path.getmtime(source_path)
                target_mtime = os.path.getmtime(target_path)
                
                if source_mtime > target_mtime:
                    print(f"  → Test #{target_dir}/ (更新)")
                    shutil.copy2(source_path, target_path)
                    summary["copied"].append(f"{source_file} → {target_dir}/")
                else:
                    print(f"  → Test #{target_dir}/ (已存在，跳过)")
                    summary["skipped"].append(f"{source_file} → {target_dir}/")
            else:
                print(f"  → Test #{target_dir}/ (新建)")
                shutil.copy2(source_path, target_path)
                summary["copied"].append(f"{source_file} → {target_dir}/")
    
    # 打印摘要
    print("\n" + "=" * 70)
    print("整理完成！")
    print("=" * 70)
    
    print(f"\n✅ 已复制: {len(summary['copied'])} 个文件")
    if summary["copied"]:
        for item in summary["copied"]:
            print(f"   - {item}")
    
    print(f"\n⏭️  已跳过: {len(summary['skipped'])} 个文件")
    if summary["skipped"]:
        for item in summary["skipped"][:5]:  # 只显示前5个
            print(f"   - {item}")
        if len(summary["skipped"]) > 5:
            print(f"   ... 还有 {len(summary['skipped']) - 5} 个")
    
    if summary["errors"]:
        print(f"\n❌ 错误: {len(summary['errors'])} 个")
        for item in summary["errors"]:
            print(f"   - {item}")
    
    # 显示测试目录状态
    print("\n" + "=" * 70)
    print("各测试目录数据状态:")
    print("=" * 70)
    
    test_info = {
        "1": "坡度筛选 9-30度 (Raster calculator)",
        "2": "东向坡筛选 (Raster calculator)", 
        "3": "降雨量>1000mm (Raster calculator)",
        "4": "坡向分析-太阳能板 (Aspect)",
        "5": "高程分布-农业 (Hypsometric curves)",
        "6": "粗糙度-城市开发 (Ruggedness index)",
        "7": "土壤适宜性分析 (Raster calculator)",
        "8": "高程分布-水文 (Hypsometric curves)",
        "9": "坡度分析-铁路 (Slope)",
        "10": "山体阴影可视化 (Hillshade)",
        "11": "DTM filter (slope-based)",
        "12": "Relief地质可视化"
    }
    
    for test_num in sorted(test_info.keys(), key=int):
        test_dir = os.path.join(base_dir, test_num)
        files = [f for f in os.listdir(test_dir) if f.endswith('.tif')] if os.path.exists(test_dir) else []
        
        status = "✅" if files else "⚠️ "
        print(f"\nTest #{test_num}: {test_info[test_num]}")
        if files:
            for f in files:
                file_path = os.path.join(test_dir, f)
                file_size = os.path.getsize(file_path) / 1024
                print(f"  {status} {f} ({file_size:.1f} KB)")
        else:
            print(f"  {status} 无数据文件")

if __name__ == "__main__":
    try:
        copy_files()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
