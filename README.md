# PDF Resume Parser

A Python application that processes PDF resumes from a folder, extracts both raw text and structured data, and stores everything in a SQLite database with query capabilities.

## Features

- **PDF Text Extraction**: Extracts text from PDF files using `pdfplumber`
- **Structured Data Parsing**: Automatically extracts name, email, phone, skills, experience, and education
- **Text File Output**: Saves extracted text to individual `.txt` files
- **SQLite Database**: Stores all data with append/update functionality
- **Error Logging**: Comprehensive logging with progress reporting
- **Query Interface**: Search, filter, and export resume data
- **Interactive Mode**: Command-line interface for easy data exploration

## Project Structure

```
hr-resume-filter/
├── resume/                  # Input folder for PDF resumes
├── extracted_text/          # Output folder for .txt files
├── resume_processor.py      # Main processing script
├── database.py              # Database operations
├── query_resumes.py         # Query/view stored data
├── resumes.db              # SQLite database (created at runtime)
├── requirements.txt         # Python dependencies
├── processing.log          # Processing log file
└── README.md               # This file
```

## Installation

1. **Clone or download the project**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. Process PDF Resumes

Place your PDF resume files in the `resume/` folder, then run:

```bash
python resume_processor.py
```

This will:
- Extract text from all PDFs in the `resume/` folder
- Save raw text to `extracted_text/{filename}.txt`
- Parse structured data (name, email, phone, skills, etc.)
- Store everything in the SQLite database
- Show progress and results

### 2. Query and View Data

#### Interactive Mode (Recommended)
```bash
python query_resumes.py --interactive
```

#### Command Line Options
```bash
# List all resumes
python query_resumes.py list

# Search resumes
python query_resumes.py search "python developer"
python query_resumes.py search "john@email.com" --field email

# Filter by status
python query_resumes.py filter success
python query_resumes.py filter error

# Show detailed information
python query_resumes.py details 1

# Export to CSV
python query_resumes.py export --output my_resumes.csv

# Show statistics
python query_resumes.py stats
```

## Database Schema

The `resumes` table contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `id` | INTEGER | Primary key (auto-increment) |
| `filename` | TEXT | Original PDF filename (unique) |
| `raw_text` | TEXT | Full extracted text content |
| `name` | TEXT | Extracted name |
| `email` | TEXT | Extracted email address |
| `phone` | TEXT | Extracted phone number |
| `skills` | TEXT | Extracted skills (comma-separated) |
| `experience` | TEXT | Extracted work experience |
| `education` | TEXT | Extracted education information |
| `processed_date` | TIMESTAMP | Processing timestamp |
| `status` | TEXT | Processing status (success/error) |
| `error_message` | TEXT | Error details if processing failed |

## Data Extraction

The application uses regex patterns to extract structured data:

- **Email**: Standard email format validation
- **Phone**: Multiple phone number formats (US and international)
- **Name**: First substantial line that looks like a name
- **Skills**: Common technical skills and keywords
- **Experience**: Work experience sections
- **Education**: Education and qualification sections

## Error Handling

- Failed PDF processing is logged to `processing.log`
- Error details are stored in the database
- Processing continues even if individual files fail
- Progress is shown with success/error counts

## Examples

### Processing Resumes
```bash
$ python resume_processor.py
Found 5 PDF files to process
Processing PDFs: 100%|██████████| 5/5 [00:02<00:00,  2.1it/s]

Processing Results:
Total files: 5
Successful: 4
Errors: 1

Database Statistics:
Success: 4
Error: 1
Total: 5
```

### Querying Data
```bash
$ python query_resumes.py --interactive

Resume Query Tool - Interactive Mode
========================================

Available commands:
1. list - List all resumes
2. search <keyword> [field] - Search resumes
3. filter <status> - Filter by status
4. details <id> - Show resume details
5. export [filename] - Export to CSV
6. stats - Show statistics
7. quit - Exit

Enter command: list
```

## Troubleshooting

### Common Issues

1. **No PDFs found**: Ensure PDF files are in the `resume/` folder
2. **Permission errors**: Check file permissions for the output folders
3. **Database locked**: Close any other applications using the database
4. **Empty text extraction**: Some PDFs may be image-based and require OCR

### Log Files

- `processing.log`: Contains detailed processing logs
- Console output: Shows progress and summary information

## Dependencies

- `pdfplumber`: PDF text extraction
- `tqdm`: Progress bars
- `tabulate`: Formatted table output
- `sqlite3`: Database operations (built-in)

## License

This project is open source and available under the MIT License.
