#!/usr/bin/env python3
"""
Visualize Rosetta ETL Container Relationships
Based on Notion documentation about MongoDB collections and process structure
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import networkx as nx
import numpy as np


def create_container_visualization():
    """Create a comprehensive visualization of Rosetta's container structure"""
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 12))
    fig.suptitle('Rosetta ETL Container Architecture', fontsize=16, fontweight='bold')
    
    # LEFT PANEL: MongoDB Collections Hierarchy
    ax1.set_title('MongoDB Collections Container Structure', fontsize=14)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 15)
    ax1.axis('off')
    
    # Top level containers
    workspaces_box = FancyBboxPatch((0.5, 13), 3, 1.2, 
                                    boxstyle="round,pad=0.1",
                                    facecolor='#4A90E2', edgecolor='black', linewidth=2)
    ax1.add_patch(workspaces_box)
    ax1.text(2, 13.6, 'WORKSPACES', fontsize=11, fontweight='bold', color='white', ha='center')
    ax1.text(2, 13.2, '(Container)', fontsize=8, color='white', ha='center')
    
    companies_box = FancyBboxPatch((5, 13), 3, 1.2,
                                   boxstyle="round,pad=0.1", 
                                   facecolor='#7B68EE', edgecolor='black', linewidth=2)
    ax1.add_patch(companies_box)
    ax1.text(6.5, 13.6, 'COMPANIES', fontsize=11, fontweight='bold', color='white', ha='center')
    ax1.text(6.5, 13.2, '(Owner)', fontsize=8, color='white', ha='center')
    
    # Process container
    dataprocess_box = FancyBboxPatch((2.5, 10.5), 4, 1.5,
                                     boxstyle="round,pad=0.1",
                                     facecolor='#2ECC71', edgecolor='black', linewidth=2)
    ax1.add_patch(dataprocess_box)
    ax1.text(4.5, 11.4, 'DATAPROCESSES', fontsize=12, fontweight='bold', color='white', ha='center')
    ax1.text(4.5, 10.9, 'Contains: diagram (nodes)', fontsize=8, color='white', ha='center')
    
    # Component types (referenced in nodes)
    components = [
        ('LoadComponent', 'datafunctions', 0.5, 8),
        ('GenerationComponent', 'datafunctions', 2.5, 8),
        ('TransformationComponent', 'transformations', 4.5, 8),
        ('FilterComponent', 'filters', 6.5, 8),
        ('SortComponent', 'sorts', 8.5, 8),
        ('ClusteringComponent', 'clusterings', 0.5, 6),
        ('JoinComponent', 'joins', 2.5, 6),
        ('SplitComponent', 'splits', 4.5, 6)
    ]
    
    for comp_name, collection, x, y in components:
        box = FancyBboxPatch((x-0.4, y), 1.8, 0.9,
                             boxstyle="round,pad=0.05",
                             facecolor='#F39C12', edgecolor='black')
        ax1.add_patch(box)
        ax1.text(x+0.5, y+0.6, comp_name.replace('Component', ''), fontsize=8, ha='center')
        ax1.text(x+0.5, y+0.3, f'→ {collection}', fontsize=7, ha='center', style='italic')
    
    # Data structures container
    structures_box = FancyBboxPatch((0.5, 3.5), 3, 1.2,
                                   boxstyle="round,pad=0.1",
                                   facecolor='#E74C3C', edgecolor='black', linewidth=2)
    ax1.add_patch(structures_box)
    ax1.text(2, 4.1, 'STRUCTURES', fontsize=11, fontweight='bold', color='white', ha='center')
    ax1.text(2, 3.7, '(Field definitions)', fontsize=8, color='white', ha='center')
    
    # Execution containers
    exec_containers = [
        ('PLANIFICATIONS', 5, 3.5),
        ('PROCESSEXECS', 5, 2),
        ('PROCESSNODEEXECS', 5, 0.5)
    ]
    
    for name, x, y in exec_containers:
        box = FancyBboxPatch((x, y), 3, 1,
                             boxstyle="round,pad=0.1",
                             facecolor='#9B59B6', edgecolor='black', linewidth=2)
        ax1.add_patch(box)
        ax1.text(x+1.5, y+0.5, name, fontsize=9, fontweight='bold', color='white', ha='center')
    
    # Draw relationships
    # Workspace -> DataProcess
    ax1.arrow(2, 12.8, 2, -1, head_width=0.15, head_length=0.1, fc='black', ec='black')
    ax1.text(3.2, 12, 'contains', fontsize=8, rotation=-30)
    
    # Company -> DataProcess
    ax1.arrow(6.2, 12.8, -1.2, -1, head_width=0.15, head_length=0.1, fc='black', ec='black')
    ax1.text(5.3, 12, 'owns', fontsize=8, rotation=30)
    
    # DataProcess -> Components
    ax1.arrow(4.5, 10.3, 0, -1.5, head_width=0.15, head_length=0.1, fc='black', ec='black')
    ax1.text(4.7, 9.5, 'references', fontsize=8)
    
    # Components -> Structures
    ax1.arrow(2, 7.8, 0, -3, head_width=0.15, head_length=0.1, fc='black', ec='black')
    ax1.text(2.2, 5.5, 'use', fontsize=8)
    
    # Legend
    ax1.text(0.5, 14.5, 'Container Hierarchy:', fontsize=10, fontweight='bold')
    ax1.text(0.5, 14.2, '• Top level: Workspaces & Companies', fontsize=8)
    ax1.text(0.5, 13.9, '• Process level: DataProcesses', fontsize=8)
    ax1.text(0.5, 13.6, '• Component level: Various collections', fontsize=8)
    ax1.text(0.5, 13.3, '• Execution level: Process tracking', fontsize=8)
    
    # RIGHT PANEL: Process Flow Structure
    ax2.set_title('Process Node Connection Structure', fontsize=14)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis('off')
    
    # Create process flow diagram
    G = nx.DiGraph()
    
    # Node positions
    pos = {
        'LoadComponent': (2, 8),
        'Transform1': (1, 6),
        'Transform2': (3, 6),
        'Filter': (1, 4),
        'Sort': (3, 4),
        'Join': (2, 2),
        'Output': (2, 0.5)
    }
    
    # Add nodes
    node_colors = {
        'LoadComponent': '#2ECC71',
        'Transform1': '#F39C12',
        'Transform2': '#F39C12',
        'Filter': '#E74C3C',
        'Sort': '#3498DB',
        'Join': '#9B59B6',
        'Output': '#34495E'
    }
    
    for node, (x, y) in pos.items():
        if 'Transform' in node:
            label = 'Transformation'
        else:
            label = node
        box = FancyBboxPatch((x-0.6, y-0.3), 1.2, 0.6,
                             boxstyle="round,pad=0.05",
                             facecolor=node_colors[node], edgecolor='black', linewidth=2)
        ax2.add_patch(box)
        ax2.text(x, y, label, fontsize=9, ha='center', va='center', color='white', fontweight='bold')
    
    # Add connections
    connections = [
        ('LoadComponent', 'Transform1'),
        ('LoadComponent', 'Transform2'),
        ('Transform1', 'Filter'),
        ('Transform2', 'Sort'),
        ('Filter', 'Join'),
        ('Sort', 'Join'),
        ('Join', 'Output')
    ]
    
    for start, end in connections:
        x1, y1 = pos[start]
        x2, y2 = pos[end]
        arrow = FancyArrowPatch((x1, y1-0.3), (x2, y2+0.3),
                               connectionstyle="arc3,rad=0.1",
                               arrowstyle='->', mutation_scale=20,
                               linewidth=2, color='black')
        ax2.add_patch(arrow)
    
    # Add node structure details
    ax2.text(5, 9, 'Node Structure in MongoDB:', fontsize=11, fontweight='bold')
    ax2.text(5, 8.5, '• id: Node identifier', fontsize=9)
    ax2.text(5, 8.2, '• name: Component type', fontsize=9)
    ax2.text(5, 7.9, '• data: Reference to collection', fontsize=9)
    ax2.text(5, 7.6, '• inputs: Previous nodes', fontsize=9)
    ax2.text(5, 7.3, '• outputs: Next nodes', fontsize=9)
    ax2.text(5, 7.0, '• position: x, y coordinates', fontsize=9)
    
    # Connection flow
    ax2.text(5, 6, 'Connection Flow:', fontsize=11, fontweight='bold')
    ax2.text(5, 5.5, '1. Start from LoadComponent', fontsize=9)
    ax2.text(5, 5.2, '   (inputs = empty)', fontsize=8, style='italic')
    ax2.text(5, 4.9, '2. Follow outputs.connections', fontsize=9)
    ax2.text(5, 4.6, '   to find next nodes', fontsize=8, style='italic')
    ax2.text(5, 4.3, '3. Each node references', fontsize=9)
    ax2.text(5, 4.0, '   its collection by data.id', fontsize=8, style='italic')
    
    # Data lookup
    ax2.text(5, 3, 'Data Lookup:', fontsize=11, fontweight='bold')
    ax2.text(5, 2.5, '• LoadComponent → datafunctions', fontsize=8)
    ax2.text(5, 2.2, '• TransformationComponent → transformations', fontsize=8)
    ax2.text(5, 1.9, '• FilterComponent → filters', fontsize=8)
    ax2.text(5, 1.6, '• SortComponent → sorts', fontsize=8)
    ax2.text(5, 1.3, '• JoinComponent → joins', fontsize=8)
    ax2.text(5, 1.0, '• ClusteringComponent → clusterings', fontsize=8)
    
    plt.tight_layout()
    return fig


def create_detailed_container_diagram():
    """Create a detailed diagram showing specific container relationships"""
    
    fig, ax = plt.subplots(figsize=(14, 10))
    fig.suptitle('Rosetta ETL Detailed Container Relationships', fontsize=16, fontweight='bold')
    
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Central DataProcess container
    central_box = FancyBboxPatch((5, 4), 4, 2,
                                 boxstyle="round,pad=0.1",
                                 facecolor='#2ECC71', edgecolor='black', linewidth=3)
    ax.add_patch(central_box)
    ax.text(7, 5.3, 'DATAPROCESS', fontsize=14, fontweight='bold', color='white', ha='center')
    ax.text(7, 4.7, 'diagram.nodes[]', fontsize=10, color='white', ha='center')
    ax.text(7, 4.3, 'Contains process flow', fontsize=8, color='white', ha='center', style='italic')
    
    # Surrounding containers
    containers = [
        # Top row
        ('WORKSPACE', 2, 8, '#4A90E2', 'workSpace'),
        ('COMPANY', 7, 8, '#7B68EE', 'owner'),
        ('USERS', 12, 8, '#95A5A6', 'permissions'),
        
        # Middle row
        ('DATAFUNCTIONS', 1, 5, '#F39C12', 'data.id'),
        ('TRANSFORMATIONS', 11, 5, '#E67E22', 'data.id'),
        
        # Bottom row
        ('STRUCTURES', 1, 2, '#E74C3C', 'structure'),
        ('FILTERS', 4, 2, '#C0392B', 'data.id'),
        ('SORTS', 7, 2, '#3498DB', 'data.id'),
        ('JOINS', 10, 2, '#9B59B6', 'data.id'),
        ('SPLITS', 13, 2, '#8E44AD', 'data.id'),
        
        # Execution row
        ('PROCESSEXECS', 4, 0.5, '#34495E', 'execution'),
        ('PROCESSNODEEXECS', 10, 0.5, '#2C3E50', 'node exec')
    ]
    
    for name, x, y, color, relation in containers:
        width = 2.5 if 'EXEC' in name else 2
        box = FancyBboxPatch((x-width/2, y-0.4), width, 0.8,
                             boxstyle="round,pad=0.05",
                             facecolor=color, edgecolor='black', linewidth=2)
        ax.add_patch(box)
        ax.text(x, y, name, fontsize=9, fontweight='bold', color='white', ha='center')
        
        # Draw relationship arrow to central DataProcess
        if y > 6:  # Top row
            arrow = FancyArrowPatch((x, y-0.4), (7, 6.1),
                                   connectionstyle="arc3,rad=0.2",
                                   arrowstyle='->', mutation_scale=15,
                                   linewidth=1.5, color='gray', alpha=0.7)
        elif y > 3 and y < 7:  # Middle row
            if x < 7:
                arrow = FancyArrowPatch((x+1, y), (5, 5),
                                       connectionstyle="arc3,rad=0.1",
                                       arrowstyle='->', mutation_scale=15,
                                       linewidth=1.5, color='gray', alpha=0.7)
            else:
                arrow = FancyArrowPatch((x-1, y), (9, 5),
                                       connectionstyle="arc3,rad=-0.1",
                                       arrowstyle='->', mutation_scale=15,
                                       linewidth=1.5, color='gray', alpha=0.7)
        elif y > 1:  # Bottom row
            arrow = FancyArrowPatch((x, y+0.4), (7, 3.9),
                                   connectionstyle="arc3,rad=-0.2",
                                   arrowstyle='->', mutation_scale=15,
                                   linewidth=1.5, color='gray', alpha=0.7)
        else:  # Execution row
            arrow = FancyArrowPatch((x, y+0.4), (7, 3.8),
                                   connectionstyle="arc3,rad=0.3",
                                   arrowstyle='<-', mutation_scale=15,
                                   linewidth=1.5, color='red', alpha=0.7)
        
        ax.add_patch(arrow)
        
        # Add relation label
        if relation:
            if y > 6:
                ax.text(x, y-0.7, f'[{relation}]', fontsize=7, ha='center', style='italic')
            elif y < 1:
                ax.text(x, y+0.7, f'[{relation}]', fontsize=7, ha='center', style='italic', color='red')
            else:
                ax.text(x, y-0.6, f'[{relation}]', fontsize=7, ha='center', style='italic')
    
    # Add legend
    ax.text(0.5, 9.5, 'Container Types:', fontsize=10, fontweight='bold')
    ax.text(0.5, 9.2, '• Blue: Organizational containers', fontsize=8)
    ax.text(0.5, 8.9, '• Orange: Component containers', fontsize=8)
    ax.text(0.5, 8.6, '• Red: Structure containers', fontsize=8)
    ax.text(0.5, 8.3, '• Purple: Operation containers', fontsize=8)
    ax.text(0.5, 8.0, '• Gray: Execution containers', fontsize=8)
    
    ax.text(0.5, 7.5, 'Arrows:', fontsize=10, fontweight='bold')
    ax.text(0.5, 7.2, '• Gray → : References', fontsize=8)
    ax.text(0.5, 6.9, '• Red ← : Execution records', fontsize=8)
    
    plt.tight_layout()
    return fig


def main():
    """Generate container visualizations"""
    print("📊 Generating Rosetta ETL Container Visualizations...")
    
    # Create main visualization
    fig1 = create_container_visualization()
    fig1.savefig('rosetta_containers_overview.png', dpi=150, bbox_inches='tight')
    print("✅ Saved: rosetta_containers_overview.png")
    
    # Create detailed diagram
    fig2 = create_detailed_container_diagram()
    fig2.savefig('rosetta_containers_detailed.png', dpi=150, bbox_inches='tight')
    print("✅ Saved: rosetta_containers_detailed.png")
    
    plt.show()
    print("\n📈 Visualizations complete!")


if __name__ == "__main__":
    main()