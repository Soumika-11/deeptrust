import fitz
import cv2
import numpy as np
import pytesseract
from pyzbar import pyzbar
from pdf2image import convert_from_path
from PIL import Image, ImageEnhance
import tempfile
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def process_pdf(pdf_path):
    """
    Process PDF to extract QR code and document content
    """
    logger.info(f"Processing PDF: {pdf_path}")
    
    try:
        # Check if file exists
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Extract QR content with enhanced detection
        logger.info("Starting QR extraction...")
        qr_content = extract_qr_from_pdf(pdf_path)
        
        if qr_content:
            logger.info(f"Successfully extracted QR content: {qr_content[:100]}...")
        else:
            logger.warning("No QR code found in PDF")
        
        # Extract document text
        logger.info("Starting text extraction...")
        document_content = extract_text_from_pdf(pdf_path)
        
        if document_content:
            logger.info(f"Successfully extracted text content ({len(document_content)} characters)")
        else:
            logger.warning("No text content extracted from PDF")
        
        return qr_content, document_content
        
    except Exception as e:
        logger.error(f"Error processing PDF {pdf_path}: {str(e)}")
        raise

def extract_qr_from_pdf(pdf_path):
    """
    Enhanced QR code extraction from PDF with multiple detection methods
    """
    try:
        # Try multiple DPI settings for better quality
        dpi_settings = [600, 450, 300, 150]
        
        for dpi in dpi_settings:
            logger.info(f"Trying QR extraction with DPI: {dpi}")
            images = convert_from_path(pdf_path, dpi=dpi)
            
            for page_num, image in enumerate(images):
                logger.info(f"Processing page {page_num + 1}")
                
                # Try multiple image processing approaches
                qr_content = _try_multiple_qr_detection_methods(image)
                if qr_content:
                    logger.info(f"QR code found on page {page_num + 1} with DPI {dpi}")
                    return qr_content
        
        logger.warning("No QR codes found in PDF")
        return None
        
    except Exception as e:
        logger.error(f"Error extracting QR from PDF: {str(e)}")
        return None

def _try_multiple_qr_detection_methods(image, debug=False):
    """
    Try multiple QR detection methods on a single image
    """
    # Convert PIL image to OpenCV format
    image_array = np.array(image)
    image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
    
    # Method 1: Direct pyzbar detection on original image
    logger.debug("Trying pyzbar on original BGR image")
    qr_codes = pyzbar.decode(image_bgr)
    if qr_codes:
        logger.info("QR code found using pyzbar on original image")
        return qr_codes[0].data.decode('utf-8')
    
    # Method 2: Convert to grayscale and try again
    logger.debug("Trying pyzbar on grayscale image")
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    qr_codes = pyzbar.decode(gray)
    if qr_codes:
        logger.info("QR code found using pyzbar on grayscale image")
        return qr_codes[0].data.decode('utf-8')
    
    # Method 3: Enhanced preprocessing
    logger.debug("Trying enhanced image processing methods")
    enhanced_images = _enhance_image_for_qr_detection(image_bgr)
    
    for idx, enhanced_img in enumerate(enhanced_images):
        # Try pyzbar first
        qr_codes = pyzbar.decode(enhanced_img)
        if qr_codes:
            logger.info(f"QR code found using pyzbar on enhanced image #{idx}")
            return qr_codes[0].data.decode('utf-8')
        
        # Try OpenCV QRCodeDetector as backup
        try:
            detector = cv2.QRCodeDetector()
            data, vertices, _ = detector.detectAndDecode(enhanced_img)
            if data and data.strip():
                logger.info(f"QR code found using OpenCV detector on enhanced image #{idx}")
                return data.strip()
        except Exception as e:
            logger.debug(f"OpenCV QR detector failed on enhanced image #{idx}: {str(e)}")
            continue
    
    logger.debug("No QR code found with any detection method")
    return None

def _enhance_image_for_qr_detection(image):
    """
    Apply various image enhancement techniques to improve QR detection
    """
    enhanced_images = []
    
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # 1. Original grayscale
    enhanced_images.append(gray)
    
    # 2. Contrast enhancement using CLAHE
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    clahe_enhanced = clahe.apply(gray)
    enhanced_images.append(clahe_enhanced)
    
    # 3. Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    enhanced_images.append(blurred)
    
    # 4. Binary threshold (Otsu's method)
    _, binary_otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    enhanced_images.append(binary_otsu)
    
    # 5. Adaptive threshold
    adaptive_thresh = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )
    enhanced_images.append(adaptive_thresh)
    
    # 6. Morphological operations to clean up
    kernel = np.ones((3, 3), np.uint8)
    morphed = cv2.morphologyEx(binary_otsu, cv2.MORPH_CLOSE, kernel)
    enhanced_images.append(morphed)
    
    # 7. Edge detection and dilation
    edges = cv2.Canny(gray, 50, 150)
    dilated_edges = cv2.dilate(edges, kernel, iterations=1)
    enhanced_images.append(dilated_edges)
    
    # 8. Histogram equalization
    hist_eq = cv2.equalizeHist(gray)
    enhanced_images.append(hist_eq)
    
    # 9. Try different rotation angles (in case QR is rotated)
    for angle in [-90, -45, -15, 15, 45, 90]:
        rotated = _rotate_image(gray, angle)
        if rotated is not None:
            enhanced_images.append(rotated)
    
    return enhanced_images

def _rotate_image(image, angle):
    """
    Rotate image by given angle
    """
    try:
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, rotation_matrix, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return rotated
    except:
        return None

def extract_text_from_pdf(pdf_path):
    """
    Extract text content from PDF using PyMuPDF (fitz)
    """
    try:
        doc = fitz.open(pdf_path)
        full_text = ""
        
        for page_num in range(len(doc)):
            try:
                page = doc.load_page(page_num)
                page_text = page.get_text()
                full_text += page_text + "\n"
                logger.debug(f"Extracted text from page {page_num + 1}: {len(page_text)} characters")
            except Exception as e:
                logger.warning(f"Error extracting text from page {page_num + 1}: {str(e)}")
                continue
        
        doc.close()
        
        # Clean up the text
        cleaned_text = full_text.strip()
        if not cleaned_text:
            logger.warning("No text could be extracted from PDF")
        
        return cleaned_text
        
    except Exception as e:
        logger.error(f"Error opening or processing PDF for text extraction: {str(e)}")
        return ""