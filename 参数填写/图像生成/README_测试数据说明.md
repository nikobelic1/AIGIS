# 测试数据集使用说明

## 📁 目录结构

所有测试数据位于: `/home/wzy/大论文实验补齐/参数填写/图像生成/`

```
图像生成/
├── 1/  - Test #1: 坡度筛选 9-30度
├── 2/  - Test #2: 东向坡筛选
├── 3/  - Test #3: 降雨量>1000mm
├── 4/  - Test #4: 坡向分析(太阳能板)
├── 5/  - Test #5: 高程分布(农业)
├── 6/  - Test #6: 粗糙度(城市开发)
├── 7/  - Test #7: 土壤适宜性分析
├── 8/  - Test #8: 高程分布(水文)
├── 9/  - Test #9: 坡度分析(铁路)
├── 10/ - Test #10: 山体阴影可视化
├── 11/ - Test #11: DTM filter
└── 12/ - Test #12: Relief地质可视化
```

---

## 📊 各测试详细说明

### ✅ Test #1: 坡度筛选 9-30度
**工具**: Raster calculator  
**输入数据**: `1/slope.tif`  
**QGIS操作**:
```
表达式: ("slope@1" >= 9) AND ("slope@1" <= 30)
```

---

### ✅ Test #2: 东向坡筛选  
**工具**: Raster calculator  
**输入数据**: `2/aspect.tif`  
**QGIS操作**:
```
表达式: ("aspect@1" >= 45) AND ("aspect@1" <= 135)
```

---

### ✅ Test #3: 降雨量>1000mm
**工具**: Raster calculator  
**输入数据**: `3/rainfall.tif`  
**QGIS操作**:
```
表达式: "rainfall@1" > 1000
```

---

### ✅ Test #4: 坡向分析(太阳能板)
**工具**: Aspect  
**输入数据**: DEM (可用`4/aspect.tif`直接查看结果)  
**说明**: aspect.tif已经是坡向计算结果，值范围0-360度

---

### ✅ Test #5: 高程分布(农业)
**工具**: Hypsometric curves  
**输入数据**: `5/dem_terrain.tif`  
**QGIS操作**:
1. Processing → Toolbox → 搜索 "Hypsometric"
2. INPUT_DEM: `5/dem_terrain.tif`
3. STEP: 100
4. USE_PERCENTAGE: true
5. OUTPUT_DIRECTORY: `5/output/`

---

### ✅ Test #6: 粗糙度(城市开发)
**工具**: Ruggedness index  
**输入数据**: `6/dem_terrain.tif` (已计算结果: `6/ruggedness.tif`)  
**说明**: ruggedness.tif是地形粗糙度指数，值越高表示地形越复杂

---

### ✅ Test #7: 土壤适宜性分析
**工具**: Raster calculator  
**输入数据**: 
- `7/soil_type.tif`
- `7/pH.tif`
- `7/drainage.tif`

**QGIS操作**:
```
表达式: ("soil_type@1" = 2) AND ("pH@1" >= 6.0) AND ("pH@1" <= 7.5) AND ("drainage@1" = 2)
```
**注意**: 使用 `=` 而不是 `==`

---

### ✅ Test #8: 高程分布(水文)
**工具**: Hypsometric curves  
**输入数据**: `8/dem_terrain.tif`  
**QGIS操作**:
1. Processing → Toolbox → 搜索 "Hypsometric"
2. INPUT_DEM: `8/dem_terrain.tif`
3. STEP: 50 (比Test #5更精细)
4. USE_PERCENTAGE: true
5. OUTPUT_DIRECTORY: `8/output/`

---

### ✅ Test #9: 坡度分析(铁路)
**工具**: Slope  
**输入数据**: `9/dem_terrain.tif` (已计算结果: `9/slope.tif`)  
**说明**: slope.tif是坡度计算结果，单位为度(0-90)

---

### ✅ Test #10: 山体阴影可视化
**工具**: Hillshade  
**输入数据**: `10/dem_terrain.tif` (已生成结果: `10/hillshade.tif`)  
**参数**:
- Z_FACTOR: 1
- AZIMUTH: 300° (西北光照)
- V_ANGLE: 40°

---

### ✅ Test #11: DTM filter (slope-based)
**工具**: DTM filter (slope-based)  
**输入数据**: `11/dem_terrain.tif`  
**参数**:
- BAND: 1
- RADIUS: 5
- TERRAIN_SLOPE: 30
- FILTER_MODIFICATION: 0
- STANDARD_DEVIATION: 0.1

---

### ✅ Test #12: Relief地质可视化
**工具**: Relief  
**输入数据**: `12/dem_terrain.tif`  
**参数**:
- Z_FACTOR: 1
- AUTO_COLORS: true

---

## 🔧 数据规格

所有栅格数据规格:
- **CRS**: EPSG:4326 (WGS84地理坐标系)
- **范围**: 116.0°E - 116.3°E, 39.0°N - 39.24°N
- **分辨率**: 500 × 400 像元
- **格式**: GeoTIFF (.tif)

### DEM数据
- **dem_terrain.tif**: 高程范围 271-1941米

### 坡度数据
- **slope.tif**: 坡度范围 0.01-16.90度
- **包含20,105个像元在9-30度范围**

### 坡向数据
- **aspect.tif**: 坡向范围 0-360度
- **包含47,946个东向坡像元(45-135度)**

### 降雨数据
- **rainfall.tif**: 降雨量范围 630-1600mm
- **包含127,585个>1000mm区域**

### 粗糙度数据
- **ruggedness.tif**: 粗糙度指数范围 0.29-15.54

### 山体阴影
- **hillshade.tif**: 灰度值范围 0-254

### 土壤数据
- **soil_type.tif**: 土壤类型 1-5 (2=壤土)
- **pH.tif**: pH值 6.21-8.50
- **drainage.tif**: 排水条件 1-3 (2=排水良好)

---

## 📝 QGIS栅格计算器语法注意事项

⚠️ **重要**: QGIS使用SQL风格语法

- ✅ 正确: `"layer@1" = 2`
- ❌ 错误: `"layer@1" == 2`

**比较运算符**:
- 等于: `=` (不是 `==`)
- 大于等于: `>=`
- 小于等于: `<=`
- 逻辑与: `AND` 或 `*`
- 逻辑或: `OR` 或 `+`

---

## 🚀 快速开始

1. **打开QGIS**
2. **加载对应测试目录的数据**
3. **根据上述说明执行相应工具**
4. **保存结果到测试目录的output子目录**

---

## 📚 生成脚本

- `generate_terrain_analysis_data.py` - 生成地形分析数据(DEM, slope, aspect等)
- `generate_soil_rasters.py` - 生成土壤相关数据(Test #7)
- `organize_test_data.py` - 整理数据到各测试目录

重新生成所有数据:
```bash
cd /home/wzy/大论文实验补齐/参数填写/图像生成
python generate_terrain_analysis_data.py
python organize_test_data.py
```
