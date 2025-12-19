"""
Academic Operations Data Quality and Optimization Platform
Core Pipeline Module - Object-Oriented Design

This module implements the complete data quality and analysis pipeline
using modular, object-oriented design principles.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')


class WorkflowDataLoader:
    """
    Responsible for loading and initial inspection of workflow data.
    
    Responsibilities:
    - Load data from CSV files
    - Perform initial data type conversions
    - Provide data profiling and summary statistics
    """
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.data = None
        self.load_summary = {}
        
    def load_data(self) -> pd.DataFrame:
        """Load data from CSV and perform initial type conversions"""
        try:
            self.data = pd.read_csv(self.filepath)
            
            # Convert date columns to datetime
            date_columns = ['submission_date', 'completion_date']
            for col in date_columns:
                if col in self.data.columns:
                    self.data[col] = pd.to_datetime(self.data[col], errors='coerce')
            
            self.load_summary = {
                'total_records': len(self.data),
                'columns': list(self.data.columns),
                'date_range': (
                    self.data['submission_date'].min(),
                    self.data['submission_date'].max()
                )
            }
            
            print(f"✓ Data loaded successfully: {len(self.data)} records")
            return self.data
            
        except Exception as e:
            print(f"✗ Error loading data: {str(e)}")
            raise
    
    def get_data_profile(self) -> Dict:
        """Generate comprehensive data profile"""
        if self.data is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        profile = {
            'shape': self.data.shape,
            'columns': list(self.data.columns),
            'dtypes': self.data.dtypes.to_dict(),
            'missing_values': self.data.isnull().sum().to_dict(),
            'memory_usage': f"{self.data.memory_usage(deep=True).sum() / 1024:.2f} KB"
        }
        
        return profile


class DataValidator:
    """
    Responsible for data validation and quality assessment.
    
    Responsibilities:
    - Detect missing values and inconsistencies
    - Validate business logic rules
    - Generate data quality reports
    - Flag problematic records
    """
    
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        self.validation_report = {}
        self.issues_found = []
        
    def validate(self) -> Tuple[pd.DataFrame, Dict]:
        """Run complete validation suite"""
        print("\n" + "="*60)
        print("DATA VALIDATION REPORT")
        print("="*60)
        
        # Run all validation checks
        self._check_missing_values()
        self._check_status_consistency()
        self._check_date_logic()
        self._check_turnaround_times()
        self._check_data_completeness()
        
        # Generate summary
        self._generate_validation_summary()
        
        return self.data, self.validation_report
    
    def _check_missing_values(self):
        """Check for missing values in critical fields"""
        missing = self.data.isnull().sum()
        critical_fields = ['request_id', 'department', 'process_type', 
                          'submission_date', 'status']
        
        issues = {}
        for field in critical_fields:
            if missing[field] > 0:
                issues[field] = missing[field]
                self.issues_found.append(f"Missing {field}: {missing[field]} records")
        
        # Missing completion dates for completed requests
        completed_missing = self.data[
            (self.data['status'] == 'Completed') & 
            (self.data['completion_date'].isna())
        ]
        if len(completed_missing) > 0:
            issues['completion_date_missing'] = len(completed_missing)
            self.issues_found.append(
                f"Completed requests missing completion_date: {len(completed_missing)}"
            )
        
        self.validation_report['missing_values'] = issues
        print(f"\n1. Missing Values Check:")
        print(f"   Issues found: {len(issues)}")
        for key, count in issues.items():
            print(f"   - {key}: {count} records")
    
    def _check_status_consistency(self):
        """Check for inconsistent status values"""
        valid_statuses = ['Completed', 'Pending', 'In Progress', 'Rejected']
        inconsistent = self.data[~self.data['status'].isin(valid_statuses)]
        
        if len(inconsistent) > 0:
            unique_invalid = inconsistent['status'].unique()
            self.validation_report['status_inconsistency'] = {
                'count': len(inconsistent),
                'invalid_values': list(unique_invalid)
            }
            self.issues_found.append(
                f"Inconsistent status values: {len(inconsistent)} records"
            )
            print(f"\n2. Status Consistency Check:")
            print(f"   Invalid status values found: {len(inconsistent)} records")
            print(f"   Invalid values: {unique_invalid}")
        else:
            print(f"\n2. Status Consistency Check: ✓ All valid")
    
    def _check_date_logic(self):
        """Validate date logic rules"""
        issues = []
        
        # Completion date before submission date
        invalid_dates = self.data[
            (self.data['completion_date'].notna()) &
            (self.data['completion_date'] < self.data['submission_date'])
        ]
        
        if len(invalid_dates) > 0:
            issues.append({
                'type': 'completion_before_submission',
                'count': len(invalid_dates),
                'sample_ids': invalid_dates['request_id'].head(3).tolist()
            })
            self.issues_found.append(
                f"Completion date before submission: {len(invalid_dates)} records"
            )
        
        self.validation_report['date_logic'] = issues
        print(f"\n3. Date Logic Check:")
        if issues:
            for issue in issues:
                print(f"   - {issue['type']}: {issue['count']} records")
        else:
            print(f"   ✓ No date logic errors")
    
    def _check_turnaround_times(self):
        """Validate turnaround time calculations"""
        issues = []
        
        # Negative turnaround times
        negative_turnaround = self.data[
            (self.data['turnaround_time'].notna()) &
            (self.data['turnaround_time'] < 0)
        ]
        
        if len(negative_turnaround) > 0:
            issues.append({
                'type': 'negative_turnaround',
                'count': len(negative_turnaround)
            })
            self.issues_found.append(
                f"Negative turnaround times: {len(negative_turnaround)} records"
            )
        
        # Missing turnaround for completed requests
        completed_no_turnaround = self.data[
            (self.data['status'] == 'Completed') &
            (self.data['turnaround_time'].isna())
        ]
        
        if len(completed_no_turnaround) > 0:
            issues.append({
                'type': 'missing_turnaround',
                'count': len(completed_no_turnaround)
            })
        
        self.validation_report['turnaround_issues'] = issues
        print(f"\n4. Turnaround Time Check:")
        if issues:
            for issue in issues:
                print(f"   - {issue['type']}: {issue['count']} records")
        else:
            print(f"   ✓ No turnaround issues")
    
    def _check_data_completeness(self):
        """Calculate overall data completeness score"""
        total_cells = self.data.shape[0] * self.data.shape[1]
        missing_cells = self.data.isnull().sum().sum()
        completeness = ((total_cells - missing_cells) / total_cells) * 100
        
        self.validation_report['completeness'] = {
            'percentage': round(completeness, 2),
            'missing_cells': missing_cells,
            'total_cells': total_cells
        }
        
        print(f"\n5. Data Completeness:")
        print(f"   Overall completeness: {completeness:.2f}%")
        print(f"   Missing cells: {missing_cells}/{total_cells}")
    
    def _generate_validation_summary(self):
        """Generate validation summary"""
        self.validation_report['total_issues'] = len(self.issues_found)
        self.validation_report['requires_cleaning'] = len(self.issues_found) > 0
        
        print(f"\n" + "="*60)
        print(f"VALIDATION SUMMARY")
        print(f"="*60)
        print(f"Total issues found: {len(self.issues_found)}")
        print(f"Data cleaning required: {'YES' if self.validation_report['requires_cleaning'] else 'NO'}")


class DataCleaner:
    """
    Responsible for data cleaning and transformation.
    
    Responsibilities:
    - Clean and standardize data
    - Handle missing values
    - Correct inconsistencies
    - Generate cleaned dataset
    """
    
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        self.cleaning_log = []
        
    def clean_data(self) -> pd.DataFrame:
        """Execute complete data cleaning pipeline"""
        print("\n" + "="*60)
        print("DATA CLEANING PROCESS")
        print("="*60)
        
        original_count = len(self.data)
        
        self._standardize_status()
        self._fix_date_logic()
        self._recalculate_turnaround()
        self._handle_missing_priority()
        self._remove_invalid_records()
        
        final_count = len(self.data)
        removed = original_count - final_count
        
        print(f"\n" + "="*60)
        print(f"CLEANING SUMMARY")
        print(f"="*60)
        print(f"Original records: {original_count}")
        print(f"Final records: {final_count}")
        print(f"Removed: {removed}")
        print(f"Cleaning operations: {len(self.cleaning_log)}")
        
        return self.data
    
    def _standardize_status(self):
        """Standardize status values"""
        status_mapping = {
            'completed': 'Completed',
            'Complete': 'Completed',
            'COMPLETED': 'Completed',
            'pending': 'Pending',
            'PENDING': 'Pending',
            'in_progress': 'In Progress',
            'IN_PROGRESS': 'In Progress'
        }
        
        original_invalid = self.data[
            ~self.data['status'].isin(['Completed', 'Pending', 'In Progress', 'Rejected'])
        ].shape[0]
        
        self.data['status'] = self.data['status'].replace(status_mapping)
        
        if original_invalid > 0:
            self.cleaning_log.append(f"Standardized {original_invalid} status values")
            print(f"✓ Standardized {original_invalid} status values")
    
    def _fix_date_logic(self):
        """Fix date logic errors"""
        invalid_dates = self.data[
            (self.data['completion_date'].notna()) &
            (self.data['completion_date'] < self.data['submission_date'])
        ]
        
        if len(invalid_dates) > 0:
            # Set completion_date to None for invalid records
            self.data.loc[invalid_dates.index, 'completion_date'] = None
            self.data.loc[invalid_dates.index, 'turnaround_time'] = None
            
            self.cleaning_log.append(f"Fixed {len(invalid_dates)} date logic errors")
            print(f"✓ Fixed {len(invalid_dates)} date logic errors")
    
    def _recalculate_turnaround(self):
        """Recalculate turnaround times where possible"""
        # Calculate turnaround for records with both dates
        mask = (
            (self.data['submission_date'].notna()) &
            (self.data['completion_date'].notna())
        )
        
        calculated = self.data[mask].copy()
        calculated['calculated_turnaround'] = (
            calculated['completion_date'] - calculated['submission_date']
        ).dt.days
        
        # Update turnaround times
        self.data.loc[mask, 'turnaround_time'] = calculated['calculated_turnaround']
        
        # Fix negative or zero turnaround times
        negative_mask = self.data['turnaround_time'] < 0
        if negative_mask.sum() > 0:
            self.data.loc[negative_mask, 'turnaround_time'] = None
        
        self.cleaning_log.append(f"Recalculated turnaround times for {mask.sum()} records")
        print(f"✓ Recalculated turnaround times for {mask.sum()} records")
    
    def _handle_missing_priority(self):
        """Handle missing priority values"""
        missing_priority = self.data['priority'].isna().sum()
        
        if missing_priority > 0:
            # Set default priority to 'Medium'
            self.data['priority'].fillna('Medium', inplace=True)
            
            self.cleaning_log.append(f"Filled {missing_priority} missing priority values")
            print(f"✓ Filled {missing_priority} missing priority values with 'Medium'")
    
    def _remove_invalid_records(self):
        """Remove records with critical missing data"""
        critical_fields = ['request_id', 'department', 'process_type', 
                          'submission_date', 'status']
        
        before = len(self.data)
        self.data = self.data.dropna(subset=critical_fields)
        after = len(self.data)
        removed = before - after
        
        if removed > 0:
            self.cleaning_log.append(f"Removed {removed} records with missing critical fields")
            print(f"✓ Removed {removed} records with missing critical fields")
    
    def get_cleaning_log(self) -> List[str]:
        """Return detailed cleaning log"""
        return self.cleaning_log


class ProcessAnalyzer:
    """
    Responsible for analyzing workflow processes and generating insights.
    
    Responsibilities:
    - Calculate process efficiency metrics
    - Identify bottlenecks and delays
    - Generate comparative analysis
    - Produce statistical summaries
    """
    
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        self.metrics = {}
        
    def analyze(self) -> Dict:
        """Run complete analysis suite"""
        print("\n" + "="*60)
        print("PROCESS ANALYSIS")
        print("="*60)
        
        self._analyze_by_department()
        self._analyze_by_process_type()
        self._identify_bottlenecks()
        self._analyze_trends()
        
        return self.metrics
    
    def _analyze_by_department(self):
        """Analyze performance by department"""
        dept_analysis = self.data[
            self.data['turnaround_time'].notna()
        ].groupby('department').agg({
            'turnaround_time': ['mean', 'median', 'std', 'min', 'max', 'count'],
            'request_id': 'count'
        }).round(2)
        
        dept_analysis.columns = ['avg_turnaround', 'median_turnaround', 'std_turnaround',
                                 'min_turnaround', 'max_turnaround', 'completed_count',
                                 'total_requests']
        
        dept_analysis = dept_analysis.sort_values('avg_turnaround', ascending=False)
        
        self.metrics['department_analysis'] = dept_analysis
        
        print("\n1. Department Performance Analysis:")
        print(f"\n{dept_analysis[['avg_turnaround', 'median_turnaround', 'total_requests']]}")
        
        # Identify slowest and fastest departments
        slowest = dept_analysis['avg_turnaround'].idxmax()
        fastest = dept_analysis['avg_turnaround'].idxmin()
        
        print(f"\n   Slowest: {slowest} ({dept_analysis.loc[slowest, 'avg_turnaround']:.1f} days avg)")
        print(f"   Fastest: {fastest} ({dept_analysis.loc[fastest, 'avg_turnaround']:.1f} days avg)")
    
    def _analyze_by_process_type(self):
        """Analyze performance by process type"""
        process_analysis = self.data[
            self.data['turnaround_time'].notna()
        ].groupby('process_type').agg({
            'turnaround_time': ['mean', 'median', 'count'],
            'request_id': 'count'
        }).round(2)
        
        process_analysis.columns = ['avg_turnaround', 'median_turnaround', 
                                    'completed_count', 'total_requests']
        
        process_analysis = process_analysis.sort_values('avg_turnaround', ascending=False)
        
        self.metrics['process_analysis'] = process_analysis
        
        print("\n2. Process Type Analysis:")
        print(f"\n{process_analysis}")
    
    def _identify_bottlenecks(self):
        """Identify workflow bottlenecks"""
        # Define threshold for delays (e.g., 75th percentile)
        overall_p75 = self.data['turnaround_time'].quantile(0.75)
        
        bottlenecks = self.data[
            self.data['turnaround_time'] > overall_p75
        ].groupby(['department', 'process_type']).size().reset_index(name='delay_count')
        
        bottlenecks = bottlenecks.sort_values('delay_count', ascending=False).head(10)
        
        self.metrics['bottlenecks'] = bottlenecks
        self.metrics['delay_threshold'] = overall_p75
        
        print(f"\n3. Bottleneck Identification (Turnaround > {overall_p75:.1f} days):")
        print(f"\nTop 10 Department-Process Combinations with Most Delays:")
        print(bottlenecks.to_string(index=False))
    
    def _analyze_trends(self):
        """Analyze temporal trends"""
        self.data['month'] = pd.to_datetime(self.data['submission_date']).dt.to_period('M')
        
        monthly_trends = self.data[
            self.data['turnaround_time'].notna()
        ].groupby('month').agg({
            'turnaround_time': 'mean',
            'request_id': 'count'
        }).round(2)
        
        monthly_trends.columns = ['avg_turnaround', 'request_count']
        
        self.metrics['monthly_trends'] = monthly_trends
        
        print("\n4. Monthly Trends:")
        print(f"\n{monthly_trends.tail(6)}")


class ReportGenerator:
    """
    Responsible for generating reports and visualizations.
    
    Responsibilities:
    - Generate executive summaries
    - Create visualizations
    - Export reports in various formats
    - Compile actionable recommendations
    """
    
    def __init__(self, data: pd.DataFrame, metrics: Dict):
        self.data = data
        self.metrics = metrics
        
    def generate_summary_report(self) -> str:
        """Generate executive summary report"""
        report = []
        report.append("="*70)
        report.append("ACADEMIC OPERATIONS - EXECUTIVE SUMMARY REPORT")
        report.append("="*70)
        
        # Overall statistics
        total_requests = len(self.data)
        completed = len(self.data[self.data['status'] == 'Completed'])
        pending = len(self.data[self.data['status'] == 'Pending'])
        avg_turnaround = self.data['turnaround_time'].mean()
        
        report.append(f"\nOVERALL STATISTICS")
        report.append(f"-" * 70)
        report.append(f"Total Requests: {total_requests}")
        report.append(f"Completed: {completed} ({completed/total_requests*100:.1f}%)")
        report.append(f"Pending: {pending} ({pending/total_requests*100:.1f}%)")
        report.append(f"Average Turnaround: {avg_turnaround:.1f} days")
        
        # Key findings
        report.append(f"\nKEY FINDINGS")
        report.append(f"-" * 70)
        
        dept_metrics = self.metrics['department_analysis']
        slowest_dept = dept_metrics['avg_turnaround'].idxmax()
        fastest_dept = dept_metrics['avg_turnaround'].idxmin()
        
        report.append(f"1. Department Performance:")
        report.append(f"   - Slowest: {slowest_dept} ({dept_metrics.loc[slowest_dept, 'avg_turnaround']:.1f} days)")
        report.append(f"   - Fastest: {fastest_dept} ({dept_metrics.loc[fastest_dept, 'avg_turnaround']:.1f} days)")
        
        process_metrics = self.metrics['process_analysis']
        slowest_process = process_metrics['avg_turnaround'].idxmax()
        
        report.append(f"\n2. Process Efficiency:")
        report.append(f"   - Slowest Process: {slowest_process}")
        report.append(f"   - Avg Turnaround: {process_metrics.loc[slowest_process, 'avg_turnaround']:.1f} days")
        
        # Recommendations
        report.append(f"\nRECOMMENDATIONS")
        report.append(f"-" * 70)
        report.append(f"1. Prioritize process improvement in {slowest_dept} department")
        report.append(f"2. Review {slowest_process} workflow for bottlenecks")
        report.append(f"3. Implement automated notifications for requests exceeding {self.metrics['delay_threshold']:.0f} days")
        report.append(f"4. Consider additional resources for high-volume departments")
        
        report.append("="*70)
        
        return "\n".join(report)


# Main execution pipeline
def run_complete_pipeline(input_file: str):
    """Execute complete data quality and analysis pipeline"""
    
    print("\n" + "="*70)
    print("ACADEMIC OPERATIONS DATA QUALITY & OPTIMIZATION PLATFORM")
    print("="*70)
    
    # Step 1: Load Data
    loader = WorkflowDataLoader(input_file)
    raw_data = loader.load_data()
    
    # Step 2: Validate Data
    validator = DataValidator(raw_data)
    validated_data, validation_report = validator.validate()
    
    # Step 3: Clean Data
    cleaner = DataCleaner(validated_data)
    cleaned_data = cleaner.clean_data()
    
    # Step 4: Analyze Processes
    analyzer = ProcessAnalyzer(cleaned_data)
    metrics = analyzer.analyze()
    
    # Step 5: Generate Reports
    reporter = ReportGenerator(cleaned_data, metrics)
    summary = reporter.generate_summary_report()
    
    print("\n" + summary)
    
    return cleaned_data, validation_report, metrics


if __name__ == "__main__":
    # Run the complete pipeline
    cleaned_data, validation_report, metrics = run_complete_pipeline(
        'academic_operations_data.csv'
    )
    
    # Save cleaned data
    cleaned_data.to_csv('academic_operations_cleaned.csv', index=False)
    print("\n✓ Cleaned data saved to 'academic_operations_cleaned.csv'")