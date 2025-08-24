# PDF Outline Extractor

A modern web application that extracts structured outlines and headings from PDF documents using advanced text analysis and font detection algorithms.

## Features

- **Smart Heading Detection**: Automatically identifies document headings based on font size, weight, and positioning
- **Multi-level Hierarchy**: Categorizes headings into H1, H2, H3, and H4 levels
- **Beautiful Web Interface**: Modern, responsive UI with drag-and-drop file upload
- **Real-time Processing**: Instant PDF analysis with detailed results
- **Print Support**: Generate printable outlines of extracted content
- **Multi-language Support**: Handles various languages including CJK characters
- **Smart Filtering**: Removes noise and identifies meaningful headings

## How It Works

The application uses PyMuPDF (fitz) to analyze PDF documents and extract:
- Document title from the first page
- Hierarchical headings based on font characteristics
- Page numbers for each heading
- Content structure analysis

The algorithm considers:
- Font size differences to determine heading levels
- Bold text detection
- Text positioning and margins
- Content length and quality filtering
- Duplicate removal and noise reduction

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Pdf_outline_extractor
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Open your browser and navigate to `http://localhost:5000`

## Usage

1. **Upload PDF**: Drag and drop a PDF file or click to browse
2. **Processing**: The app will analyze the PDF and extract the structure
3. **View Results**: See the document title, total pages, and hierarchical outline
4. **Print**: Generate a printable version of the extracted outline

## Project Structure

```
Pdf_outline_extractor/
├── app.py                 # Main Flask application
├── templates/
│   └── index.html        # Web interface template
├── uploads/              # Temporary file storage
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Dependencies

- **Flask**: Web framework for the application
- **PyMuPDF**: PDF processing and text extraction
- **Werkzeug**: File handling utilities

## Technical Details

- **File Size Limit**: 16MB maximum PDF size
- **Supported Formats**: PDF files only
- **Processing**: Real-time analysis with automatic cleanup
- **Security**: Secure filename handling and temporary file management

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.
