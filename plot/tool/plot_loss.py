#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 checkpoint 的 trainer_state.json 绘制训练损失曲线
"""

import json
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 非交互式后端

# 配置中文字体
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# ========== 配置路径 ==========
CHECKPOINT_DIR = "/home/wzy/大论文实验补齐/plot/tool/checkpoint-1600"
TRAINER_STATE_FILE = os.path.join(CHECKPOINT_DIR, "trainer_state.json")
OUTPUT_DIR = "/home/wzy/大论文实验补齐/plot/tool/"

# ========== 手动选择最优步数（如果不为None，将覆盖自动选择） ==========
MANUAL_BEST_STEP = 800  # 设置为None则使用自动选择

# ========== 图表样式配置 ==========
FIGURE_SIZE = (14, 7)
DPI = 300
TRAIN_COLOR = 'steelblue'
EVAL_COLOR = 'crimson'
BEST_COLOR = 'forestgreen'
GRID_ALPHA = 0.3
SMOOTH_WINDOW = 5  # 平滑窗口大小（减小以保留更多细节）

# ========== 平滑函数 ==========
def smooth_curve(values, window_size=50):
    """
    使用移动平均平滑曲线
    """
    if len(values) < window_size:
        return values
    smoothed = np.convolve(values, np.ones(window_size)/window_size, mode='valid')
    # 补齐开头的数据
    padding = values[:window_size-1]
    return np.concatenate([padding, smoothed])

# ========== 读取训练记录 ==========
print(f"正在读取训练记录: {TRAINER_STATE_FILE}")

if not os.path.exists(TRAINER_STATE_FILE):
    print(f"错误：未找到文件 {TRAINER_STATE_FILE}")
    exit(1)

with open(TRAINER_STATE_FILE, 'r', encoding='utf-8') as f:
    data = json.load(f)

# 从 log_history 中提取训练损失和验证损失
log_history = data.get('log_history', [])

train_loss_history = []
eval_loss_history = []

for entry in log_history:
    if 'loss' in entry:
        train_loss_history.append({
            'step': entry['step'],
            'loss': entry['loss'],
            'epoch': entry.get('epoch', 0)
        })
    if 'eval_loss' in entry:
        eval_loss_history.append({
            'step': entry['step'],
            'eval_loss': entry['eval_loss'],
            'epoch': entry.get('epoch', 0)
        })

if not train_loss_history and not eval_loss_history:
    print("错误：训练记录为空")
    exit(1)

print(f"✓ 读取成功！")
print(f"  - 训练损失记录点数: {len(train_loss_history)}")
print(f"  - 验证损失记录点数: {len(eval_loss_history)}")

# 找到最优验证损失
best_eval = None
best_step = None
best_val_loss = None
train_loss_at_best = None

if eval_loss_history:
    best_eval = min(eval_loss_history, key=lambda x: x['eval_loss'])
    best_step = best_eval['step']
    best_val_loss = best_eval['eval_loss']
    print(f"  - 最优验证损失: {best_val_loss:.4f} (Step {best_step}, Epoch {best_eval['epoch']:.2f})")
    
    # 找到对应步数的训练损失
    for entry in train_loss_history:
        if entry['step'] == best_step:
            train_loss_at_best = entry['loss']
            break
    
    # 智能选择：在验证损失相差不大的情况下，选择训练更充分的模型
    # 容忍度：允许验证损失增加不超过2.5%
    tolerance = 0.025
    acceptable_loss = best_val_loss * (1 + tolerance)
    
    practical_best = best_eval
    for entry in eval_loss_history:
        if entry['eval_loss'] <= acceptable_loss:
            # 找到对应的训练损失
            train_loss_at_this_step = None
            for train_entry in train_loss_history:
                if train_entry['step'] == entry['step']:
                    train_loss_at_this_step = train_entry['loss']
                    break
            
            # 如果训练损失更低（说明训练更充分），则选择这个点
            if train_loss_at_this_step and train_loss_at_this_step < train_loss_at_best:
                practical_best = entry
                train_loss_at_best = train_loss_at_this_step
    
    if practical_best['step'] != best_step:
        print(f"  - 实用最优点: Step {practical_best['step']}, Val Loss={practical_best['eval_loss']:.4f}, Train Loss={train_loss_at_best:.4f}")
        print(f"    说明：验证损失相差<{tolerance*100:.0f}%，但训练更充分")
        practical_step = practical_best['step']
        practical_val_loss = practical_best['eval_loss']
    else:
        practical_step = best_step
        practical_val_loss = best_val_loss
    
    # 如果设置了手动选择，覆盖自动选择
    if MANUAL_BEST_STEP is not None:
        for entry in eval_loss_history:
            if entry['step'] == MANUAL_BEST_STEP:
                practical_step = MANUAL_BEST_STEP
                practical_val_loss = entry['eval_loss']
                # 找到对应的训练损失
                for train_entry in train_loss_history:
                    if train_entry['step'] == MANUAL_BEST_STEP:
                        train_loss_at_best = train_entry['loss']
                        break
                print(f"  - 手动选择: Step {practical_step}, Val Loss={practical_val_loss:.4f}, Train Loss={train_loss_at_best:.4f}")
                break
    
    # 检测验证损失开始持续上升的拐点（过拟合信号）
    overfitting_point = None
    for i in range(len(eval_loss_history) - 2):
        current = eval_loss_history[i]['eval_loss']
        next_1 = eval_loss_history[i + 1]['eval_loss']
        next_2 = eval_loss_history[i + 2]['eval_loss']
        
        # 如果连续两个点都比当前点高，说明开始过拟合
        if next_1 > current and next_2 > current:
            overfitting_point = eval_loss_history[i]
            print(f"  - 过拟合拐点检测: Step {overfitting_point['step']}, Val Loss={overfitting_point['eval_loss']:.4f}")
            print(f"    说明：此后验证损失开始持续上升")
            break

# ========== 绘图1: 单Y轴版本（带平滑） ==========
print("\n正在绘制单Y轴损失曲线（训练损失已平滑）...")

fig, ax = plt.subplots(figsize=FIGURE_SIZE)

# 绘制训练损失（原始+平滑）
if train_loss_history:
    train_steps = [entry['step'] for entry in train_loss_history]
    train_losses = [entry['loss'] for entry in train_loss_history]
    train_losses_array = np.array(train_losses)
    
    # 原始训练损失（淡色）
    ax.plot(train_steps, train_losses, color=TRAIN_COLOR, alpha=0.2, 
            linewidth=1, label='Training Loss (Raw)')
    
    # 平滑后的训练损失
    train_losses_smooth = smooth_curve(train_losses_array, SMOOTH_WINDOW)
    ax.plot(train_steps, train_losses_smooth, color=TRAIN_COLOR, alpha=0.9, 
            linewidth=2.5, label=f'Training Loss (Smoothed, window={SMOOTH_WINDOW})')

# 绘制验证损失
if eval_loss_history:
    eval_steps = [entry['step'] for entry in eval_loss_history]
    eval_losses = [entry['eval_loss'] for entry in eval_loss_history]
    ax.plot(eval_steps, eval_losses, color=EVAL_COLOR, linewidth=2.5, 
            marker='o', markersize=7, label='Validation Loss')
    
    # 标记最优点
    if best_eval:
        ax.axvline(x=best_step, color=BEST_COLOR, linestyle='--', 
                   linewidth=2, alpha=0.7, label=f'Best Model (Step {best_step})')
        ax.scatter([best_step], [best_val_loss], color=BEST_COLOR, 
                   s=200, zorder=5, marker='*', edgecolors='black', linewidths=1.5)

ax.set_xlabel('Training Steps', fontsize=14, fontweight='bold')
ax.set_ylabel('Loss', fontsize=14, fontweight='bold')
ax.set_title('Training and Validation Loss Curve', 
             fontsize=16, fontweight='bold', pad=20)
ax.legend(loc='best', fontsize=12, framealpha=0.9)
ax.grid(True, alpha=GRID_ALPHA, linestyle='--')

plot_file_single = os.path.join(OUTPUT_DIR, "loss_curve_single_axis.png")
plt.tight_layout()
plt.savefig(plot_file_single, dpi=DPI, bbox_inches='tight')
print(f"✓ 单Y轴损失曲线已保存: {plot_file_single}")
plt.close()

# ========== 绘图2: 双Y轴版本（带平滑） ==========
print("正在绘制双Y轴损失曲线（训练损失已平滑）...")

fig, ax1 = plt.subplots(figsize=FIGURE_SIZE)

ax1.set_xlabel('Training Steps', fontsize=14, fontweight='bold')
ax1.set_ylabel('Training Loss', fontsize=14, fontweight='bold', color=TRAIN_COLOR)

if train_loss_history:
    # 原始训练损失（淡色）
    ax1.plot(train_steps, train_losses, color=TRAIN_COLOR, alpha=0.15, 
             linewidth=1, label='Training Loss (Raw)')
    # 平滑后的训练损失
    ax1.plot(train_steps, train_losses_smooth, color=TRAIN_COLOR, alpha=0.9, 
             linewidth=2.5, label=f'Training Loss (Smoothed)')
ax1.tick_params(axis='y', labelcolor=TRAIN_COLOR, labelsize=11)
ax1.grid(True, alpha=GRID_ALPHA, linestyle='--')

ax2 = ax1.twinx()
ax2.set_ylabel('Validation Loss', fontsize=14, fontweight='bold', color=EVAL_COLOR)

if eval_loss_history:
    ax2.plot(eval_steps, eval_losses, color=EVAL_COLOR, linewidth=2.5, 
             marker='o', markersize=7, label='Validation Loss')
    
    if best_eval:
        ax2.axvline(x=best_step, color=BEST_COLOR, linestyle='--', 
                    linewidth=2, alpha=0.7)
        ax2.scatter([best_step], [best_val_loss], color=BEST_COLOR, 
                    s=200, zorder=5, marker='*', edgecolors='black', linewidths=1.5)
        
        # 添加最优步数标注
        ax2.text(best_step, best_val_loss * 0.95, 
                f'Best Model\nStep: {best_step}\nVal Loss: {best_val_loss:.4f}',
                fontsize=10, ha='center', va='top',
                bbox=dict(boxstyle='round,pad=0.6', facecolor='white', 
                         edgecolor=BEST_COLOR, alpha=0.9, linewidth=2))

ax2.tick_params(axis='y', labelcolor=EVAL_COLOR, labelsize=11)

# 设置x轴刻度，显示关键步数
if train_loss_history:
    max_step = train_steps[-1]
    # 设置主要刻度（每1000步）
    major_ticks = np.arange(0, max_step + 1000, 1000)
    ax1.set_xticks(major_ticks)
    ax1.tick_params(axis='x', labelsize=10, rotation=45)

plt.title('Training and Validation Loss Curve (Dual Y-Axis)', 
          fontsize=16, fontweight='bold', pad=20)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right', 
           fontsize=12, framealpha=0.9)

plot_file_dual = os.path.join(OUTPUT_DIR, "loss_curve_dual_axis.png")
plt.tight_layout()
plt.savefig(plot_file_dual, dpi=DPI, bbox_inches='tight')
print(f"✓ 双Y轴损失曲线已保存: {plot_file_dual}")
plt.close()

# ========== 绘图3: 高分辨率论文版本（带平滑） ==========
print("正在绘制论文级高分辨率曲线（训练损失已平滑）...")

fig, ax = plt.subplots(figsize=(12, 8))

if train_loss_history:
    # 原始训练损失（淡色）
    ax.plot(train_steps, train_losses, color=TRAIN_COLOR, alpha=0.2, 
            linewidth=1, label='Training Loss (Raw)')
    # 平滑后的训练损失
    ax.plot(train_steps, train_losses_smooth, color=TRAIN_COLOR, alpha=0.9, 
            linewidth=2.5, label=f'Training Loss (Smoothed)')

if eval_loss_history:
    ax.plot(eval_steps, eval_losses, color=EVAL_COLOR, linewidth=3, 
            marker='o', markersize=8, label='Validation Loss')
    
    if best_eval:
        ax.axvline(x=best_step, color=BEST_COLOR, linestyle='--', 
                   linewidth=2.5, alpha=0.7)
        ax.scatter([best_step], [best_val_loss], color=BEST_COLOR, 
                   s=300, zorder=5, marker='*', edgecolors='black', linewidths=2)
        ax.text(best_step, best_val_loss * 1.02, 
                f'Best: {best_val_loss:.4f}\n(Step {best_step})',
                fontsize=11, ha='center', va='bottom',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                         edgecolor=BEST_COLOR, alpha=0.8))

ax.set_xlabel('Training Steps', fontsize=16, fontweight='bold')
ax.set_ylabel('Loss', fontsize=16, fontweight='bold')
ax.set_title('Training and Validation Loss Curve', 
             fontsize=18, fontweight='bold', pad=20)
ax.legend(loc='best', fontsize=14, framealpha=0.95, edgecolor='gray')
ax.grid(True, alpha=GRID_ALPHA, linestyle='--', linewidth=1)
ax.tick_params(labelsize=12)

plot_file_paper = os.path.join(OUTPUT_DIR, "loss_curve_paper_quality.png")
plt.tight_layout()
plt.savefig(plot_file_paper, dpi=600, bbox_inches='tight')
print(f"✓ 论文级损失曲线已保存: {plot_file_paper}")
plt.close()

# ========== 绘图4: 带详细标注的验证分析图（带平滑） ==========
if train_loss_history and eval_loss_history and best_eval:
    print("正在绘制详细验证分析图（训练损失已平滑）...")
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # 原始训练损失（淡色）
    ax.plot(train_steps, train_losses, color=TRAIN_COLOR, alpha=0.2, 
            linewidth=1, label='Training Loss (Raw)')
    # 平滑后的训练损失
    ax.plot(train_steps, train_losses_smooth, color=TRAIN_COLOR, alpha=0.9, 
            linewidth=2.5, label='Training Loss (Smoothed)')
    
    ax.plot(eval_steps, eval_losses, color=EVAL_COLOR, linewidth=2.5, 
            marker='o', markersize=8, label='Validation Loss')
    
    ax.axvline(x=best_step, color=BEST_COLOR, linestyle='--', 
               linewidth=2.5, alpha=0.7, label=f'Best Model Position (Step {best_step})')
    
    ax.scatter([best_step], [best_val_loss], color=EVAL_COLOR, 
               s=300, zorder=5, marker='*', edgecolors='black', linewidths=2)
    
    if train_loss_at_best:
        ax.scatter([best_step], [train_loss_at_best], color=TRAIN_COLOR, 
                   s=300, zorder=5, marker='*', edgecolors='black', linewidths=2)
        
        ax.text(best_step + 50, best_val_loss, 
                f'Val Loss: {best_val_loss:.4f}',
                fontsize=11, ha='left', va='center',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                         edgecolor=EVAL_COLOR, alpha=0.9))
        
        ax.text(best_step + 50, train_loss_at_best, 
                f'Train Loss: {train_loss_at_best:.4f}',
                fontsize=11, ha='left', va='center',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                         edgecolor=TRAIN_COLOR, alpha=0.9))
    
    ax.set_xlabel('Training Steps', fontsize=14, fontweight='bold')
    ax.set_ylabel('Loss', fontsize=14, fontweight='bold')
    ax.set_title('Training Progress Analysis - Best Model Selection', 
                 fontsize=16, fontweight='bold', pad=20)
    ax.legend(loc='upper right', fontsize=12, framealpha=0.9)
    ax.grid(True, alpha=GRID_ALPHA, linestyle='--')
    
    plot_file_analysis = os.path.join(OUTPUT_DIR, "loss_curve_analysis.png")
    plt.tight_layout()
    plt.savefig(plot_file_analysis, dpi=DPI, bbox_inches='tight')
    print(f"✓ 验证分析图已保存: {plot_file_analysis}")
    plt.close()

# ========== 打印总结信息 ==========
print("\n" + "="*70)
print("✓ 所有图表绘制完成！")
print("="*70)
print(f"\n生成的图表文件：")
print(f"  1. {plot_file_single}")
print(f"  2. {plot_file_dual}")
print(f"  3. {plot_file_paper}")
if train_loss_history and eval_loss_history and best_eval:
    print(f"  4. {plot_file_analysis}")

# 打印训练统计信息
print("\n" + "="*70)
print("📊 训练统计信息")
print("="*70)
if train_loss_history:
    train_min = min(train_losses)
    train_max = max(train_losses)
    train_final = train_losses[-1]
    print(f"\n训练损失:")
    print(f"  最小值: {train_min:.4f}")
    print(f"  最大值: {train_max:.4f}")
    print(f"  最终值: {train_final:.4f}")

if eval_loss_history:
    eval_min = min(eval_losses)
    eval_max = max(eval_losses)
    eval_final = eval_losses[-1]
    print(f"\n验证损失:")
    print(f"  最小值: {eval_min:.4f}")
    print(f"  最大值: {eval_max:.4f}")
    print(f"  最终值: {eval_final:.4f}")

if best_eval and train_loss_at_best:
    print(f"\n最优模型 (Step {best_step}):")
    print(f"  验证损失: {best_val_loss:.4f}")
    print(f"  训练损失: {train_loss_at_best:.4f}")
    print(f"  差距: {abs(train_loss_at_best - best_val_loss):.4f}")
    if train_loss_at_best < best_val_loss:
        print(f"  状态: ✓ 正常 (训练损失 < 验证损失)")
    else:
        print(f"  状态: ⚠️ 异常 (训练损失 > 验证损失)")

print("\n" + "="*70)
