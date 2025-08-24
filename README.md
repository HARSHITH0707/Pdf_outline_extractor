# PDF Outline Extractor

## Project Overview

This project extracts structured outlines and content from PDF files and generates organized JSON outputs. It's designed to process PDFs and extract hierarchical information including headings, subheadings, and content sections.

The system uses PyMuPDF (fitz) for PDF parsing and provides both Docker and direct Python execution options for flexibility.

---

## How It Works

### Approach
1. **PDF Parsing**: Uses PyMuPDF to read and parse PDF documents
2. **Content Extraction**: Identifies headings, subheadings, and content blocks based on font sizes and formatting
3. **Structure Analysis**: Builds a hierarchical outline structure from the extracted content
4. **JSON Generation**: Outputs structured data in JSON format for easy consumption and analysis

### Key Features
- Automatic heading detection based on font characteristics
- Hierarchical outline generation
- Content extraction with proper formatting
- Batch processing of multiple PDFs
- Configurable output schemas

---

## Prerequisites

1. **Git**
   - Download and install from: https://git-scm.com/downloads
   - Verify installation:
     ```sh
     git --version
     ```

2. **Docker** (Recommended for easy setup)
   - Download and install Docker Desktop:
     - Windows/Mac: https://www.docker.com/products/docker-desktop
     - Linux: https://docs.docker.com/engine/install/
   - Start Docker Desktop and ensure Docker is running
   - Verify installation:
     ```sh
     docker --version
     ```

3. **Python 3.10+** (Alternative to Docker)
   - Download: https://www.python.org/downloads/
   - Install required packages:
     ```sh
     pip install -r requirements.txt
     ```

---

## Project Structure

```
Pdf_outline_extractor/
├── app.py                     # Main Flask web application
├── images/                    # Supporting diagrams and visual assets
├── sample_dataset/           # Dataset folder
│   ├── outputs/              # JSON files generated as outputs
│   ├── pdfs/                 # Input PDF files
│   └── schema/               # Output schema definition
│       └── output_schema.json
├── templates/                # HTML templates for web interface
│   └── index.html
├── uploads/                  # Temporary upload directory
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## How to Run

### Option 1: Web Interface (Recommended)

1. **Install dependencies**:
   ```sh
   pip install -r requirements.txt
   ```

2. **Run the Flask app**:
   ```sh
   python app.py
   ```

3. **Open your browser** and go to `http://localhost:5000`

4. **Upload PDF files** through the web interface and download the generated JSON outputs

### Option 2: Docker (Alternative)

1. **Build the Docker image**:
   ```sh
   docker build -t pdf-extractor .
   ```

2. **Run the container**:
   ```sh
   docker run -p 5000:5000 pdf-extractor
   ```

3. **Access the web interface** at `http://localhost:5000`

### Option 3: Command Line Processing

1. **Place your PDF files** in the `sample_dataset/pdfs/` directory

2. **Run the processing script**:
   ```sh
   python process_pdfs.py
   ```

3. **Check the outputs** in `sample_dataset/outputs/` directory

---

## Usage Examples

### Web Interface
- Upload single or multiple PDF files
- View processing progress
- Download individual JSON outputs or batch download all results
- Preview extracted outlines before downloading

### Command Line
- Process all PDFs in a directory at once
- Generate consistent output format
- Integrate with other scripts and workflows

---

## Output Format

The generated JSON files contain:
- **Document metadata**: Title, page count, processing timestamp
- **Outline structure**: Hierarchical headings and subheadings
- **Content sections**: Extracted text content organized by structure
- **Formatting information**: Font details, positioning, and styling

---

## Troubleshooting

### Common Issues
1. **Docker not running**: Ensure Docker Desktop is started
2. **Permission errors**: On Linux/Mac, try running with `sudo`
3. **Port conflicts**: Change the port in `app.py` if 5000 is already in use
4. **PDF parsing errors**: Ensure PDFs are not corrupted or password-protected

### Getting Help
- Check that all dependencies are installed: `pip list`
- Verify Python version: `python --version`
- Ensure PDF files are readable and not corrupted

---

## Contributing

1. Fork the repository
2. Create a new branch for your feature or bugfix
3. Commit your changes and push to your fork
4. Open a pull request

---

## License

This project uses [PyMuPDF](https://github.com/pymupdf/PyMuPDF), which is licensed under the BSD 2-Clause License.
