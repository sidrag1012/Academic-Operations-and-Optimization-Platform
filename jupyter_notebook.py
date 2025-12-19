# Academic Operations Data Quality and Optimization Platform
# Complete Project Workflow - Jupyter Notebook

"""
This notebook demonstrates the complete end-to-end workflow of the
Academic Operations Data Quality and Optimization Platform.

Project Components:
1. Data Generation
2. Data Loading and Profiling
3. Data Validation
4. Data Cleaning
5. Process Analysis
6. Visualization
7. Insights and Recommendations
"""

# Cell 1: Import Required Libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

print("✓ All libraries imported successfully")
print(f"Pandas version: {pd.__version__}")
print(f"NumPy version: {np.__version__}")

# ============================================================================
# SECTION 1: DATA GENERATION
# ============================================================================

# Cell 2: Generate Synthetic Dataset
# from data_generation import AcademicDataGenerator # Removed

print("="*70)
print("STEP 1: GENERATING SYNTHETIC ACADEMIC OPERATIONS DATA")
print("="*70)

# Create generator instance
generator = AcademicDataGenerator(n_records=800)

# Generate dataset with quality issues
raw_data = generator.generate_dataset()

# Save to CSV
generator.save_dataset(raw_data, 'academic_operations_data.csv')

print(f"\n✓ Dataset generated: {len(raw_data)} records")
print(f"✓ Date range: {raw_data['submission_date'].min()} to {raw_data['submission_date'].max()}")

# Cell 3: Initial Data Exploration
print("\n" + "="*70)
print("INITIAL DATA EXPLORATION")
print("="*70)

print("\nFirst 10 records:")
display(raw_data.head(10))

print("\nDataset Shape:", raw_data.shape)
print("\nColumn Data Types:")
display(raw_data.dtypes)

print("\nBasic Statistics:")
display(raw_data.describe(include='all'))

print("\nMissing Values Summary:")
display(raw_data.isnull().sum())

# ============================================================================
# SECTION 2: DATA LOADING AND PROFILING
# ============================================================================

# Cell 4: Load Data Using WorkflowDataLoader
# from data_pipeline import WorkflowDataLoader # Removed

print("\n" + "="*70)
print("STEP 2: DATA LOADING AND PROFILING")
print("="*70)

# Initialize loader
loader = WorkflowDataLoader('academic_operations_data.csv')

# Load data
loaded_data = loader.load_data()

# Get data profile
profile = loader.get_data_profile()

print("\nData Profile:")
for key, value in profile.items():
    print(f"  {key}: {value}")

# ============================================================================
# SECTION 3: DATA VALIDATION
# ============================================================================

# Cell 5: Validate Data Quality
# from data_pipeline import DataValidator # Removed

print("\n" + "="*70)
print("STEP 3: DATA VALIDATION")
print("="*70)

# Initialize validator
validator = DataValidator(loaded_data)

# Run validation
validated_data, validation_report = validator.validate()

# Display validation results
print("\n\nValidation Report Summary:")
print(f"Total issues found: {validation_report['total_issues']}")
print(f"Requires cleaning: {validation_report['requires_cleaning']}")

# Cell 6: Visualize Data Quality Issues
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Plot 1: Missing values by column
missing_data = loaded_data.isnull().sum()
missing_data = missing_data[missing_data > 0]
axes[0, 0].bar(range(len(missing_data)), missing_data.values, color='coral')
axes[0, 0].set_xticks(range(len(missing_data)))
axes[0, 0].set_xticklabels(missing_data.index, rotation=45, ha='right')
axes[0, 0].set_ylabel('Count')
axes[0, 0].set_title('Missing Values by Column')
axes[0, 0].grid(axis='y', alpha=0.3)

# Plot 2: Status value distribution
status_counts = loaded_data['status'].value_counts()
axes[0, 1].bar(status_counts.index, status_counts.values, color='steelblue')
axes[0, 1].set_xlabel('Status')
axes[0, 1].set_ylabel('Count')
axes[0, 1].set_title('Status Distribution (Before Cleaning)')
axes[0, 1].tick_params(axis='x', rotation=45)
axes[0, 1].grid(axis='y', alpha=0.3)

# Plot 3: Turnaround time distribution (with negatives)
turnaround_valid = loaded_data[loaded_data['turnaround_time'].notna()]['turnaround_time']
axes[1, 0].hist(turnaround_valid, bins=30, color='lightgreen', edgecolor='black')
axes[1, 0].axvline(0, color='red', linestyle='--', linewidth=2, label='Zero Line')
axes[1, 0].set_xlabel('Turnaround Time (days)')
axes[1, 0].set_ylabel('Frequency')
axes[1, 0].set_title('Turnaround Time Distribution (Before Cleaning)')
axes[1, 0].legend()
axes[1, 0].grid(alpha=0.3)

# Plot 4: Data completeness score
completeness = validation_report['completeness']
categories = ['Complete', 'Missing']
values = [completeness['percentage'], 100 - completeness['percentage']]
colors = ['#2ecc71', '#e74c3c']
axes[1, 1].pie(values, labels=categories, autopct='%1.1f%%', colors=colors, startangle=90)
axes[1, 1].set_title(f"Data Completeness: {completeness['percentage']:.1f}%")

plt.tight_layout()
plt.savefig('data_quality_assessment.png', dpi=300, bbox_inches='tight')
print("\n✓ Data quality assessment visualization saved")
plt.show()

# ============================================================================
# SECTION 4: DATA CLEANING
# ============================================================================

# Cell 7: Clean the Data
# from data_pipeline import DataCleaner # Removed

print("\n" + "="*70)
print("STEP 4: DATA CLEANING")
print("="*70)

# Initialize cleaner
cleaner = DataCleaner(validated_data)

# Execute cleaning
cleaned_data = cleaner.clean_data()

# Get cleaning log
cleaning_log = cleaner.get_cleaning_log()

print("\n\nCleaning Operations Performed:")
for i, operation in enumerate(cleaning_log, 1):
    print(f"{i}. {operation}")

# Save cleaned data
cleaned_data.to_csv('academic_operations_cleaned.csv', index=False)
print("\n✓ Cleaned data saved to 'academic_operations_cleaned.csv'")

# Cell 8: Compare Before and After Cleaning
print("\n" + "="*70)
print("DATA QUALITY COMPARISON: BEFORE vs AFTER")
print("="*70)

comparison = pd.DataFrame({
    'Metric': [
        'Total Records',
        'Missing Completion Dates',
        'Invalid Turnaround Times',
        'Inconsistent Status Values',
        'Missing Priority Values',
        'Data Completeness %'
    ],
    'Before Cleaning': [
        len(loaded_data),
        loaded_data['completion_date'].isna().sum(),
        (loaded_data['turnaround_time'] < 0).sum(),
        len(loaded_data[~loaded_data['status'].isin(['Completed', 'Pending', 'In Progress', 'Rejected'])]),
        loaded_data['priority'].isna().sum(),
        f"{validation_report['completeness']['percentage']:.2f}"
    ],
    'After Cleaning': [
        len(cleaned_data),
        cleaned_data['completion_date'].isna().sum(),
        (cleaned_data['turnaround_time'] < 0).sum(),
        len(cleaned_data[~cleaned_data['status'].isin(['Completed', 'Pending', 'In Progress', 'Rejected'])]),
        cleaned_data['priority'].isna().sum(),
        f"{((cleaned_data.shape[0] * cleaned_data.shape[1] - cleaned_data.isnull().sum().sum()) / (cleaned_data.shape[0] * cleaned_data.shape[1]) * 100):.2f}"
    ]
})

display(comparison)

# ============================================================================
# SECTION 5: PROCESS ANALYSIS
# ============================================================================

# Cell 9: Analyze Workflow Processes
# from data_pipeline import ProcessAnalyzer # Removed

print("\n" + "="*70)
print("STEP 5: PROCESS ANALYSIS")
print("="*70)

# Initialize analyzer
analyzer = ProcessAnalyzer(cleaned_data)

# Run analysis
metrics = analyzer.analyze()

# Cell 10: Department Performance Deep Dive
print("\n" + "="*70)
print("DEPARTMENT PERFORMANCE ANALYSIS")
print("="*70)

dept_metrics = metrics['department_analysis']
print("\nComplete Department Statistics:")
display(dept_metrics)

print("\nKey Insights:")
slowest = dept_metrics['avg_turnaround'].idxmax()
fastest = dept_metrics['avg_turnaround'].idxmin()
most_requests = dept_metrics['total_requests'].idxmax()

print(f"• Slowest Department: {slowest} ({dept_metrics.loc[slowest, 'avg_turnaround']:.1f} days average)")
print(f"• Fastest Department: {fastest} ({dept_metrics.loc[fastest, 'avg_turnaround']:.1f} days average)")
print(f"• Highest Volume: {most_requests} ({int(dept_metrics.loc[most_requests, 'total_requests'])} requests)")

performance_gap = dept_metrics.loc[slowest, 'avg_turnaround'] - dept_metrics.loc[fastest, 'avg_turnaround']
print(f"• Performance Gap: {performance_gap:.1f} days between slowest and fastest")

# Cell 11: Process Type Analysis
print("\n" + "="*70)
print("PROCESS TYPE ANALYSIS")
print("="*70)

process_metrics = metrics['process_analysis']
print("\nProcess Performance Statistics:")
display(process_metrics)

print("\nKey Insights:")
slowest_process = process_metrics['avg_turnaround'].idxmax()
fastest_process = process_metrics['avg_turnaround'].idxmin()

print(f"• Slowest Process: {slowest_process} ({process_metrics.loc[slowest_process, 'avg_turnaround']:.1f} days)")
print(f"• Fastest Process: {fastest_process} ({process_metrics.loc[fastest_process, 'avg_turnaround']:.1f} days)")

# Cell 12: Bottleneck Identification
print("\n" + "="*70)
print("BOTTLENECK IDENTIFICATION")
print("="*70)

bottlenecks = metrics['bottlenecks']
threshold = metrics['delay_threshold']

print(f"\nDelay Threshold (75th percentile): {threshold:.1f} days")
print("\nTop Bottlenecks (Department-Process combinations with most delays):")
display(bottlenecks)

# ============================================================================
# SECTION 6: VISUALIZATION
# ============================================================================

# Cell 13: Create Comprehensive Visualizations
# from visualization import WorkflowVisualizer, create_comprehensive_dashboard # Removed

print("\n" + "="*70)
print("STEP 6: GENERATING VISUALIZATIONS")
print("="*70)

# Initialize visualizer
visualizer = WorkflowVisualizer(cleaned_data, metrics)

# Create all visualizations
visualizer.create_all_visualizations(save_dir='./visualizations')

# Create comprehensive dashboard
create_comprehensive_dashboard(cleaned_data, metrics, 'comprehensive_dashboard.png')

print("\n✓ All visualizations generated successfully")

# ============================================================================
# SECTION 7: INSIGHTS AND RECOMMENDATIONS
# ============================================================================

# Cell 14: Generate Executive Summary
# from data_pipeline import ReportGenerator # Removed

print("\n" + "="*70)
print("STEP 7: EXECUTIVE SUMMARY AND RECOMMENDATIONS")
print("="*70)

# Initialize report generator
reporter = ReportGenerator(cleaned_data, metrics)

# Generate summary report
s_report = reporter.generate_summary_report()

print(s_report)

# Save report to file
with open('executive_summary_report.txt', 'w') as f:
    f.write(s_report)

print("\n✓ Executive summary saved to 'executive_summary_report.txt'")

# Cell 15: Statistical Insights
print("\n" + "="*70)
print("STATISTICAL INSIGHTS")
print("="*70)

# Calculate key statistics
completed_requests = cleaned_data[cleaned_data['status'] == 'Completed']
avg_turnaround = completed_requests['turnaround_time'].mean()
median_turnaround = completed_requests['turnaround_time'].median()
std_turnaround = completed_requests['turnaround_time'].std()

percentile_25 = completed_requests['turnaround_time'].quantile(0.25)
percentile_75 = completed_requests['turnaround_time'].quantile(0.75)
percentile_90 = completed_requests['turnaround_time'].quantile(0.90)

print("\nTurnaround Time Statistics:")
print(f"  Mean: {avg_turnaround:.2f} days")
print(f"  Median: {median_turnaround:.2f} days")
print(f"  Std Dev: {std_turnaround:.2f} days")
print(f"  25th Percentile: {percentile_25:.2f} days")
print(f"  75th Percentile: {percentile_75:.2f} days")
print(f"  90th Percentile: {percentile_90:.2f} days")

# Completion rate analysis
total_requests = len(cleaned_data)
completed_count = len(completed_requests)
completion_rate = (completed_count / total_requests) * 100

print(f"\nCompletion Rate: {completion_rate:.2f}%")
print(f"  Completed: {completed_count} requests")
print(f"  Pending/In Progress: {total_requests - completed_count} requests")

# Cell 16: Actionable Recommendations
print("\n" + "="*70)
print("ACTIONABLE RECOMMENDATIONS")
print("="*70)

recommendations = []

# Recommendation 1: Department-specific
slowest_dept = dept_metrics['avg_turnaround'].idxmax()
slowest_avg = dept_metrics.loc[slowest_dept, 'avg_turnaround']
recommendations.append(
    f"1. PRIORITIZE {slowest_dept.upper()}\n"
    f"   • Current avg turnaround: {slowest_avg:.1f} days\n"
    f"   • Action: Conduct process audit and identify specific bottlenecks\n"
    f"   • Target: Reduce turnaround by 20% (to ~{slowest_avg * 0.8:.1f} days)"
)

# Recommendation 2: Process-specific
slowest_process = process_metrics['avg_turnaround'].idxmax()
process_avg = process_metrics.loc[slowest_process, 'avg_turnaround']
recommendations.append(
    f"\n2. OPTIMIZE {slowest_process.upper()} WORKFLOW\n"
    f"   • Current avg turnaround: {process_avg:.1f} days\n"
    f"   • Action: Implement parallel review stages where possible\n"
    f"   • Expected improvement: 15-25% reduction in processing time"
)

# Recommendation 3: Automation
high_volume_dept = dept_metrics['total_requests'].idxmax()
volume = int(dept_metrics.loc[high_volume_dept, 'total_requests'])
recommendations.append(
    f"\n3. IMPLEMENT AUTOMATION IN {high_volume_dept.upper()}\n"
    f"   • Request volume: {volume} requests\n"
    f"   • Action: Automate routine approvals and notifications\n"
    f"   • Expected benefit: 30% reduction in manual processing time"
)

# Recommendation 4: Monitoring
recommendations.append(
    f"\n4. ESTABLISH PROACTIVE MONITORING\n"
    f"   • Set alert threshold: {threshold:.0f} days (current 75th percentile)\n"
    f"   • Action: Implement daily dashboard review\n"
    f"   • Monitor: Requests exceeding threshold for immediate intervention"
)

# Recommendation 5: Resource allocation
recommendations.append(
    f"\n5. OPTIMIZE RESOURCE ALLOCATION\n"
    f"   • Focus: Departments with high volume and slow turnaround\n"
    f"   • Action: Redistribute workload or add temporary support\n"
    f"   • Review: Monthly performance metrics to adjust allocation"
)

for rec in recommendations:
    print(rec)

# Cell 17: Project Completion Summary
print("\n" + "="*70)
print("PROJECT COMPLETION SUMMARY")
print("="*70)

print("\n✓ All analysis completed successfully!")
print("\nGenerated Outputs:")
print("  1. academic_operations_data.csv - Raw dataset with quality issues")
print("  2. academic_operations_cleaned.csv - Cleaned and validated dataset")
print("  3. data_quality_assessment.png - Data quality visualization")
print("  4. ./visualizations/ - Directory with 6 analytical charts")
print("  5. comprehensive_dashboard.png - Executive dashboard")
print("  6. executive_summary_report.txt - Summary report")

print("\nKey Achievements:")
print(f"  • Processed {total_requests} operational records")
print(f"  • Identified and resolved {validation_report['total_issues']} data quality issues")
print(f"  • Analyzed {len(dept_metrics)} departments and {len(process_metrics)} process types")
print(f"  • Identified {len(bottlenecks)} critical bottlenecks")
print(f"  • Generated 5 actionable recommendations")

print("\nNext Steps:")
print("  1. Share dashboard and recommendations with department heads")
print("  2. Implement monitoring system for proactive alerts")
print("  3. Schedule monthly reviews using this analysis framework")
print("  4. Track improvement metrics after interventions")

print("\n" + "="*70)
print("Thank you for using the Academic Operations Platform!")
print("="*70)