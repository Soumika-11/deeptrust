#!/usr/bin/env python3
"""
Test script to verify QR code detection in PDFs
"""

import os
import sys
import logging
from processors.pdf_processor import process_pdf

# Configure logging to see debug output
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

def test_pdf_processing(pdf_path):
    """
    Test QR detection on a specific PDF file
    """
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file not found: {pdf_path}")
        return False
    
    print(f"\n=== Testing QR Detection on: {pdf_path} ===")
    
    try:
        qr_content, document_content = process_pdf(pdf_path)
        
        print(f"\n--- Results ---")
        print(f"QR Content Found: {'Yes' if qr_content else 'No'}")
        if qr_content:
            print(f"QR Content: {qr_content}")
        
        print(f"Document Text Found: {'Yes' if document_content else 'No'}")
        if document_content:
            print(f"Document Text Length: {len(document_content)} characters")
            print(f"First 200 characters: {document_content[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"Error processing PDF: {str(e)}")
        return False

def main():
    """
    Main test function
    """
    if len(sys.argv) < 2:
        print("Usage: python test_qr_detection.py <pdf_file_path>")
        print("Example: python test_qr_detection.py uploads/sample_degree.pdf")
        return
    
    pdf_path = sys.argv[1]
    
    # Make path absolute if it's relative
    if not os.path.isabs(pdf_path):
        pdf_path = os.path.join(os.getcwd(), pdf_path)
    
    success = test_pdf_processing(pdf_path)
    
    if success:
        print("\n✅ Test completed successfully")
    else:
        print("\n❌ Test failed")
        sys.exit(1)

if __name__ == "__main__":
    main()