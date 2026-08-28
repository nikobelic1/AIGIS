#!/usr/bin/env python3
"""
生成第二章 GIS复杂任务智能分解方法 执行流程图

形状约定：
- 椭圆 (Ellipse): 输入/输出
- 圆柱 (Cylinder): 数据库、集合、中间产物
- 方框 (Rectangle): 处理步骤
- 箭头: 数据/控制流向

包含除2.4实验配置与结果分析外的所有方法步骤
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Arc, Ellipse
from matplotlib.font_manager import FontProperties
import os

# ========== 字体配置 ==========
font_candidates = [
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
    '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',
]
chinese_font_path = None
for fp in font_candidates:
    if os.path.exists(fp):
        chinese_font_path = fp
        break

if chinese_font_path:
    fp_cn = FontProperties(fname=chinese_font_path)
    fp_cn_bold = FontProperties(fname=chinese_font_path, weight='bold')
    fp_cn_small = FontProperties(fname=chinese_font_path, size=7)
    fp_cn_xs = FontProperties(fname=chinese_font_path, size=6)
    fp_cn_tiny = FontProperties(fname=chinese_font_path, size=5.5)
    fp_cn_title = FontProperties(fname=chinese_font_path, size=13, weight='bold')
    fp_cn_section = FontProperties(fname=chinese_font_path, size=9, weight='bold')
    fp_cn_medium = FontProperties(fname=chinese_font_path, size=8)
    print(f"Using font: {chinese_font_path}")
else:
    fp_cn = fp_cn_bold = fp_cn_small = fp_cn_xs = fp_cn_tiny = None
    fp_cn_title = fp_cn_section = fp_cn_medium = None
    print("WARNING: No Chinese font found!")

# ========== 颜色方案 ==========
COLOR_CYLINDER = '#B8D4E3'
COLOR_CYLINDER_EDGE = '#4A7C9B'
COLOR_RECT = '#E8E8E8'
COLOR_RECT_EDGE = '#555555'
COLOR_ELLIPSE = '#D4E8C2'
COLOR_ELLIPSE_EDGE = '#5A8A3C'
COLOR_ARROW = '#333333'

# ========== 画布 ==========
fig, ax = plt.subplots(1, 1, figsize=(22, 30))
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_aspect('equal')
ax.axis('off')

# ========== 辅助绘图函数 ==========
def draw_cylinder(ax, cx, cy, w, h, text, font_prop=None, font_size=7,
                  face_color=COLOR_CYLINDER, edge_color=COLOR_CYLINDER_EDGE,
                  linewidth=1.2, zorder=5):
    """绘制圆柱形"""
    ellipse_h = h * 0.2
    rect_h = h - ellipse_h

    rect = FancyBboxPatch((cx - w/2, cy - h/2), w, rect_h,
                          boxstyle="round,pad=0.02",
                          facecolor=face_color, edgecolor=edge_color,
                          linewidth=linewidth, zorder=zorder)
    ax.add_patch(rect)

    top_ellipse = Arc((cx, cy - h/2 + rect_h), w, ellipse_h * 2,
                      angle=0, theta1=0, theta2=180,
                      facecolor=face_color, edgecolor=edge_color,
                      linewidth=linewidth, zorder=zorder+1)
    ax.add_patch(top_ellipse)

    bottom_ellipse = Arc((cx, cy - h/2), w, ellipse_h * 2,
                         angle=0, theta1=180, theta2=360,
                         facecolor=face_color, edgecolor=edge_color,
                         linewidth=linewidth, zorder=zorder+1)
    ax.add_patch(bottom_ellipse)

    if text:
        ax.text(cx, cy - h*0.05, text, ha='center', va='center',
                fontproperties=font_prop, fontsize=font_size, zorder=zorder+2)


def draw_rectangle(ax, cx, cy, w, h, text, font_prop=None, font_size=7,
                   face_color=COLOR_RECT, edge_color=COLOR_RECT_EDGE,
                   linewidth=1.2, zorder=5):
    """绘制圆角方框"""
    rect = FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                          boxstyle="round,pad=0.03",
                          facecolor=face_color, edgecolor=edge_color,
                          linewidth=linewidth, zorder=zorder)
    ax.add_patch(rect)
    if text:
        ax.text(cx, cy, text, ha='center', va='center',
                fontproperties=font_prop, fontsize=font_size, zorder=zorder+1)


def draw_ellipse_shape(ax, cx, cy, w, h, text, font_prop=None, font_size=8,
                       face_color=COLOR_ELLIPSE, edge_color=COLOR_ELLIPSE_EDGE,
                       linewidth=1.5, zorder=5):
    """绘制椭圆"""
    ellipse = Ellipse((cx, cy), w, h,
                      facecolor=face_color, edgecolor=edge_color,
                      linewidth=linewidth, zorder=zorder)
    ax.add_patch(ellipse)
    if text:
        ax.text(cx, cy, text, ha='center', va='center',
                fontproperties=fp_cn_bold, fontsize=font_size, zorder=zorder+1)


def arrow(ax, x1, y1, x2, y2, color=COLOR_ARROW, lw=1.2, zorder=3):
    """绘制简单箭头"""
    a = FancyArrowPatch((x1, y1), (x2, y2),
                        arrowstyle='-|>', color=color,
                        linewidth=lw, mutation_scale=12, zorder=zorder)
    ax.add_patch(a)


def label(ax, x, y, text, font_prop=None, font_size=7, color='#555555',
          ha='center', va='center'):
    """标签"""
    ax.text(x, y, text, ha=ha, va=va, fontproperties=font_prop,
            fontsize=font_size, color=color)


def dashed_box(ax, x1, y1, x2, y2, text='', color='#888888', lw=0.8, zorder=1):
    """虚线框"""
    rect = FancyBboxPatch((x1, y1), x2-x1, y2-y1,
                          boxstyle="round,pad=0.01",
                          facecolor='none', edgecolor=color,
                          linewidth=lw, linestyle='--', zorder=zorder)
    ax.add_patch(rect)
    if text:
        ax.text(x1 + 0.01, y2 + 0.003, text, ha='left', va='bottom',
                fontproperties=fp_cn_section, fontsize=9, color=color)


# ========== 标题 ==========
ax.text(0.5, 0.988, '第二章 GIS复杂任务智能分解方法执行流程', ha='center', va='center',
        fontproperties=fp_cn_title, fontsize=15, color='#1a1a1a')
ax.text(0.5, 0.973, '图例：  椭圆=输入/输出   方框=处理步骤   圆柱=库/集/中间产物   → =数据流向', ha='center',
        fontproperties=fp_cn_small, fontsize=7, color='#888888')

# ========== 全局坐标变量 ==========
# 两阶段布局
# 阶段一 (离线): y=0.62 ~ 0.96
# 阶段二 (在线): y=0.02 ~ 0.60

# ============================================================
# 阶段一：语料准备与知识增强（离线阶段）
# ============================================================
dashed_box(ax, 0.015, 0.615, 0.985, 0.958, '阶段一：语料准备与知识增强（离线构建）', '#7F8C8D')

# --- 2.1 语料生成 (水平流，位于上方) ---
y1 = 0.915
w_box = 0.115
h_box = 0.035
gap = 0.018

x_positions_21 = [0.08, 0.22, 0.36, 0.50, 0.665]

# GIS教材+QGIS文档 (圆柱)
draw_cylinder(ax, x_positions_21[0], y1, w_box*0.85, h_box*1.15,
              'GIS教材\n+QGIS文档', font_prop=fp_cn_xs, font_size=5.5)
arrow(ax, x_positions_21[0] + w_box*0.42, y1, x_positions_21[1] - w_box*0.5, y1)

# 手工构建典型案例
draw_rectangle(ax, x_positions_21[1], y1, w_box, h_box,
               '手工构建\n典型案例(39条)', font_prop=fp_cn_xs, font_size=5.5)
arrow(ax, x_positions_21[1] + w_box*0.5, y1, x_positions_21[2] - w_box*0.5, y1)

# GPT-4o多轮生成
draw_rectangle(ax, x_positions_21[2], y1, w_box, h_box,
               'GPT-4o多轮\n迭代生成(4492条)', font_prop=fp_cn_xs, font_size=5.5)
arrow(ax, x_positions_21[2] + w_box*0.5, y1, x_positions_21[3] - w_box*0.5, y1)

# 校验筛选
draw_rectangle(ax, x_positions_21[3], y1, w_box*0.9, h_box,
               '自动校验\n+人工抽检', font_prop=fp_cn_xs, font_size=5.5)
arrow(ax, x_positions_21[3] + w_box*0.45, y1, x_positions_21[4] - w_box*0.5, y1)

# 语料库 (最终产物圆柱)
draw_cylinder(ax, x_positions_21[4], y1, w_box*1.05, h_box*1.25,
              'GIS任务分解\n语料库(3538条)', font_prop=fp_cn_small, font_size=6.5,
              face_color='#FFF3CD', edge_color='#D4A017')

label(ax, 0.08, y1 + h_box*0.8, '2.1 语料生成', fp_cn_section, 8, '#2C3E50', ha='left')

# --- 从语料库分两路向下 ---
y2_top = y1 - h_box*0.7
corpus_cx = x_positions_21[4]

arrow(ax, corpus_cx, y2_top, corpus_cx, y2_top - 0.03)

# 分叉水平线
y2_mid = y2_top - 0.03
x_left = 0.28
x_right = 0.72
arrow(ax, corpus_cx, y2_mid, x_left, y2_mid, lw=0.8)
arrow(ax, corpus_cx, y2_mid, x_right, y2_mid, lw=0.8)

# --- 左路: 微调 (2.2.1) ---
y2_bottom = 0.66
arrow(ax, x_left, y2_mid, x_left, y2_bottom + h_box*0.5)

draw_rectangle(ax, x_left, y2_bottom, 0.18, h_box*1.15,
               '对话格式转换\n+ Tokenizer\n+ Label Masking', font_prop=fp_cn_xs, font_size=5.5)

arrow(ax, x_left, y2_bottom - h_box*0.55, x_left, y2_bottom - h_box*1.6)

draw_rectangle(ax, x_left, y2_bottom - h_box*1.9, 0.18, h_box*1.15,
               'LoRA微调训练\n(Phi-3-Small\n r=16, α=32)', font_prop=fp_cn_xs, font_size=5.5,
               face_color='#FFE0B2', edge_color='#E67E22')

arrow(ax, x_left, y2_bottom - h_box*1.9 - h_box*0.55, x_left, y2_bottom - h_box*3.1)

draw_cylinder(ax, x_left, y2_bottom - h_box*3.35, 0.18, h_box*1.25,
              '微调后模型\n(Phi-3-Small-LoRA)', font_prop=fp_cn_small, font_size=6.5,
              face_color='#FFE0B2', edge_color='#E67E22')

label(ax, x_left, y2_bottom + h_box*0.85, '2.2.1 小模型微调', fp_cn_section, 7.5, '#2C3E50')

# --- 右路: 知识库构建 (2.2.2 第一部分) ---
arrow(ax, x_right, y2_mid, x_right, y2_bottom + h_box*0.5)

draw_rectangle(ax, x_right, y2_bottom, 0.20, h_box*1.15,
               '文本向量化处理\n(OpenAI embedding-3-small\n dim=1536)', font_prop=fp_cn_xs, font_size=5.5)

arrow(ax, x_right, y2_bottom - h_box*0.55, x_right, y2_bottom - h_box*1.6)

draw_rectangle(ax, x_right, y2_bottom - h_box*1.9, 0.20, h_box*1.15,
               '数据库模式设计\n(表2.1:Task/SubTasks\n /Content字段)\n+密集向量索引构建', font_prop=fp_cn_xs, font_size=5)

arrow(ax, x_right, y2_bottom - h_box*1.9 - h_box*0.55, x_right, y2_bottom - h_box*3.1)

draw_cylinder(ax, x_right, y2_bottom - h_box*3.35, 0.20, h_box*1.25,
              'Milvus向量数据库\n(GIS任务分解知识库)', font_prop=fp_cn_small, font_size=6.5,
              face_color='#D5E8D4', edge_color='#6B8E23')

label(ax, x_right, y2_bottom + h_box*0.85, '2.2.2 知识库构建', fp_cn_section, 7.5, '#2C3E50')

# ============================================================
# 阶段二：在线推理流程
# ============================================================
dashed_box(ax, 0.015, 0.018, 0.985, 0.595, '阶段二：GIS复杂任务层级分解推理（在线执行）', '#2E86C1')

# --- 输入 ---
y_input = 0.565
x_main = 0.50

draw_ellipse_shape(ax, x_main, y_input, 0.18, 0.045, '用户输入\nGIS复杂任务',
                   font_size=9, linewidth=2.2)

# --- 输入分两路 ---
y_after_input = y_input - 0.035
arrow(ax, x_main, y_after_input, x_main, y_after_input - 0.012)

# 分叉
y_fork = y_after_input - 0.012
x_ret = 0.22  # 检索路径x
arrow(ax, x_main, y_fork, x_ret, y_fork, lw=0.8)

# --- 2.2.2 检索流程 (左侧) ---
y_ret_start = y_fork - 0.01
arrow(ax, x_ret, y_fork, x_ret, y_ret_start)

draw_rectangle(ax, x_ret, y_ret_start - h_box*0.6, 0.20, h_box,
               '向量化编码\n(embedding-3-small, dim=1536)', font_prop=fp_cn_xs, font_size=5.5)

arrow(ax, x_ret, y_ret_start - h_box*1.1, x_ret, y_ret_start - h_box*2.2)

draw_rectangle(ax, x_ret, y_ret_start - h_box*2.6, 0.20, h_box*1.05,
               '密集向量检索\n(Task字段,余弦相似度\n 精确最近邻, Top-5)', font_prop=fp_cn_xs, font_size=5.5)

arrow(ax, x_ret, y_ret_start - h_box*3.1, x_ret, y_ret_start - h_box*4.2)

draw_rectangle(ax, x_ret, y_ret_start - h_box*4.6, 0.20, h_box*1.05,
               '跨编码器重排序\n(BGE-reranker-v2-m3\n Content字段联合编码)', font_prop=fp_cn_xs, font_size=5.5)

arrow(ax, x_ret, y_ret_start - h_box*5.1, x_ret, y_ret_start - h_box*6.1)

draw_cylinder(ax, x_ret, y_ret_start - h_box*6.45, 0.18, h_box*1.1,
              '检索案例\n(Top-1)', font_prop=fp_cn_small, font_size=6,
              face_color='#D5E8D4', edge_color='#6B8E23')

label(ax, x_ret, y_ret_start + 0.01, '2.2.2 知识检索', fp_cn_section, 7.5, '#2C3E50')

# 知识库到检索的虚线（数据源关系）
arrow(ax, x_right, y2_bottom - h_box*3.35 - h_box*0.62, x_right, 0.595, lw=0.8,
      color='#999999')

# --- 2.2.3 协同推理 (中央主线) ---
# 检索结果回到主流程
y_ret_result = y_ret_start - h_box*6.45 - h_box*0.55
y_collab_top = 0.498

arrow(ax, x_ret, y_ret_result, x_ret + 0.08, y_ret_result, lw=0.8)
# 拐弯向上到主流程
# 简洁处理：从检索结果到提示词拼接
arrow(ax, x_ret, y_ret_result, x_ret, y_collab_top + 0.02, lw=0.8)

# 从输入下来的线继续
arrow(ax, x_main, y_fork, x_main, y_collab_top + 0.015)

# 输入也有一条到检索的线 (表示任务也用于检索)
arrow(ax, x_main + 0.09, y_fork, x_ret + 0.10, y_fork, lw=0.6, color='#999999')

# 提示词拼接
y_collab = y_collab_top
arrow(ax, x_ret + 0.08, y_collab_top + 0.02, x_main, y_collab_top + 0.02, lw=0.8)
arrow(ax, x_main, y_collab_top + 0.02, x_main, y_collab + h_box*0.55)

draw_rectangle(ax, x_main, y_collab, 0.22, h_box*1.1,
               '检索案例 + 任务描述\n按预设模板拼接提示词', font_prop=fp_cn_medium, font_size=7)

arrow(ax, x_main, y_collab - h_box*0.55, x_main, y_collab - h_box*1.8)

draw_rectangle(ax, x_main, y_collab - h_box*2.15, 0.22, h_box,
               '微调模型推理\n(Phi-3-Small-LoRA)', font_prop=fp_cn_small, font_size=7,
               face_color='#FFE0B2', edge_color='#E67E22')

label(ax, x_main, y_collab + h_box*0.8, '2.2.3 微调+RAG协同推理', fp_cn_section, 8, '#2C3E50')

# --- 一级分解结果 ---
y_level1 = 0.345
arrow(ax, x_main, y_collab - h_box*2.15 - h_box*0.5, x_main, y_level1 + h_box*0.55)

draw_cylinder(ax, x_main, y_level1, 0.24, h_box*1.25,
              '一级分解结果\n(覆盖完整工作流的子任务列表)', font_prop=fp_cn_small, font_size=7,
              face_color='#FFF3CD', edge_color='#D4A017')

label(ax, x_main + 0.15, y_level1, '2.3 层级分解·一级分解', fp_cn_section, 7.5, '#2C3E50', ha='left')

# --- 粒度评估 ---
y_gran = 0.275
arrow(ax, x_main, y_level1 - h_box*0.62, x_main, y_gran + h_box*0.55)

draw_rectangle(ax, x_main, y_gran, 0.26, h_box*1.35,
               '子任务粒度评估\n(检索相关性阈值τ=0.60\n + 微调模型二分类判定 YES/NO)', font_prop=fp_cn_small, font_size=6.5,
               face_color='#E8DAEF', edge_color='#7D3C98')

label(ax, x_main + 0.16, y_gran + h_box*0.4, '粒度评估', fp_cn_section, 7.5, '#2C3E50', ha='left')

# --- 分支判断 ---
y_branch = 0.215
arrow(ax, x_main, y_gran - h_box*0.67, x_main, y_branch + h_box*0.3)
arrow(ax, x_main, y_branch + h_box*0.3, x_main, y_branch)

# 水平分叉
x_yes = 0.26
x_no = 0.74
arrow(ax, x_main, y_branch, x_yes, y_branch, lw=0.8)
arrow(ax, x_main, y_branch, x_no, y_branch, lw=0.8)

label(ax, x_yes - 0.12, y_branch - 0.007, 'YES\n需继续分解', fp_cn_xs, 5.5, '#7D3C98', ha='right', va='top')
label(ax, x_no + 0.12, y_branch - 0.007, 'NO\n粒度合适', fp_cn_xs, 5.5, '#7D3C98', ha='left', va='top')

# YES分支
arrow(ax, x_yes, y_branch, x_yes, y_branch - h_box*0.6)

draw_rectangle(ax, x_yes, y_branch - h_box*1.1, 0.22, h_box*1.6,
               '二级任务分解\n(检索案例 + 一级分解上下文\n   + 微调模型推理\n   + 二级分解提示词引导)', font_prop=fp_cn_xs, font_size=5.5,
               face_color='#FFE0B2', edge_color='#E67E22')

arrow(ax, x_yes, y_branch - h_box*1.9, x_yes, y_branch - h_box*2.8)

draw_cylinder(ax, x_yes, y_branch - h_box*3.15, 0.18, h_box,
              '二级细化\n子任务', font_prop=fp_cn_small, font_size=6,
              face_color='#FFF3CD', edge_color='#D4A017')

label(ax, x_yes + 0.14, y_branch - h_box*0.3, '2.3 · 二级分解', fp_cn_section, 6.5, '#2C3E50', ha='left')

# NO分支
arrow(ax, x_no, y_branch, x_no, y_branch - h_box*0.6)

draw_cylinder(ax, x_no, y_branch - h_box*1.1, 0.18, h_box,
              '直接保留\n当前子任务', font_prop=fp_cn_small, font_size=6,
              face_color='#FFF3CD', edge_color='#D4A017')

# --- 汇总 ---
y_merge = 0.105
arrow(ax, x_yes, y_branch - h_box*3.15 - h_box*0.5, x_yes, y_merge + h_box*0.5)
arrow(ax, x_yes, y_merge + h_box*0.5, x_main, y_merge + h_box*0.5)

arrow(ax, x_no, y_branch - h_box*1.1 - h_box*0.5, x_no, y_merge + h_box*0.5)
arrow(ax, x_no, y_merge + h_box*0.5, x_main, y_merge + h_box*0.5)

arrow(ax, x_main, y_merge + h_box*0.5, x_main, y_merge + h_box*0.05)

draw_rectangle(ax, x_main, y_merge, 0.24, h_box*0.85,
               '汇总所有子任务并按执行顺序排列', font_prop=fp_cn_small, font_size=7,
               face_color='#D6EAF8', edge_color='#2471A3')

# --- 输出 ---
y_output = 0.042
arrow(ax, x_main, y_merge - h_box*0.42, x_main, y_output + 0.03)

draw_ellipse_shape(ax, x_main, y_output, 0.25, 0.048,
                   'GIS子任务序列\n（可执行子任务单元列表）',
                   font_size=9, linewidth=2.5,
                   face_color='#D4E8C2', edge_color='#2E7D32')

# ========== 补充的虚线连接（离线阶段数据来源）==========
# 微调模型向下连接到在线推理的模型使用
arrow(ax, x_left, y2_bottom - h_box*3.35 - h_box*0.62, x_left, 0.595, lw=0.8,
      color='#E67E22')

# ========== 保存 ==========
output_path = '/home/wzy/大论文实验补齐/ch2_flowchart.png'
fig.savefig(output_path, dpi=180, bbox_inches='tight', facecolor='white', edgecolor='none')
print(f"Flowchart saved to: {output_path}")
plt.close()
