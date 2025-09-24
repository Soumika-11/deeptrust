import cv2
import numpy as np
import pytesseract
from pyzbar import pyzbar
from PIL import Image

def process_image(image_path):
    qr_content = extract_qr_from_image(image_path)
    document_content = extract_text_from_image(image_path)
    return qr_content, document_content

def extract_qr_from_image(image_path):
    image = cv2.imread(image_path)
    
    qr_codes = pyzbar.decode(image)
    if qr_codes:
        return qr_codes[0].data.decode('utf-8')
    
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    qr_codes = pyzbar.decode(gray)
    if qr_codes:
        return qr_codes[0].data.decode('utf-8')
    
    return None

def extract_text_from_image(image_path):
    image = Image.open(image_path)
    
    gray_image = image.convert('L')
    
    enhanced_image = enhance_image_for_ocr(np.array(gray_image))
    
    text = pytesseract.image_to_string(enhanced_image, config='--psm 6')
    
    return text.strip()

def enhance_image_for_ocr(image):
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    
    blurred = cv2.GaussianBlur(enhanced, (1, 1), 0)
    
    return blurred