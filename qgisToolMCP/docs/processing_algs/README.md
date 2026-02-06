# QGIS Processing Algorithms Documentation Files

此目录包含QGIS处理算法的官方文档文件（RST格式）。

**注意**: 这些文档文件不会提交到Git仓库，需要从QGIS官网获取。

---

## 📂 目录结构

```
processing_algs/
├── README.md (本文件)
├── algs_include.rst.txt  # 公共参数说明
├── index.rst.txt          # 索引文件
├── otb.rst.txt            # OTB工具（可选）
├── qgis/                  # QGIS Native 算法文档
│   ├── vectorgeneral.rst.txt
│   ├── vectorgeometry.rst.txt
│   ├── ... (20+ 文件)
│   └── index.rst.txt
└── gdal/                  # GDAL 算法文档
    ├── rasteranalysis.rst.txt
    ├── vectorgeoprocessing.rst.txt
    ├── ... (8+ 文件)
    └── index.rst.txt
```

---

## 📥 获取文档

请查看 [../README.md](../README.md) 了解如何获取这些文档文件。

---

## 🔄 分配文档到服务

下载文档后，运行以下命令将文档分配到各个服务：

```bash
cd ../..  # 回到项目根目录
python3 scripts/distribute_docs.py
```

---

## 💡 说明

- 这些文档用于实现新工具时查阅算法ID和参数
- 运行已实现的服务不需要这些文档
- 文档采用QGIS官方许可协议
