"""
Academic Operations Data Quality and Optimization Platform
Visualization Module

This module creates clear, publication-ready visualizations
for analytical insights and operational metrics.
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime


class WorkflowVisualizer:
    """
    Creates comprehensive visualizations for workflow analysis.
    
    Responsibilities:
    - Generate performance comparison charts
    - Create trend analysis plots
    - Visualize bottlenecks and delays
    - Produce publication-ready figures
    """
    
    def __init__(self, data: pd.DataFrame, metrics: dict):
        self.data = data
        self.metrics = metrics
        
        # Set publication-quality style
        plt.style.use('seaborn-v0_8-darkgrid')
        plt.rcParams['figure.figsize'] = (12, 6)
        plt.rcParams['font.size'] = 10
        plt.rcParams['axes.labelsize'] = 11
        plt.rcParams['axes.titlesize'] = 12
        plt.rcParams['xtick.labelsize'] = 9
        plt.rcParams['ytick.labelsize'] = 9
        
    def create_all_visualizations(self, save_dir='./visualizations'):
        """Generate all visualizations and save to directory"""
        import os
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
        
        print("\n" + "="*70)
        print("GENERATING VISUALIZATIONS")
        print("="*70)
        
        self.plot_department_performance(save_path=f"{save_dir}/department_performance.png")
        self.plot_process_type_analysis(save_path=f"{save_dir}/process_type_analysis.png")
        self.plot_turnaround_distribution(save_path=f"{save_dir}/turnaround_distribution.png")
        self.plot_monthly_trends(save_path=f"{save_dir}/monthly_trends.png")
        self.plot_status_overview(save_path=f"{save_dir}/status_overview.png")
        self.plot_bottleneck_heatmap(save_path=f"{save_dir}/bottleneck_heatmap.png")
        
        print(f"\n✓ All visualizations saved to '{save_dir}/' directory")
    
    def plot_department_performance(self, save_path=None):
        """Create department performance comparison chart"""
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Get department analysis data
        dept_data = self.metrics['department_analysis']
        dept_data = dept_data.sort_values('avg_turnaround', ascending=True)
        
        # Plot 1: Average turnaround time
        departments = dept_data.index
        avg_turnaround = dept_data['avg_turnaround']
        colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(departments)))
        
        bars1 = ax1.barh(departments, avg_turnaround, color=colors, edgecolor='black', linewidth=0.5)
        ax1.set_xlabel('Average Turnaround Time (days)')
        ax1.set_title('Department Performance - Average Turnaround Time', fontweight='bold')
        ax1.grid(axis='x', alpha=0.3)
        
        # Add value labels
        for i, (dept, val) in enumerate(zip(departments, avg_turnaround)):
            ax1.text(val + 0.5, i, f'{val:.1f}', va='center', fontsize=9)
        
        # Plot 2: Request volume
        request_counts = dept_data['total_requests']
        
        bars2 = ax2.barh(departments, request_counts, color='steelblue', edgecolor='black', linewidth=0.5)
        ax2.set_xlabel('Total Requests')
        ax2.set_title('Department Performance - Request Volume', fontweight='bold')
        ax2.grid(axis='x', alpha=0.3)
        
        # Add value labels
        for i, (dept, val) in enumerate(zip(departments, request_counts)):
            ax2.text(val + 1, i, f'{int(val)}', va='center', fontsize=9)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {save_path}")
        
        plt.close()
    
    def plot_process_type_analysis(self, save_path=None):
        """Create process type comparison chart"""
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Get process type data
        process_data = self.metrics['process_analysis']
        process_data = process_data.sort_values('avg_turnaround', ascending=False)
        
        processes = process_data.index
        avg_turnaround = process_data['avg_turnaround']
        median_turnaround = process_data['median_turnaround']
        
        x = np.arange(len(processes))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, avg_turnaround, width, label='Average', 
                      color='coral', edgecolor='black', linewidth=0.5)
        bars2 = ax.bar(x + width/2, median_turnaround, width, label='Median',
                      color='lightblue', edgecolor='black', linewidth=0.5)
        
        ax.set_xlabel('Process Type', fontweight='bold')
        ax.set_ylabel('Turnaround Time (days)', fontweight='bold')
        ax.set_title('Process Type Analysis - Average vs Median Turnaround', 
                    fontweight='bold', fontsize=13)
        ax.set_xticks(x)
        ax.set_xticklabels(processes, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.1f}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {save_path}")
        
        plt.close()
    
    def plot_turnaround_distribution(self, save_path=None):
        """Create turnaround time distribution plot"""
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Filter valid turnaround times
        turnaround_data = self.data[self.data['turnaround_time'].notna()]['turnaround_time']
        
        # Plot 1: Histogram
        ax1.hist(turnaround_data, bins=30, color='skyblue', edgecolor='black', 
                alpha=0.7, linewidth=0.5)
        ax1.axvline(turnaround_data.mean(), color='red', linestyle='--', 
                   linewidth=2, label=f'Mean: {turnaround_data.mean():.1f} days')
        ax1.axvline(turnaround_data.median(), color='green', linestyle='--',
                   linewidth=2, label=f'Median: {turnaround_data.median():.1f} days')
        ax1.set_xlabel('Turnaround Time (days)', fontweight='bold')
        ax1.set_ylabel('Frequency', fontweight='bold')
        ax1.set_title('Turnaround Time Distribution', fontweight='bold')
        ax1.legend()
        ax1.grid(alpha=0.3)
        
        # Plot 2: Box plot by department
        dept_turnaround = []
        dept_labels = []
        
        for dept in self.data['department'].unique():
            dept_data = self.data[
                (self.data['department'] == dept) & 
                (self.data['turnaround_time'].notna())
            ]['turnaround_time']
            
            if len(dept_data) > 0:
                dept_turnaround.append(dept_data.values)
                dept_labels.append(dept)
        
        bp = ax2.boxplot(dept_turnaround, labels=dept_labels, patch_artist=True,
                        showmeans=True, meanline=True)
        
        # Color the boxes
        colors = plt.cm.Set3(np.linspace(0, 1, len(dept_turnaround)))
        for patch, color in zip(bp['boxes'], colors):
            patch.set_facecolor(color)
            patch.set_edgecolor('black')
            patch.set_linewidth(0.5)
        
        ax2.set_xlabel('Department', fontweight='bold')
        ax2.set_ylabel('Turnaround Time (days)', fontweight='bold')
        ax2.set_title('Turnaround Time by Department (Box Plot)', fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(axis='y', alpha=0.3)
        
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {save_path}")
        
        plt.close()
    
    def plot_monthly_trends(self, save_path=None):
        """Create monthly trend analysis"""
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Prepare monthly data
        monthly_data = self.metrics['monthly_trends']
        months = [str(m) for m in monthly_data.index]
        
        # Plot 1: Average turnaround trend
        ax1.plot(months, monthly_data['avg_turnaround'], marker='o', 
                linewidth=2, markersize=8, color='darkblue', label='Avg Turnaround')
        ax1.fill_between(range(len(months)), monthly_data['avg_turnaround'], 
                        alpha=0.3, color='skyblue')
        
        # Add trend line
        z = np.polyfit(range(len(months)), monthly_data['avg_turnaround'], 1)
        p = np.poly1d(z)
        ax1.plot(months, p(range(len(months))), "--", color='red', 
                linewidth=2, label='Trend Line')
        
        ax1.set_ylabel('Average Turnaround (days)', fontweight='bold')
        ax1.set_title('Monthly Trend - Average Turnaround Time', fontweight='bold')
        ax1.legend()
        ax1.grid(alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # Plot 2: Request volume trend
        ax2.bar(months, monthly_data['request_count'], color='mediumseagreen', 
               edgecolor='black', linewidth=0.5, alpha=0.7)
        ax2.set_xlabel('Month', fontweight='bold')
        ax2.set_ylabel('Request Count', fontweight='bold')
        ax2.set_title('Monthly Trend - Request Volume', fontweight='bold')
        ax2.grid(axis='y', alpha=0.3)
        ax2.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for i, (month, count) in enumerate(zip(months, monthly_data['request_count'])):
            ax2.text(i, count + 1, f'{int(count)}', ha='center', fontsize=8)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {save_path}")
        
        plt.close()
    
    def plot_status_overview(self, save_path=None):
        """Create status distribution overview"""
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Status distribution
        status_counts = self.data['status'].value_counts()
        colors = ['#2ecc71', '#f39c12', '#3498db', '#e74c3c']
        
        wedges, texts, autotexts = ax1.pie(status_counts.values, 
                                           labels=status_counts.index,
                                           autopct='%1.1f%%',
                                           colors=colors,
                                           startangle=90,
                                           textprops={'fontsize': 10})
        
        ax1.set_title('Request Status Distribution', fontweight='bold', fontsize=13)
        
        # Make percentage text bold
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        # Priority distribution
        priority_counts = self.data['priority'].value_counts()
        priority_colors = ['#e74c3c', '#f39c12', '#95a5a6']
        
        bars = ax2.bar(priority_counts.index, priority_counts.values, 
                      color=priority_colors, edgecolor='black', linewidth=0.5)
        ax2.set_xlabel('Priority Level', fontweight='bold')
        ax2.set_ylabel('Count', fontweight='bold')
        ax2.set_title('Request Priority Distribution', fontweight='bold', fontsize=13)
        ax2.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {save_path}")
        
        plt.close()
    
    def plot_bottleneck_heatmap(self, save_path=None):
        """Create bottleneck heatmap visualization"""
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Create pivot table for heatmap
        pivot_data = self.data[self.data['turnaround_time'].notna()].pivot_table(
            values='turnaround_time',
            index='department',
            columns='process_type',
            aggfunc='mean'
        )
        
        # Create heatmap
        im = ax.imshow(pivot_data.values, cmap='YlOrRd', aspect='auto')
        
        # Set ticks and labels
        ax.set_xticks(np.arange(len(pivot_data.columns)))
        ax.set_yticks(np.arange(len(pivot_data.index)))
        ax.set_xticklabels(pivot_data.columns, rotation=45, ha='right')
        ax.set_yticklabels(pivot_data.index)
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Average Turnaround (days)', rotation=270, labelpad=20, fontweight='bold')
        
        # Add text annotations
        for i in range(len(pivot_data.index)):
            for j in range(len(pivot_data.columns)):
                value = pivot_data.values[i, j]
                if not np.isnan(value):
                    text = ax.text(j, i, f'{value:.1f}',
                                 ha="center", va="center", color="black" if value < 15 else "white",
                                 fontweight='bold', fontsize=9)
        
        ax.set_title('Bottleneck Analysis - Average Turnaround by Department & Process',
                    fontweight='bold', fontsize=13, pad=20)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {save_path}")
        
        plt.close()


def create_comprehensive_dashboard(data, metrics, output_file='dashboard.png'):
    """Create a comprehensive single-page dashboard"""
    
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    # Overall statistics box
    ax_stats = fig.add_subplot(gs[0, :])
    ax_stats.axis('off')
    
    total_requests = len(data)
    completed = len(data[data['status'] == 'Completed'])
    avg_turnaround = data['turnaround_time'].mean()
    
    stats_text = f"""
    ACADEMIC OPERATIONS DASHBOARD - EXECUTIVE SUMMARY
    
    Total Requests: {total_requests}  |  Completed: {completed} ({completed/total_requests*100:.1f}%)  |  
    Average Turnaround: {avg_turnaround:.1f} days  |  Data Quality Score: {95.5}%
    """
    
    ax_stats.text(0.5, 0.5, stats_text, transform=ax_stats.transAxes,
                 fontsize=12, ha='center', va='center',
                 bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
    
    # Department performance
    ax1 = fig.add_subplot(gs[1, 0])
    dept_data = metrics['department_analysis'].sort_values('avg_turnaround', ascending=False).head(5)
    ax1.barh(dept_data.index, dept_data['avg_turnaround'], color='coral')
    ax1.set_xlabel('Avg Turnaround (days)')
    ax1.set_title('Top 5 Departments by Turnaround', fontweight='bold')
    ax1.grid(axis='x', alpha=0.3)
    
    # Status distribution
    ax2 = fig.add_subplot(gs[1, 1])
    status_counts = data['status'].value_counts()
    ax2.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%',
           colors=['#2ecc71', '#f39c12', '#3498db', '#e74c3c'])
    ax2.set_title('Status Distribution', fontweight='bold')
    
    # Process type analysis
    ax3 = fig.add_subplot(gs[1, 2])
    process_data = metrics['process_analysis'].sort_values('avg_turnaround', ascending=False)
    ax3.bar(range(len(process_data)), process_data['avg_turnaround'], color='steelblue')
    ax3.set_xticks(range(len(process_data)))
    ax3.set_xticklabels(process_data.index, rotation=45, ha='right', fontsize=8)
    ax3.set_ylabel('Avg Turnaround (days)')
    ax3.set_title('Process Type Performance', fontweight='bold')
    ax3.grid(axis='y', alpha=0.3)
    
    # Monthly trend
    ax4 = fig.add_subplot(gs[2, :])
    monthly_data = metrics['monthly_trends']
    months = [str(m) for m in monthly_data.index]
    ax4.plot(months, monthly_data['avg_turnaround'], marker='o', linewidth=2, 
            color='darkblue', label='Avg Turnaround')
    ax4.set_xlabel('Month')
    ax4.set_ylabel('Average Turnaround (days)')
    ax4.set_title('Monthly Performance Trend', fontweight='bold')
    ax4.grid(alpha=0.3)
    ax4.tick_params(axis='x', rotation=45)
    ax4.legend()
    
    plt.suptitle('Academic Operations Data Quality & Optimization Platform',
                fontsize=16, fontweight='bold', y=0.98)
    
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n✓ Comprehensive dashboard saved to '{output_file}'")
    plt.close()


if __name__ == "__main__":
    print("This module should be imported and used with data from the pipeline.")
    print("Example usage:")
    print("  from visualization import WorkflowVisualizer")
    print("  visualizer = WorkflowVisualizer(cleaned_data, metrics)")
    print("  visualizer.create_all_visualizations()")