#!/usr/bin/env python3
"""
Documentation Distributor
将QGIS文档按服务配置分配到各个服务目录
"""

import shutil
from pathlib import Path
from typing import Dict, List

# 文档分配映射（服务名 -> 文档文件列表）
DOC_MAPPING = {
    "qgis-vector-geometry-transform-mcp": [
        "qgis/vectorgeometry.rst.txt"  # 将从中提取特定工具
    ],
    "qgis-vector-geometry-buffer-mcp": [
        "qgis/vectorgeometry.rst.txt"  # 将从中提取特定工具
    ],
    "qgis-vector-geometry-hull-bounds-mcp": [
        "qgis/vectorgeometry.rst.txt"  # 将从中提取特定工具
    ],
    "qgis-vector-geometry-vertex-mcp": [
        "qgis/vectorgeometry.rst.txt"  # 将从中提取特定工具
    ],
    "qgis-vector-polygon-line-mcp": [
        "qgis/vectorgeometry.rst.txt"  # 将从中提取特定工具
    ],
    "qgis-vector-analysis-overlay-mcp": [
        "qgis/vectoranalysis.rst.txt",
        "qgis/vectoroverlay.rst.txt"
    ],
    "qgis-vector-general-creation-mcp": [
        "qgis/vectorgeneral.rst.txt",
        "qgis/vectorcreation.rst.txt"
    ],
    "qgis-vector-table-selection-mcp": [
        "qgis/vectortable.rst.txt",
        "qgis/vectorselection.rst.txt",
        "qgis/vectortiles.rst.txt"
    ],
    "qgis-raster-analysis-mcp": [
        "qgis/rasteranalysis.rst.txt",
        "qgis/rasterterrainanalysis.rst.txt"
    ],
    "qgis-raster-tools-creation-mcp": [
        "qgis/rastercreation.rst.txt",
        "qgis/rastertools.rst.txt"
    ],
    "qgis-gdal-raster-mcp": [
        "gdal/rasteranalysis.rst.txt",
        "gdal/rasterconversion.rst.txt",
        "gdal/rastermiscellaneous.rst.txt",
        "gdal/rasterextraction.rst.txt",
        "gdal/rasterprojections.rst.txt"
    ],
    "qgis-gdal-vector-mcp": [
        "gdal/vectorgeoprocessing.rst.txt",
        "gdal/vectorconversion.rst.txt",
        "gdal/vectormiscellaneous.rst.txt"
    ],
    "qgis-cartography-plots-mcp": [
        "qgis/cartography.rst.txt",
        "qgis/plots.rst.txt"
    ],
    "qgis-database-network-mcp": [
        "qgis/database.rst.txt",
        "qgis/networkanalysis.rst.txt",
        "qgis/mesh.rst.txt",
        "qgis/interpolation.rst.txt",
        "qgis/gps.rst.txt",
        "qgis/layertools.rst.txt",
        "qgis/filetools.rst.txt",
        "qgis/modelertools.rst.txt"
    ]
}


class DocDistributor:
    """文档分配器"""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.docs_source = base_dir / "docs" / "processing_algs"
        self.services_dir = base_dir / "services"

    def distribute_all_docs(self):
        """分配所有文档"""
        print(f"📚 开始分配QGIS文档到各个服务...")
        print(f"📁 文档源目录: {self.docs_source}")
        print(f"📁 服务目录: {self.services_dir}\n")

        if not self.docs_source.exists():
            print(f"❌ 错误: 文档源目录不存在: {self.docs_source}")
            print(f"\n💡 提示:")
            print(f"  文档需要从QGIS官网下载。")
            print(f"  请查看 docs/README.md 了解如何获取文档。")
            print(f"\n  文档仅在实现新工具时需要，运行已有服务无需文档。")
            return

        # 检查是否有文档文件
        rst_files = list(self.docs_source.rglob("*.rst.txt"))
        if not rst_files:
            print(f"⚠️  警告: 未找到任何文档文件（*.rst.txt）")
            print(f"\n💡 提示:")
            print(f"  请从QGIS官网下载文档文件，放置到: {self.docs_source}")
            print(f"  查看 docs/README.md 了解详细说明。")
            print(f"\n  文档仅在实现新工具时需要，运行已有服务无需文档。")
            return

        total_services = len(DOC_MAPPING)
        for idx, (service_name, doc_files) in enumerate(DOC_MAPPING.items(), 1):
            print(f"[{idx}/{total_services}] 处理服务: {service_name}")
            self._distribute_service_docs(service_name, doc_files)

        # 复制公共文件
        self._copy_common_docs()

        print(f"\n✅ 文档分配完成!")
        print(f"\n📋 注意:")
        print(f"  - vectorgeometry.rst.txt 被多个服务共享")
        print(f"  - 后续可以使用工具分割脚本按工具ID提取特定部分")

    def _distribute_service_docs(self, service_name: str, doc_files: List[str]):
        """为单个服务分配文档"""
        service_dir = self.services_dir / service_name
        if not service_dir.exists():
            print(f"  ⚠️  服务目录不存在，跳过: {service_name}")
            return

        # 创建文档目录
        docs_dir = service_dir / "docs" / "processing_algs"
        docs_dir.mkdir(parents=True, exist_ok=True)

        # 复制文档文件
        copied = 0
        for doc_file in doc_files:
            src_path = self.docs_source / doc_file
            if not src_path.exists():
                print(f"  ⚠️  文档文件不存在: {doc_file}")
                continue

            # 创建目标目录结构
            relative_path = Path(doc_file)
            dst_path = docs_dir / relative_path

            # 创建子目录（如 qgis/, gdal/）
            dst_path.parent.mkdir(parents=True, exist_ok=True)

            # 复制文件
            shutil.copy2(src_path, dst_path)
            copied += 1

        print(f"  ✓ 复制了 {copied}/{len(doc_files)} 个文档文件")

    def _copy_common_docs(self):
        """复制公共文档文件"""
        print(f"\n📄 复制公共文档文件...")

        # algs_include.rst.txt 包含公共参数说明
        common_file = "algs_include.rst.txt"
        src_path = self.docs_source / common_file

        if not src_path.exists():
            print(f"  ⚠️  公共文档不存在: {common_file}")
            return

        copied = 0
        for service_name in DOC_MAPPING.keys():
            service_dir = self.services_dir / service_name
            docs_dir = service_dir / "docs" / "processing_algs"

            if docs_dir.exists():
                dst_path = docs_dir / common_file
                shutil.copy2(src_path, dst_path)
                copied += 1

        print(f"  ✓ 复制公共文档到 {copied} 个服务")

    def generate_doc_index(self):
        """为每个服务生成文档索引"""
        print(f"\n📇 生成文档索引...")

        for service_name, doc_files in DOC_MAPPING.items():
            service_dir = self.services_dir / service_name
            docs_dir = service_dir / "docs" / "processing_algs"

            if not docs_dir.exists():
                continue

            index_content = f"""# Documentation Index for {service_name}

This service includes documentation for the following categories:

"""
            for doc_file in doc_files:
                category = Path(doc_file).stem
                index_content += f"- {doc_file} - {category}\n"

            index_content += """
## Notes

- These documentation files are copied from the main QGIS documentation
- They may contain tools beyond what this specific service implements
- Use the service README for the definitive list of implemented tools

## Source

Original documentation: `docs/processing_algs/`
"""

            index_path = docs_dir / "README.md"
            index_path.write_text(index_content)

        print(f"  ✓ 生成了 {len(DOC_MAPPING)} 个索引文件")


def main():
    """主函数"""
    script_dir = Path(__file__).parent
    base_dir = script_dir.parent

    distributor = DocDistributor(base_dir)
    distributor.distribute_all_docs()
    distributor.generate_doc_index()

    print(f"\n🎯 下一步:")
    print(f"  1. 查看各服务的 docs/processing_algs/ 目录")
    print(f"  2. （可选）创建工具提取脚本，从vectorgeometry.rst.txt提取特定工具")
    print(f"  3. 开始实现服务的工具函数")


if __name__ == "__main__":
    main()
