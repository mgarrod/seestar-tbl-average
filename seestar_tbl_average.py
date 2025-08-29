#!/usr/bin/env python3
"""
seestar_tbl_average - Batch averaging script for .tbl astronomical data

This module provides functionality to load data from a .tbl file, average all 
numerical values in batches, and generate a new .tbl file with the averaged results. 
For timestamp columns (UTC, BJD, HJD, JD, etc.), the script retains the timestamp 
value from the first row in each batch.
"""

import pandas as pd
import numpy as np
import os
import argparse
import sys


def identify_timestamp_columns(columns):
    """
    Identify timestamp columns based on common astronomical timestamp patterns.
    
    Args:
        columns: List of column names
        
    Returns:
        List of column names that are likely timestamps
    """
    timestamp_patterns = [
        'UTC', 'BJD', 'HJD', 'JD', 'J.D.', 'MJD', 'TDB', 'TAI', 'TT'
    ]
    
    timestamp_cols = []
    for col in columns:
        col_upper = col.upper()
        for pattern in timestamp_patterns:
            if pattern in col_upper:
                timestamp_cols.append(col)
                break
    
    return timestamp_cols


def remove_outliers(df, column_name='rel_flux_T1_n', sigma_threshold=3.0):
    """
    Remove outliers from a specified column based on standard deviation.
    
    Args:
        df: pandas DataFrame with the data
        column_name: Name of the column to check for outliers (default: 'rel_flux_T1_n')
        sigma_threshold: Number of standard deviations for outlier threshold (default: 3.0)
        
    Returns:
        pandas DataFrame with outliers removed
    """
    if column_name not in df.columns:
        print("Warning: Column '{}' not found in data. Skipping outlier removal.".format(column_name))
        return df
    
    # Calculate mean and standard deviation
    original_count = len(df)
    column_data = df[column_name].dropna()  # Remove NaN values for calculation
    
    if len(column_data) == 0:
        print("Warning: No valid data in column '{}'. Skipping outlier removal.".format(column_name))
        return df
    
    mean_val = column_data.mean()
    std_val = column_data.std()
    
    print("Outlier removal for column '{}':".format(column_name))
    print("  Mean: {:.6f}".format(mean_val))
    print("  Standard deviation: {:.6f}".format(std_val))
    print("  Threshold: {:.1f} sigma".format(sigma_threshold))
    
    # Define outlier bounds
    lower_bound = mean_val - sigma_threshold * std_val
    upper_bound = mean_val + sigma_threshold * std_val
    
    print("  Valid range: [{:.6f}, {:.6f}]".format(lower_bound, upper_bound))
    
    # Filter out outliers
    mask = (df[column_name].isna()) | ((df[column_name] >= lower_bound) & (df[column_name] <= upper_bound))
    filtered_df = df[mask].copy()
    
    outliers_removed = original_count - len(filtered_df)
    print("  Outliers removed: {} ({:.1f}%)".format(outliers_removed, 100.0 * outliers_removed / original_count))
    print("  Remaining rows: {}".format(len(filtered_df)))
    
    return filtered_df


def batch_average_data(df, batch_size=5):
    """
    Average data in batches, preserving timestamps from first row of each batch.
    
    Args:
        df: pandas DataFrame with the data
        batch_size: Number of rows per batch (default: 5)
        
    Returns:
        pandas DataFrame with averaged data
    """
    # Identify timestamp columns
    timestamp_cols = identify_timestamp_columns(df.columns.tolist())
    print("Identified timestamp columns: {}".format(timestamp_cols))
    
    # Calculate number of complete batches and remainder
    total_rows = len(df)
    num_complete_batches = total_rows // batch_size
    remainder_rows = total_rows % batch_size
    
    print("Total rows: {}".format(total_rows))
    print("Complete batches of {}: {}".format(batch_size, num_complete_batches))
    print("Remainder rows: {}".format(remainder_rows))
    
    averaged_batches = []
    
    # Process complete batches
    for i in range(num_complete_batches):
        start_idx = i * batch_size
        end_idx = start_idx + batch_size
        batch = df.iloc[start_idx:end_idx]
        
        # Create averaged row
        averaged_row = {}
        
        for col in df.columns:
            if col in timestamp_cols:
                # For timestamp columns, use the first row's value
                averaged_row[col] = batch[col].iloc[0]
            else:
                # For numerical columns, calculate mean (ignoring NaN values)
                if pd.api.types.is_numeric_dtype(batch[col]):
                    averaged_row[col] = batch[col].mean()
                else:
                    # For non-numeric columns, use the first row's value
                    averaged_row[col] = batch[col].iloc[0]
        
        averaged_batches.append(averaged_row)
    
    # Process remainder batch if it exists
    if remainder_rows > 0:
        start_idx = num_complete_batches * batch_size
        batch = df.iloc[start_idx:]
        
        print("Processing remainder batch with {} rows".format(remainder_rows))
        
        # Create averaged row for remainder
        averaged_row = {}
        
        for col in df.columns:
            if col in timestamp_cols:
                # For timestamp columns, use the first row's value
                averaged_row[col] = batch[col].iloc[0]
            else:
                # For numerical columns, calculate mean (ignoring NaN values)
                if pd.api.types.is_numeric_dtype(batch[col]):
                    averaged_row[col] = batch[col].mean()
                else:
                    # For non-numeric columns, use the first row's value
                    averaged_row[col] = batch[col].iloc[0]
        
        averaged_batches.append(averaged_row)
    
    # Create DataFrame from averaged batches
    result_df = pd.DataFrame(averaged_batches)
    
    return result_df


def process_tbl_file(input_file=None, batch_size=5, sigma_threshold=3.0, outlier_column='rel_flux_T1_n'):
    """
    Main function to process .tbl file and generate averaged output.
    
    Args:
        input_file: Path to the input .tbl file. If None, defaults to tbl/Table.tbl
        batch_size: Number of rows per batch for averaging (default: 5)
        sigma_threshold: Standard deviation threshold for outlier removal (default: 3.0)
        outlier_column: Column name to check for outliers (default: 'rel_flux_T1_n')
        
    Returns:
        tuple: (success: bool, output_file: str, stats: dict)
    """
    
    # Define paths
    if input_file is None:
        # Try to find a default file
        current_dir = os.getcwd()
        tbl_dir = os.path.join(current_dir, "tbl")
        input_file = os.path.join(tbl_dir, "Table.tbl")
    
    # Generate output filename based on input filename
    input_dir = os.path.dirname(input_file)
    input_basename = os.path.basename(input_file)
    input_name, input_ext = os.path.splitext(input_basename)
    output_file = os.path.join(input_dir, f"{input_name}_averaged{input_ext}")
    
    print("Processing file: {}".format(input_file))
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print("Error: Input file {} not found!".format(input_file))
        return False, None, None
    
    try:
        # Read the .tbl file (tab-separated)
        print("Loading data...")
        df = pd.read_csv(input_file, sep='\t', low_memory=False)
        
        print("Loaded {} rows and {} columns".format(len(df), len(df.columns)))
        print("Columns: {}".format(list(df.columns)))
        
        # Remove outliers from specified column
        print(f"\nRemoving outliers from '{outlier_column}' column...")
        filtered_df = remove_outliers(df, column_name=outlier_column, sigma_threshold=sigma_threshold)
        
        # Perform batch averaging on filtered data
        print(f"\nPerforming batch averaging with batch size {batch_size}...")
        averaged_df = batch_average_data(filtered_df, batch_size=batch_size)
        
        print("Generated {} averaged rows".format(len(averaged_df)))
        
        # Save the averaged data
        print("\nSaving averaged data to: {}".format(output_file))
        averaged_df.to_csv(output_file, sep='\t', index=False, na_rep='NaN')
        
        print("Batch averaging completed successfully!")
        
        # Create statistics dictionary
        stats = {
            'original_rows': len(df),
            'filtered_rows': len(filtered_df),
            'averaged_rows': len(averaged_df),
            'reduction_factor': len(df) / len(averaged_df) if len(averaged_df) > 0 else 0
        }
        
        # Display summary statistics
        print("\nSummary:")
        print("  Original rows: {}".format(stats['original_rows']))
        print("  Rows after outlier removal: {}".format(stats['filtered_rows']))
        print("  Final averaged rows: {}".format(stats['averaged_rows']))
        print("  Total reduction factor: {:.2f}x".format(stats['reduction_factor']))
        
        return True, output_file, stats
        
    except Exception as e:
        print("Error processing file: {}".format(e))
        import traceback
        traceback.print_exc()
        return False, None, None


def main_cli():
    """Command-line interface entry point"""
    parser = argparse.ArgumentParser(
        description='Batch averaging script for .tbl astronomical data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  seestar-tbl-average                           # Use default tbl/Table.tbl
  seestar-tbl-average data.tbl                  # Use data.tbl in current directory
  seestar-tbl-average /path/to/mydata.tbl       # Use absolute path
  seestar-tbl-average tbl/custom.tbl            # Use custom.tbl in tbl directory
        '''
    )
    
    parser.add_argument(
        'input_file',
        nargs='?',
        help='Path to the input .tbl file (default: tbl/Table.tbl)'
    )
    
    parser.add_argument(
        '--batch-size',
        type=int,
        default=5,
        help='Number of rows per batch for averaging (default: 5)'
    )
    
    parser.add_argument(
        '--sigma-threshold',
        type=float,
        default=3.0,
        help='Standard deviation threshold for outlier removal (default: 3.0)'
    )
    
    parser.add_argument(
        '--outlier-column',
        default='rel_flux_T1_n',
        help='Column name to check for outliers (default: rel_flux_T1_n)'
    )
    
    args = parser.parse_args()
    
    # Call main processing function
    success, output_file, stats = process_tbl_file(
        args.input_file, 
        args.batch_size, 
        args.sigma_threshold, 
        args.outlier_column
    )
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main_cli()
