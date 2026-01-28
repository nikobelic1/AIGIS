#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生成LangGraph系统架构可视化图
需要安装: pip install graphviz
"""

try:
    from graphviz import Digraph
    GRAPHVIZ_AVAILABLE = True
except ImportError:
    GRAPHVIZ_AVAILABLE = False
    print("⚠️ graphviz未安装，请运行: pip install graphviz")
    print("⚠️ 并安装系统依赖: sudo apt-get install graphviz (Linux) 或 brew install graphviz (Mac)")


def create_architecture_diagram():
    """创建系统架构图"""
    if not GRAPHVIZ_AVAILABLE:
        return
    
    # 创建有向图
    dot = Digraph(comment='LangGraph Multi-Agent System Architecture')
    dot.attr(rankdir='TB', size='12,10')
    dot.attr('node', shape='box', style='rounded,filled', fontname='Arial')
    
    # 用户输入
    dot.node('user', '用户输入\nGIS任务描述', fillcolor='lightblue')
    
    # Supervisor
    dot.node('supervisor', 'Supervisor\n监管者智能体\n(协调和路由)', fillcolor='gold', shape='box')
    
    # 工具层
    with dot.subgraph(name='cluster_tools') as c:
        c.attr(label='工具层 (Tools)', style='dashed', color='gray')
        c.node('tool1', 'RAG工具1\nrag_retrieve_task_examples', fillcolor='lightgreen')
        c.node('tool2', 'RAG工具2\nrag_retrieve_tool_examples', fillcolor='lightgreen')
    
    # Agent 1
    with dot.subgraph(name='cluster_agent1') as c:
        c.attr(label='智能体1: 一级任务分解', style='filled', color='lightgray')
        c.node('agent1_main', '一级分解器\n(Decomposer)', fillcolor='lightyellow')
        c.node('agent1_eval', 'Evaluator\n评估准确性和完整性', fillcolor='lightyellow')
        c.node('agent1_opt', 'Optimizer\n优化低质量结果', fillcolor='lightyellow')
        
        c.edge('agent1_main', 'agent1_eval')
        c.edge('agent1_eval', 'agent1_opt', label='score < 0.65')
        c.edge('agent1_opt', 'agent1_main', label='优化后重评估', style='dashed')
    
    # Agent 2
    dot.node('agent2', '智能体2\n细粒度评估器\n(判断是否需要二级分解)', fillcolor='lightcyan')
    
    # Agent 3
    with dot.subgraph(name='cluster_agent3') as c:
        c.attr(label='智能体3: 二级任务分解', style='filled', color='lightgray')
        c.node('agent3_main', '二级分解器\n(Decomposer)', fillcolor='lavender')
        c.node('agent3_eval', 'Evaluator\n评估质量', fillcolor='lavender')
        c.node('agent3_opt', 'Optimizer\n优化结果', fillcolor='lavender')
        
        c.edge('agent3_main', 'agent3_eval')
        c.edge('agent3_eval', 'agent3_opt', label='score < 0.6')
        c.edge('agent3_opt', 'agent3_main', label='优化后重评估', style='dashed')
    
    # Finalize
    dot.node('finalize', '结果整合\n生成最终输出', fillcolor='lightcoral')
    
    # Output
    dot.node('output', '输出结果\nJSON格式', fillcolor='lightblue')
    
    # 主流程边
    dot.edge('user', 'supervisor', label='输入任务')
    dot.edge('supervisor', 'agent1_main', label='开始分解')
    
    # Agent1 调用工具
    dot.edge('agent1_main', 'tool1', label='检索示例', style='dotted', color='green')
    dot.edge('tool1', 'agent1_main', style='dotted', color='green')
    
    # Agent1 -> Agent2
    dot.edge('agent1_opt', 'agent2', label='一级分解完成')
    
    # Agent2 路由决策
    dot.edge('agent2', 'agent3_main', label='需要二级分解', color='red')
    dot.edge('agent2', 'finalize', label='无需二级分解', color='blue')
    
    # Agent3 调用工具
    dot.edge('agent3_main', 'tool1', label='检索示例', style='dotted', color='green')
    dot.edge('tool1', 'agent3_main', style='dotted', color='green')
    
    # Agent3 -> Finalize
    dot.edge('agent3_opt', 'finalize', label='二级分解完成')
    
    # Finalize -> Output
    dot.edge('finalize', 'output', label='输出')
    
    # 保存
    dot.render('langgraph_architecture', format='png', cleanup=True)
    dot.render('langgraph_architecture', format='pdf', cleanup=True)
    
    print("✅ 架构图已生成:")
    print("   - langgraph_architecture.png")
    print("   - langgraph_architecture.pdf")


def create_workflow_diagram():
    """创建工作流程图"""
    if not GRAPHVIZ_AVAILABLE:
        return
    
    dot = Digraph(comment='LangGraph Workflow')
    dot.attr(rankdir='TB')
    dot.attr('node', shape='box', style='filled')
    
    # 定义节点
    dot.node('start', 'START', shape='ellipse', fillcolor='lightgreen')
    dot.node('init', '初始化状态\nAgentState', fillcolor='lightblue')
    
    dot.node('super1', 'Supervisor\n路由决策', fillcolor='gold')
    
    dot.node('level1', 'Level1 Decomposer\n一级分解', fillcolor='lightyellow')
    dot.node('eval', 'Granularity Evaluator\n细粒度评估', fillcolor='lightcyan')
    dot.node('level2', 'Level2 Decomposer\n二级分解', fillcolor='lavender')
    dot.node('final', 'Finalize\n整合结果', fillcolor='lightcoral')
    
    dot.node('end', 'END', shape='ellipse', fillcolor='lightcoral')
    
    # 定义边
    dot.edge('start', 'init')
    dot.edge('init', 'super1')
    dot.edge('super1', 'level1', label='step 1')
    dot.edge('level1', 'eval', label='step 2')
    
    # 条件分支
    dot.edge('eval', 'level2', label='需要二级分解')
    dot.edge('eval', 'final', label='无需二级分解')
    
    dot.edge('level2', 'final', label='step 3')
    dot.edge('final', 'end')
    
    # 保存
    dot.render('langgraph_workflow', format='png', cleanup=True)
    dot.render('langgraph_workflow', format='pdf', cleanup=True)
    
    print("✅ 工作流图已生成:")
    print("   - langgraph_workflow.png")
    print("   - langgraph_workflow.pdf")


def create_evaluator_optimizer_diagram():
    """创建Evaluator-Optimizer模式图"""
    if not GRAPHVIZ_AVAILABLE:
        return
    
    dot = Digraph(comment='Evaluator-Optimizer Pattern')
    dot.attr(rankdir='TB')
    dot.attr('node', shape='box', style='filled')
    
    # 节点
    dot.node('input', '输入任务', shape='parallelogram', fillcolor='lightblue')
    dot.node('rag', 'RAG工具\n检索示例', fillcolor='lightgreen')
    dot.node('gen', '模型生成\n初始分解', fillcolor='lightyellow')
    dot.node('parse', '解析JSON', fillcolor='lightyellow')
    dot.node('eval', 'Evaluator\n评估质量', fillcolor='lightcyan', shape='diamond')
    dot.node('check', '分数检查', fillcolor='gold', shape='diamond')
    dot.node('opt', 'Optimizer\n生成改进提示', fillcolor='lavender')
    dot.node('regen', '模型重新生成', fillcolor='lavender')
    dot.node('output', '输出结果', shape='parallelogram', fillcolor='lightcoral')
    
    # 边
    dot.edge('input', 'rag')
    dot.edge('rag', 'gen')
    dot.edge('gen', 'parse')
    dot.edge('parse', 'eval')
    dot.edge('eval', 'check', label='计算分数')
    
    dot.edge('check', 'output', label='score >= 0.65\n质量合格')
    dot.edge('check', 'opt', label='score < 0.65\n需要优化')
    
    dot.edge('opt', 'regen')
    dot.edge('regen', 'parse', label='重新解析')
    
    dot.node('iter', '迭代计数', fillcolor='orange')
    dot.edge('opt', 'iter', style='dotted')
    dot.edge('iter', 'output', label='达到最大迭代', style='dashed')
    
    # 保存
    dot.render('evaluator_optimizer_pattern', format='png', cleanup=True)
    dot.render('evaluator_optimizer_pattern', format='pdf', cleanup=True)
    
    print("✅ Evaluator-Optimizer模式图已生成:")
    print("   - evaluator_optimizer_pattern.png")
    print("   - evaluator_optimizer_pattern.pdf")


def main():
    """主函数"""
    print("=" * 80)
    print("🎨 生成LangGraph系统架构可视化图")
    print("=" * 80)
    
    if not GRAPHVIZ_AVAILABLE:
        print("\n❌ 无法生成图表，请安装graphviz")
        return 1
    
    print("\n正在生成图表...\n")
    
    # 生成架构图
    print("1. 生成系统架构图...")
    create_architecture_diagram()
    
    # 生成工作流图
    print("\n2. 生成工作流图...")
    create_workflow_diagram()
    
    # 生成Evaluator-Optimizer模式图
    print("\n3. 生成Evaluator-Optimizer模式图...")
    create_evaluator_optimizer_diagram()
    
    print("\n" + "=" * 80)
    print("🎉 所有图表生成完成！")
    print("=" * 80)
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
