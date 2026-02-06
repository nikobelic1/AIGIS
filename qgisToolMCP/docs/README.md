# QGIS Processing Algorithms Documentation

## 📘 About Documentation

This directory should contain official QGIS processing algorithm documentation files (RST format), **documentation is not included in the Git repository**.

**Purpose**: Only needed when implementing new tools or updating tools. Running existing services does not require downloading documentation.

---

## 📥 How to Obtain Documentation

### QGIS Official Documentation

Visit the QGIS official documentation website to download the required algorithm documentation:

**🔗 Official Link**: https://docs.qgis.org/latest/en/docs/user_manual/processing_algs/

### Required Files

Download the following files and place them in the corresponding directories:

**QGIS Native Algorithms** (`docs/processing_algs/qgis/`):
- vectorgeneral.rst.txt
- vectorgeometry.rst.txt
- vectoranalysis.rst.txt
- vectoroverlay.rst.txt
- vectorcreation.rst.txt
- vectorselection.rst.txt
- vectortable.rst.txt
- vectortiles.rst.txt
- rasteranalysis.rst.txt
- rasterterrainanalysis.rst.txt
- rastercreation.rst.txt
- rastertools.rst.txt
- cartography.rst.txt
- database.rst.txt
- filetools.rst.txt
- gps.rst.txt
- interpolation.rst.txt
- layertools.rst.txt
- mesh.rst.txt
- modelertools.rst.txt
- networkanalysis.rst.txt
- plots.rst.txt
- otb.rst.txt (optional)

**GDAL Algorithms** (`docs/processing_algs/gdal/`):
- rasteranalysis.rst.txt
- rasterconversion.rst.txt
- rasterextraction.rst.txt
- rastermiscellaneous.rst.txt
- rasterprojections.rst.txt
- vectorconversion.rst.txt
- vectorgeoprocessing.rst.txt
- vectormiscellaneous.rst.txt

**Common Files** (`docs/processing_algs/`):
- algs_include.rst.txt

---

## 📂 Directory Structure

```
docs/processing_algs/
├── algs_include.rst.txt
├── qgis/
│   ├── vectorgeneral.rst.txt
│   ├── vectorgeometry.rst.txt
│   └── ... (20+ files)
└── gdal/
    ├── rasteranalysis.rst.txt
    └── ... (8+ files)
```

---

## 🔄 Distribute Documentation to Services

After downloading documentation, run the distribution script to copy documentation to each service:

```bash
python3 scripts/distribute_docs.py
```

---

## ℹ️ Notes

- Documentation is only used for development and implementing new tools
- Implemented services can run without documentation
- Recommend downloading documentation matching your QGIS version
- Documentation follows QGIS official licensing

**QGIS Documentation Version**: 3.22+
