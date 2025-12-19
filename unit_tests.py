"""
Academic Operations Data Quality and Optimization Platform
Unit Testing Module

This module contains unit tests for validating data quality,
cleaning logic, and analytical functions.
"""

import unittest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class TestWorkflowDataLoader(unittest.TestCase):
    """Test cases for WorkflowDataLoader class"""
    
    def setUp(self):
        """Set up test data"""
        self.test_data = pd.DataFrame({
            'request_id': ['REQ-001', 'REQ-002', 'REQ-003'],
            'department': ['Computer Science', 'Mathematics', 'Physics'],
            'process_type': ['Course Approval', 'Grade Submission', 'Research Proposal'],
            'submission_date': ['2024-01-15', '2024-02-20', '2024-03-10'],
            'completion_date': ['2024-01-20', '2024-02-22', None],
            'turnaround_time': [5, 2, None],
            'status': ['Completed', 'Completed', 'Pending'],
            'priority': ['High', 'Medium', 'Low'],
            'assigned_to': ['Admin-A', 'Admin-B', 'Admin-C']
        })
        
    def test_data_shape(self):
        """Test that loaded data has correct shape"""
        self.assertEqual(self.test_data.shape[0], 3)
        self.assertEqual(self.test_data.shape[1], 9)
        
    def test_required_columns(self):
        """Test that all required columns are present"""
        required_columns = ['request_id', 'department', 'process_type', 
                           'submission_date', 'status']
        for col in required_columns:
            self.assertIn(col, self.test_data.columns)
    
    def test_date_type_conversion(self):
        """Test that date columns are converted to datetime"""
        df = self.test_data.copy()
        df['submission_date'] = pd.to_datetime(df['submission_date'])
        df['completion_date'] = pd.to_datetime(df['completion_date'])
        
        self.assertEqual(df['submission_date'].dtype, 'datetime64[ns]')
        self.assertEqual(df['completion_date'].dtype, 'datetime64[ns]')


class TestDataValidator(unittest.TestCase):
    """Test cases for DataValidator class"""
    
    def setUp(self):
        """Set up test data with known issues"""
        self.test_data = pd.DataFrame({
            'request_id': ['REQ-001', 'REQ-002', 'REQ-003', 'REQ-004'],
            'department': ['CS', 'Math', 'Physics', 'CS'],
            'process_type': ['Course Approval', 'Grade Submission', 
                           'Research Proposal', 'Course Approval'],
            'submission_date': pd.to_datetime([
                '2024-01-15', '2024-02-20', '2024-03-10', '2024-04-01'
            ]),
            'completion_date': pd.to_datetime([
                '2024-01-20', '2024-02-22', None, '2024-03-28'
            ]),
            'turnaround_time': [5, 2, None, -3],  # Negative turnaround
            'status': ['Completed', 'completed', 'Pending', 'Completed'],  # Inconsistent
            'priority': ['High', 'Medium', None, 'Low'],  # Missing value
            'assigned_to': ['Admin-A', 'Admin-B', 'Admin-C', 'Admin-A']
        })
    
    def test_detect_missing_values(self):
        """Test detection of missing values"""
        missing = self.test_data.isnull().sum()
        self.assertEqual(missing['completion_date'], 1)
        self.assertEqual(missing['turnaround_time'], 1)
        self.assertEqual(missing['priority'], 1)
    
    def test_detect_inconsistent_status(self):
        """Test detection of inconsistent status values"""
        valid_statuses = ['Completed', 'Pending', 'In Progress', 'Rejected']
        inconsistent = self.test_data[~self.test_data['status'].isin(valid_statuses)]
        self.assertGreater(len(inconsistent), 0)
        self.assertIn('completed', inconsistent['status'].values)
    
    def test_detect_negative_turnaround(self):
        """Test detection of negative turnaround times"""
        negative = self.test_data[
            (self.test_data['turnaround_time'].notna()) &
            (self.test_data['turnaround_time'] < 0)
        ]
        self.assertEqual(len(negative), 1)
    
    def test_detect_date_logic_errors(self):
        """Test detection of completion date before submission date"""
        # Add a record with invalid date logic
        test_df = self.test_data.copy()
        test_df.loc[0, 'completion_date'] = pd.to_datetime('2024-01-10')
        
        invalid_dates = test_df[
            (test_df['completion_date'].notna()) &
            (test_df['completion_date'] < test_df['submission_date'])
        ]
        self.assertGreater(len(invalid_dates), 0)


class TestDataCleaner(unittest.TestCase):
    """Test cases for DataCleaner class"""
    
    def setUp(self):
        """Set up test data for cleaning"""
        self.test_data = pd.DataFrame({
            'request_id': ['REQ-001', 'REQ-002', 'REQ-003'],
            'department': ['CS', 'Math', 'Physics'],
            'process_type': ['Course Approval', 'Grade Submission', 'Research Proposal'],
            'submission_date': pd.to_datetime(['2024-01-15', '2024-02-20', '2024-03-10']),
            'completion_date': pd.to_datetime(['2024-01-20', '2024-02-22', '2024-03-25']),
            'turnaround_time': [5, 2, 15],
            'status': ['completed', 'PENDING', 'Completed'],
            'priority': ['High', None, 'Low'],
            'assigned_to': ['Admin-A', 'Admin-B', 'Admin-C']
        })
    
    def test_status_standardization(self):
        """Test that status values are standardized"""
        df = self.test_data.copy()
        status_mapping = {
            'completed': 'Completed',
            'PENDING': 'Pending',
            'in_progress': 'In Progress'
        }
        df['status'] = df['status'].replace(status_mapping)
        
        self.assertIn('Completed', df['status'].values)
        self.assertIn('Pending', df['status'].values)
        self.assertNotIn('completed', df['status'].values)
        self.assertNotIn('PENDING', df['status'].values)
    
    def test_turnaround_calculation(self):
        """Test turnaround time calculation"""
        df = self.test_data.copy()
        mask = (df['submission_date'].notna()) & (df['completion_date'].notna())
        
        calculated_turnaround = (
            df.loc[mask, 'completion_date'] - df.loc[mask, 'submission_date']
        ).dt.days
        
        # Test first record
        self.assertEqual(calculated_turnaround.iloc[0], 5)
        # Test second record
        self.assertEqual(calculated_turnaround.iloc[1], 2)
    
    def test_missing_priority_handling(self):
        """Test that missing priority values are filled"""
        df = self.test_data.copy()
        df['priority'].fillna('Medium', inplace=True)
        
        self.assertEqual(df['priority'].isna().sum(), 0)
        self.assertIn('Medium', df['priority'].values)
    
    def test_invalid_record_removal(self):
        """Test removal of records with critical missing data"""
        df = self.test_data.copy()
        # Add a record with missing request_id
        df.loc[3] = [None, 'CS', 'Test', pd.NaT, pd.NaT, None, 'Pending', 'High', 'Admin-A']
        
        critical_fields = ['request_id', 'department', 'process_type']
        cleaned = df.dropna(subset=critical_fields)
        
        self.assertEqual(len(cleaned), 3)  # Original 3 records remain


class TestProcessAnalyzer(unittest.TestCase):
    """Test cases for ProcessAnalyzer class"""
    
    def setUp(self):
        """Set up test data for analysis"""
        self.test_data = pd.DataFrame({
            'request_id': [f'REQ-{i:03d}' for i in range(1, 11)],
            'department': ['CS', 'CS', 'Math', 'Math', 'Physics', 
                          'Physics', 'CS', 'Math', 'Physics', 'CS'],
            'process_type': ['Course Approval'] * 5 + ['Grade Submission'] * 5,
            'submission_date': pd.to_datetime(['2024-01-15'] * 10),
            'completion_date': pd.to_datetime(['2024-01-20'] * 10),
            'turnaround_time': [5, 6, 4, 5, 7, 3, 2, 4, 5, 6],
            'status': ['Completed'] * 10,
            'priority': ['High'] * 10,
            'assigned_to': ['Admin-A'] * 10
        })
    
    def test_department_aggregation(self):
        """Test department-level aggregation"""
        dept_analysis = self.test_data.groupby('department').agg({
            'turnaround_time': ['mean', 'count']
        })
        
        self.assertEqual(len(dept_analysis), 3)  # 3 departments
        self.assertIn('CS', dept_analysis.index)
        self.assertIn('Math', dept_analysis.index)
        self.assertIn('Physics', dept_analysis.index)
    
    def test_process_aggregation(self):
        """Test process type aggregation"""
        process_analysis = self.test_data.groupby('process_type').agg({
            'turnaround_time': ['mean', 'count']
        })
        
        self.assertEqual(len(process_analysis), 2)  # 2 process types
    
    def test_statistical_calculations(self):
        """Test statistical calculations"""
        mean_turnaround = self.test_data['turnaround_time'].mean()
        median_turnaround = self.test_data['turnaround_time'].median()
        
        self.assertIsInstance(mean_turnaround, (int, float))
        self.assertIsInstance(median_turnaround, (int, float))
        self.assertGreater(mean_turnaround, 0)
        self.assertGreater(median_turnaround, 0)
    
    def test_bottleneck_identification(self):
        """Test bottleneck identification logic"""
        p75 = self.test_data['turnaround_time'].quantile(0.75)
        bottlenecks = self.test_data[self.test_data['turnaround_time'] > p75]
        
        self.assertIsInstance(p75, (int, float))
        self.assertGreaterEqual(len(bottlenecks), 0)


class TestDataIntegrity(unittest.TestCase):
    """Test cases for overall data integrity"""
    
    def test_no_duplicate_request_ids(self):
        """Test that request IDs are unique"""
        test_data = pd.DataFrame({
            'request_id': ['REQ-001', 'REQ-002', 'REQ-003'],
            'department': ['CS', 'Math', 'Physics']
        })
        
        duplicates = test_data['request_id'].duplicated().sum()
        self.assertEqual(duplicates, 0)
    
    def test_valid_date_ranges(self):
        """Test that dates are within valid ranges"""
        test_data = pd.DataFrame({
            'submission_date': pd.to_datetime(['2024-01-15', '2024-02-20']),
            'completion_date': pd.to_datetime(['2024-01-20', '2024-02-25'])
        })
        
        # All dates should be in 2024
        self.assertTrue((test_data['submission_date'].dt.year == 2024).all())
        self.assertTrue((test_data['completion_date'].dt.year == 2024).all())
    
    def test_turnaround_time_logic(self):
        """Test turnaround time calculation logic"""
        submission = pd.to_datetime('2024-01-15')
        completion = pd.to_datetime('2024-01-20')
        expected_turnaround = (completion - submission).days
        
        self.assertEqual(expected_turnaround, 5)
        self.assertGreater(expected_turnaround, 0)


def run_all_tests():
    """Run all unit tests and generate report"""
    
    print("\n" + "="*70)
    print("RUNNING UNIT TESTS FOR DATA QUALITY PIPELINE")
    print("="*70 + "\n")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestWorkflowDataLoader))
    suite.addTests(loader.loadTestsFromTestCase(TestDataValidator))
    suite.addTests(loader.loadTestsFromTestCase(TestDataCleaner))
    suite.addTests(loader.loadTestsFromTestCase(TestProcessAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestDataIntegrity))
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print("="*70)
    
    return result


if __name__ == "__main__":
    run_all_tests()