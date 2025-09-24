# DeepTrust - Degree Verification API

An efficient API for verifying the authenticity of academic degrees by extracting and comparing QR code content with document text using OCR technology.

## Features

- Process PDF and image files (PNG, JPG, JPEG, GIF, BMP, TIFF)
- Extract QR codes using computer vision
- Perform OCR to extract document text
- Compare QR content with document content for verification
- Return verification status with confidence score

## Installation

```bash
pip install -r requirements.txt
```

## System Requirements

- Python 3.8+
- Tesseract OCR (install separately)

### Install Tesseract OCR

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

## Usage

### Start the API server:
```bash
python app.py
```

### API Endpoints

#### POST /verify-degree
Upload a PDF or image file for degree verification.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- File: PDF or image file

**Response:**
```json
{
    "is_verified": true,
    "confidence": 85.67,
    "message": "Degree is VERIFIED (Confidence: 85.67%)"
}
```

#### GET /health
Check API health status.

## File Structure

```
deeptrust/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── processors/
│   ├── pdf_processor.py       # PDF processing functions
│   └── image_processor.py     # Image processing functions
├── verifiers/
│   └── degree_verifier.py     # Verification logic
└── uploads/                   # Temporary file storage
```

## How It Works

1. **File Upload**: Accept PDF or image files through REST API
2. **QR Code Extraction**: Use pyzbar and OpenCV to detect and decode QR codes
3. **OCR Text Extraction**: Use Tesseract OCR to extract text from documents
4. **Content Comparison**: Compare QR code data with document content using similarity algorithms
5. **Verification**: Return verification result with confidence score

## Security Features

- File type validation
- File size limits (16MB max)
- Secure filename handling
- Automatic cleanup of uploaded files