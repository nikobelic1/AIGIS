"""
Match each subtask to the most appropriate QGIS tool using sentence-transformers.
"""
import json, re, random
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from collections import defaultdict

# Paths
TASK_CORPUS = "/home/wzy/大论文实验补齐/RAG/taskRAG/data/taskCorpus_with_content.json"
TOOLS_PATH = "/home/wzy/大论文实验补齐/model/parameter/data/qgis_tools_filtered.json"
OUTPUT = "/home/wzy/大论文实验补齐/RAG/toolRAG/data/subtask_tool_matched.json"

THRESHOLD = 0.38
# 第一名和第二名比值>此值说明匹配不明确，剔除
AMBIGUITY_RATIO = 0.95
MODEL_NAME = "all-MiniLM-L6-v2"

def load():
    with open(TASK_CORPUS, 'r', encoding='utf-8') as f:
        tasks = json.load(f)
    with open(TOOLS_PATH, 'r', encoding='utf-8') as f:
        tools = json.load(f)['algorithms']
    return tasks, tools

def parse_subtasks(tasks):
    entries = []
    for idx, item in enumerate(tasks):
        for line in item['SubTasks'].strip().split('\n'):
            line = line.strip()
            if not line:
                continue
            m = re.match(r'\s*\d+\.\s*(.*)', line)
            text = m.group(1).strip() if m else line
            if text:
                entries.append({
                    'task_idx': idx,
                    'task_name': item['Task'],
                    'subtask_text': text
                })
    return entries

# Fallback descriptions for GDAL tools that have empty shortHelpString
FALLBACK_DESC = {
    "gdal:buffervectors": "This algorithm computes a buffer area for all the features in an input vector layer, using a fixed or dynamic distance.",
    "gdal:buildvirtualraster": "This algorithm builds a virtual raster (VRT) from a list of input raster datasets, allowing them to be treated as a single raster layer without merging the actual data.",
    "gdal:cliprasterbyextent": "This algorithm clips a raster layer to a specified bounding box extent.",
    "gdal:cliprasterbymasklayer": "This algorithm clips a raster layer using the features of a mask polygon layer, retaining only pixels that fall within the mask.",
    "gdal:clipvectorbyextent": "This algorithm clips a vector layer to a specified bounding box extent.",
    "gdal:clipvectorbypolygon": "This algorithm clips a vector layer using the features of a mask polygon layer.",
    "gdal:colorrelief": "This algorithm creates a color relief raster from elevation data, applying a color ramp based on elevation values.",
    "gdal:contour": "This algorithm generates contour lines from a raster digital elevation model (DEM).",
    "gdal:contour_polygon": "This algorithm generates contour polygons from a raster digital elevation model (DEM), creating filled polygons between contour intervals.",
    "gdal:executesql": "This algorithm executes a SQL query against a vector data source, allowing filtering, joining, and transformation of spatial data.",
    "gdal:extractprojection": "This algorithm extracts the coordinate reference system (CRS) information from a layer and saves it as a .prj file.",
    "gdal:fillnodata": "This algorithm fills NoData areas in a raster by interpolating values from surrounding valid pixels.",
    "gdal:gdal2tiles": "This algorithm generates map tiles (XYZ/TMS) from a raster layer for web map publishing.",
    "gdal:gdal2xyz": "This algorithm converts a raster layer to an XYZ ASCII file containing pixel center coordinates and values.",
    "gdal:gdalinfo": "This algorithm returns basic information about a raster layer, including extent, resolution, band count, and coordinate system.",
    "gdal:gridaverage": "This algorithm interpolates a raster surface from point data using a moving average method.",
    "gdal:griddatametrics": "This algorithm interpolates a raster surface from point data, computing various data metrics within the search window.",
    "gdal:gridinversedistance": "This algorithm interpolates a raster surface from point data using Inverse Distance Weighted (IDW) interpolation.",
    "gdal:gridinversedistancenearestneighbor": "This algorithm interpolates a raster surface from point data using IDW interpolation with nearest neighbor searching.",
    "gdal:gridlinear": "This algorithm interpolates a raster surface from point data using linear interpolation.",
    "gdal:gridnearestneighbor": "This algorithm interpolates a raster surface from point data using nearest neighbor interpolation.",
    "gdal:importvectorintopostgisdatabaseavailableconnections": "This algorithm exports a vector layer to a PostgreSQL/PostGIS database using an existing database connection.",
    "gdal:importvectorintopostgisdatabasenewconnection": "This algorithm exports a vector layer to a PostgreSQL/PostGIS database by creating a new database connection.",
    "gdal:merge": "This algorithm merges multiple raster layers into a single raster, combining adjacent or overlapping tiles into one seamless output.",
    "gdal:nearblack": "This algorithm sets pixels that are nearly black (or nearly white) to NoData, useful for removing collars and borders from raster data.",
    "gdal:offsetcurve": "This algorithm creates offset curves from line features, generating new lines at a specified distance from the original lines.",
    "gdal:ogrinfo": "This algorithm returns metadata and information about a vector layer including feature count, geometry type, and field definitions.",
    "gdal:ogrinfojson": "This algorithm returns vector layer information in JSON format, including geometry type, feature count, and field definitions.",
    "gdal:onesidebuffer": "This algorithm creates a buffer on only one side of line features at a specified distance.",
    "gdal:overviews": "This algorithm builds raster pyramids (overviews) to improve display performance when viewing large raster datasets at different scales.",
    "gdal:pansharp": "This algorithm performs pansharpening, fusing a high-resolution panchromatic image with lower-resolution multispectral imagery to create a high-resolution color image.",
    "gdal:pcttorgb": "This algorithm converts a palette-based (indexed color) raster image to an RGB (three-band) raster.",
    "gdal:pointsalonglines": "This algorithm creates points at regular distances along line geometries.",
    "gdal:polygonize": "This algorithm converts a raster layer to a polygon vector layer, creating polygons from contiguous regions of similar pixel values.",
    "gdal:proximity": "This algorithm generates a raster distance map, computing the Euclidean distance from each pixel to the nearest target pixel.",
    "gdal:rasterize": "This algorithm converts a vector layer to a raster, burning vector geometries into a raster grid.",
    "gdal:rasterize_over": "This algorithm rasterizes a vector layer, overwriting pixels with attribute values from the vector data.",
    "gdal:rasterize_over_fixed_value": "This algorithm rasterizes a vector layer, overwriting pixels with a fixed constant value.",
    "gdal:retile": "This algorithm retiles a set of raster tiles to a new tile grid, optionally resampling to a different resolution.",
    "gdal:rgbtopct": "This algorithm converts an RGB raster image to a palette-based (indexed color) image using median cut or dithering algorithms.",
    "gdal:roughness": "This algorithm calculates the roughness of a Digital Elevation Model, measuring the difference between the maximum and minimum value in a neighborhood.",
    "gdal:sieve": "This algorithm removes small raster polygons by replacing them with the value of the largest neighboring polygon, useful for cleaning classification results.",
    "gdal:tileindex": "This algorithm creates a vector tile index containing the footprints of multiple raster files in a directory.",
    "gdal:tpitopographicpositionindex": "This algorithm calculates the Topographic Position Index (TPI), comparing the elevation of each cell to the mean elevation of its surrounding neighborhood.",
    "gdal:translate": "This algorithm converts raster data between different formats, optionally applying scaling, resampling, and subsetting.",
    "gdal:triterrainruggednessindex": "This algorithm calculates the Terrain Ruggedness Index (TRI), measuring terrain heterogeneity by computing the difference between a central pixel and its neighbors.",
    "gdal:viewshed": "This algorithm performs viewshed analysis, determining which areas are visible from a given observer point on a terrain surface.",
    "gdal:warpreproject": "This algorithm reprojects a raster layer to a different coordinate reference system (CRS), resampling pixel values to the new projection.",
    "qgis:rectanglesovalsdiamondsvariable": "This algorithm creates rectangle, oval or diamond-shaped polygons from input points with variable width, height and rotation defined by attribute fields.",
}

def build_tool_docs(tools):
    docs, metas = [], []
    for t in tools:
        name = t['displayName']
        raw_desc = t['shortHelpString'].strip()
        desc = raw_desc if raw_desc else FALLBACK_DESC.get(t['id'], f"This is the '{name}' tool for geospatial data processing in QGIS.")
        help_clean = re.sub(r'<[^>]+>', '', desc)[:400]
        docs.append(f"{name}: {help_clean}")
        metas.append({'id': t['id'], 'name': name, 'description': desc})
    return docs, metas

def main():
    print("=" * 60)
    print("1. 加载数据")
    tasks, tools = load()
    print(f"  任务条目: {len(tasks)}, 工具: {len(tools)}")

    subtask_entries = parse_subtasks(tasks)
    print(f"  子任务实例: {len(subtask_entries)}")

    tool_docs, tool_metas = build_tool_docs(tools)
    unique_texts = list(set(e['subtask_text'] for e in subtask_entries))
    print(f"  唯一子任务: {len(unique_texts)}")

    print("\n2. 加载模型并编码")
    model = SentenceTransformer(MODEL_NAME)
    print("  编码工具...")
    tool_embs = model.encode(tool_docs, batch_size=128, show_progress_bar=True, convert_to_numpy=True)
    print("  编码子任务...")
    sub_embs = model.encode(unique_texts, batch_size=256, show_progress_bar=True, convert_to_numpy=True)

    print(f"\n3. 匹配 (阈值={THRESHOLD}, 模糊比={AMBIGUITY_RATIO})")
    match_map = {}
    chunk = 1000
    matched = low_conf = unmatched = 0
    for i in range(0, len(unique_texts), chunk):
        end = min(i + chunk, len(unique_texts))
        sim = cosine_similarity(sub_embs[i:end], tool_embs)
        for j, (text, scores) in enumerate(zip(unique_texts[i:end], sim)):
            sorted_idx = np.argsort(scores)[::-1]
            best_idx = int(sorted_idx[0])
            best_score = float(scores[best_idx])
            second_score = float(scores[sorted_idx[1]]) if len(sorted_idx) > 1 else 0
            if best_score < THRESHOLD:
                match_map[text] = None
                unmatched += 1
            elif second_score > 0 and second_score / best_score > AMBIGUITY_RATIO:
                match_map[text] = None
                low_conf += 1
            else:
                match_map[text] = {'tool': tool_metas[best_idx], 'score': best_score}
                matched += 1
        if end % 5000 == 0:
            print(f"  进度: {end}/{len(unique_texts)}")
    print(f"  匹配: {matched}, 模糊剔除: {low_conf}, 低于阈值: {unmatched}")

    print("\n4. 构建输出...")
    output = []
    excluded = 0
    for entry in subtask_entries:
        m = match_map.get(entry['subtask_text'])
        if m is None:
            excluded += 1
            continue
        t = m['tool']
        content = f"Task: {entry['task_name']}\nSubTask: {entry['subtask_text']}\nTool:{t['name']}\nTool_description: {t['description']}"
        output.append({
            "Task": entry['task_name'],
            "Subtask": entry['subtask_text'],
            "Tool": t['name'],
            "Tool_description": t['description'],
            "Content": content
        })
    print(f"  输出: {len(output)}, 剔除: {excluded}")

    print("\n5. 统计...")
    tc = defaultdict(int)
    for o in output:
        tc[o['Tool']] += 1
    print(f"  使用工具种类: {len(tc)}")
    print("  Top 20:")
    for name, cnt in sorted(tc.items(), key=lambda x: -x[1])[:20]:
        print(f"    {cnt:5d}  {name}")

    print("\n" + "=" * 60)
    print("6. 抽检 (30条)")
    random.seed(42)
    for i, s in enumerate(random.sample(output, min(30, len(output)))):
        print(f"\n  [{i+1}] {s['Subtask']}")
        print(f"       -> {s['Tool']}")

    print(f"\n7. 保存到 {OUTPUT}")
    with open(OUTPUT, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print("  完成!")

if __name__ == "__main__":
    main()
