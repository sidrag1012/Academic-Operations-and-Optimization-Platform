"""
Academic Operations Data Quality and Optimization Platform
Data Generation Module

This module generates realistic synthetic data for academic operational workflows
with intentional data quality issues for testing validation and cleaning logic.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

class AcademicDataGenerator:
    """
    Generates realistic synthetic academic operations data with controlled
    data quality issues for testing data validation and cleaning pipelines.
    """
    
    def __init__(self, n_records=800):
        self.n_records = n_records
        self.departments = ['Computer Science', 'Electrical Engineering', 
                           'Mechanical Engineering', 'Mathematics', 
                           'Physics', 'Chemistry', 'Civil Engineering']
        self.process_types = ['Course Approval', 'Grade Submission', 
                             'Research Proposal', 'Student Petition',
                             'Faculty Leave', 'Equipment Procurement']
        self.statuses = ['Completed', 'Pending', 'In Progress', 'Rejected']
        self.priorities = ['High', 'Medium', 'Low']
        self.staff_roles = ['Admin-A', 'Admin-B', 'Admin-C', 'Coordinator-1', 
                           'Coordinator-2', 'Dean Office']
        
    def generate_dataset(self):
        """Generate complete dataset with realistic patterns and quality issues"""
        
        data = []
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 12, 31)
        
        for i in range(self.n_records):
            request_id = f"REQ-2024-{i+1:04d}"
            department = random.choice(self.departments)
            process_type = random.choice(self.process_types)
            
            # Generate submission date
            days_from_start = random.randint(0, (end_date - start_date).days)
            submission_date = start_date + timedelta(days=days_from_start)
            
            # Determine status with realistic distribution
            status_rand = random.random()
            if status_rand < 0.70:  # 70% completed
                status = 'Completed'
            elif status_rand < 0.85:  # 15% pending
                status = 'Pending'
            elif status_rand < 0.95:  # 10% in progress
                status = 'In Progress'
            else:  # 5% rejected
                status = 'Rejected'
            
            # Generate completion date and turnaround time
            completion_date = None
            turnaround_time = None
            
            if status == 'Completed' or status == 'Rejected':
                # Generate realistic turnaround based on process type
                if process_type == 'Grade Submission':
                    base_turnaround = random.randint(1, 5)
                elif process_type == 'Course Approval':
                    base_turnaround = random.randint(5, 15)
                elif process_type == 'Research Proposal':
                    base_turnaround = random.randint(10, 30)
                else:
                    base_turnaround = random.randint(3, 20)
                
                # Add variation
                turnaround_time = base_turnaround + random.randint(-2, 10)
                turnaround_time = max(1, turnaround_time)  # Ensure positive
                
                completion_date = submission_date + timedelta(days=turnaround_time)
            
            priority = random.choice(self.priorities)
            assigned_to = random.choice(self.staff_roles)
            
            data.append({
                'request_id': request_id,
                'department': department,
                'process_type': process_type,
                'submission_date': submission_date,
                'completion_date': completion_date,
                'turnaround_time': turnaround_time,
                'status': status,
                'priority': priority,
                'assigned_to': assigned_to
            })
        
        df = pd.DataFrame(data)
        
        # Introduce data quality issues
        df = self._introduce_quality_issues(df)
        
        return df
    
    def _introduce_quality_issues(self, df):
        """Introduce realistic data quality issues for testing validation"""
        
        df = df.copy()
        n = len(df)
        
        # Issue 1: Missing completion dates (5-7% of completed records)
        completed_mask = df['status'] == 'Completed'
        completed_indices = df[completed_mask].index
        missing_dates = np.random.choice(
            completed_indices, 
            size=int(len(completed_indices) * 0.06), 
            replace=False
        )
        df.loc[missing_dates, 'completion_date'] = None
        df.loc[missing_dates, 'turnaround_time'] = None
        
        # Issue 2: Inconsistent status values (3-4%)
        inconsistent_indices = np.random.choice(
            df.index, 
            size=int(n * 0.035), 
            replace=False
        )
        df.loc[inconsistent_indices, 'status'] = np.random.choice(
            ['completed', 'PENDING', 'in_progress', 'Complete'], 
            size=len(inconsistent_indices)
        )
        
        # Issue 3: Invalid turnaround times (2-3%)
        invalid_turnaround_indices = np.random.choice(
            df[df['status'] == 'Completed'].index,
            size=int(n * 0.025),
            replace=False
        )
        df.loc[invalid_turnaround_indices, 'turnaround_time'] = -1
        
        # Issue 4: Completion date before submission date (1-2%)
        date_error_indices = np.random.choice(
            df[df['completion_date'].notna()].index,
            size=int(n * 0.015),
            replace=False
        )
        for idx in date_error_indices:
            df.loc[idx, 'completion_date'] = (
                df.loc[idx, 'submission_date'] - timedelta(days=random.randint(1, 5))
            )
        
        # Issue 5: Missing priority values (2%)
        missing_priority = np.random.choice(
            df.index,
            size=int(n * 0.02),
            replace=False
        )
        df.loc[missing_priority, 'priority'] = None
        
        return df
    
    def save_dataset(self, df, filename='academic_operations_data.csv'):
        """Save generated dataset to CSV file"""
        df.to_csv(filename, index=False)
        print(f"Dataset saved to {filename}")
        print(f"Total records: {len(df)}")
        print(f"\nDataset preview:")
        print(df.head())
        print(f"\nData types:")
        print(df.dtypes)
        print(f"\nBasic statistics:")
        print(df.describe(include='all'))


if __name__ == "__main__":
    # Generate dataset
    generator = AcademicDataGenerator(n_records=800)
    df = generator.generate_dataset()
    
    # Save to file
    generator.save_dataset(df)
    
    print("\n" + "="*60)
    print("Data Quality Issues Summary (Intentionally Introduced):")
    print("="*60)
    print(f"1. Missing completion dates: {df['completion_date'].isna().sum()} records")
    print(f"2. Inconsistent status values: Check for lowercase/mixed case")
    print(f"3. Invalid turnaround times: {(df['turnaround_time'] < 0).sum()} records")
    print(f"4. Date logic errors: Check completion < submission")
    print(f"5. Missing priority values: {df['priority'].isna().sum()} records")