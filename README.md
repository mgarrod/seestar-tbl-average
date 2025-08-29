# Seestar TBL Average

A Python tool for processing astronomical .tbl files by performing batch averaging with outlier removal. Designed for Seestar telescope data processing.

## Features

- **Flexible input file specification** - No longer hardcoded to specific filenames
- **Configurable batch size** for averaging operations
- **Outlier detection and removal** based on standard deviation thresholds
- **Timestamp column preservation** - Maintains astronomical time data integrity
- **Command-line interface** with comprehensive options
- **Automatic output file naming** based on input filename

## Installation

### From Wheel Distribution

```bash
pip install seestar_tbl_average-1.0.0-py3-none-any.whl
```

### From Source

```bash
git clone <repository-url>
cd seestar-tbl-average
pip install -e .
```

## Usage

### Command Line Interface

After installation, you can use the `seestar-tbl-average` command:

```bash
# Use default tbl/Table.tbl file
seestar-tbl-average

# Specify a custom input file
seestar-tbl-average data.tbl

# Use absolute path
seestar-tbl-average /path/to/mydata.tbl

# Customize processing parameters
seestar-tbl-average data.tbl --batch-size 10 --sigma-threshold 2.5 --outlier-column flux_column
```

### Python Module Usage

```python
from seestar_tbl_average import process_tbl_file

# Process a file with default settings
success, output_file, stats = process_tbl_file('data.tbl')

# Process with custom parameters
success, output_file, stats = process_tbl_file(
    input_file='data.tbl',
    batch_size=10,
    sigma_threshold=2.5,
    outlier_column='rel_flux_T1_n'
)

if success:
    print(f"Output saved to: {output_file}")
    print(f"Reduction factor: {stats['reduction_factor']:.2f}x")
```

## Command Line Options

- `input_file` (positional): Path to the input .tbl file
- `--batch-size`: Number of rows per batch for averaging (default: 5)
- `--sigma-threshold`: Standard deviation threshold for outlier removal (default: 3.0)
- `--outlier-column`: Column name to check for outliers (default: 'rel_flux_T1_n')

## How It Works

1. **Data Loading**: Reads tab-separated .tbl files using pandas
2. **Outlier Removal**: Identifies and removes outliers based on standard deviation
3. **Timestamp Detection**: Automatically identifies astronomical timestamp columns (UTC, BJD, HJD, JD, etc.)
4. **Batch Averaging**: Averages numerical data in configurable batch sizes
5. **Timestamp Preservation**: Retains timestamp values from the first row of each batch
6. **Output Generation**: Saves processed data with automatic filename generation

## Requirements

- Python >= 3.7
- pandas >= 1.3.0
- numpy >= 1.20.0

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
