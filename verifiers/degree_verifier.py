import re
import json
from difflib import SequenceMatcher
from Levenshtein import distance as levenshtein_distance

def verify_degree(qr_content, document_content):
    if not qr_content:
        return {
            'is_verified': False,
            'confidence': 0.0,
            'message': 'No QR code found in document'
        }
    
    if not document_content:
        return {
            'is_verified': False,
            'confidence': 0.0,
            'message': 'No text content found in document'
        }
    
    qr_data = parse_qr_content(qr_content)
    document_data = parse_document_content(document_content)
    
    similarity_score = calculate_similarity(qr_data, document_data)
    
    is_verified = similarity_score >= 0.75
    confidence = round(similarity_score * 100, 2)
    
    message = generate_verification_message(is_verified, confidence, qr_data, document_data)
    
    return {
        'is_verified': is_verified,
        'confidence': confidence,
        'message': message
    }

def parse_qr_content(qr_content):
    try:
        if qr_content.startswith('{') and qr_content.endswith('}'):
            return json.loads(qr_content)
    except json.JSONDecodeError:
        pass
    
    data = {}
    lines = qr_content.split('\n')
    
    for line in lines:
        if ':' in line:
            key, value = line.split(':', 1)
            data[key.strip().lower()] = value.strip()
    
    return extract_key_info(qr_content, data)

def parse_document_content(document_content):
    data = {}
    
    name_patterns = [
        r'name[:\s]+([a-zA-Z\s]+)',
        r'student[:\s]+([a-zA-Z\s]+)',
        r'this is to certify that[:\s]+([a-zA-Z\s]+)'
    ]
    
    degree_patterns = [
        r'degree[:\s]+([a-zA-Z\s]+)',
        r'bachelor[:\s]+([a-zA-Z\s]+)',
        r'master[:\s]+([a-zA-Z\s]+)',
        r'diploma[:\s]+([a-zA-Z\s]+)'
    ]
    
    institution_patterns = [
        r'university[:\s]+([a-zA-Z\s]+)',
        r'college[:\s]+([a-zA-Z\s]+)',
        r'institute[:\s]+([a-zA-Z\s]+)'
    ]
    
    date_patterns = [
        r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})',
        r'(\d{4}[\/\-]\d{1,2}[\/\-]\d{1,2})',
        r'(\b\d{4}\b)'
    ]
    
    data.update(extract_patterns(document_content, 'name', name_patterns))
    data.update(extract_patterns(document_content, 'degree', degree_patterns))
    data.update(extract_patterns(document_content, 'institution', institution_patterns))
    data.update(extract_patterns(document_content, 'date', date_patterns))
    
    return data

def extract_key_info(content, existing_data):
    content_lower = content.lower()
    
    if not existing_data.get('name'):
        name_match = re.search(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', content)
        if name_match:
            existing_data['name'] = name_match.group()
    
    if not existing_data.get('degree'):
        degree_keywords = ['bachelor', 'master', 'phd', 'diploma', 'certificate']
        for keyword in degree_keywords:
            if keyword in content_lower:
                existing_data['degree'] = keyword
                break
    
    if not existing_data.get('year'):
        year_match = re.search(r'\b20\d{2}\b', content)
        if year_match:
            existing_data['year'] = year_match.group()
    
    return existing_data

def extract_patterns(text, field_type, patterns):
    data = {}
    text_lower = text.lower()
    
    for pattern in patterns:
        match = re.search(pattern, text_lower, re.IGNORECASE)
        if match:
            data[field_type] = match.group(1).strip()
            break
    
    return data

def calculate_similarity(qr_data, document_data):
    if not qr_data or not document_data:
        return 0.0
    
    scores = []
    
    common_fields = ['name', 'degree', 'institution', 'year', 'date']
    
    for field in common_fields:
        qr_value = str(qr_data.get(field, '')).lower().strip()
        doc_value = str(document_data.get(field, '')).lower().strip()
        
        if qr_value and doc_value:
            similarity = calculate_text_similarity(qr_value, doc_value)
            scores.append(similarity)
    
    if not scores:
        return 0.0
    
    return sum(scores) / len(scores)

def calculate_text_similarity(text1, text2):
    if not text1 or not text2:
        return 0.0
    
    sequence_similarity = SequenceMatcher(None, text1, text2).ratio()
    
    max_len = max(len(text1), len(text2))
    levenshtein_similarity = 1 - (levenshtein_distance(text1, text2) / max_len)
    
    return (sequence_similarity + levenshtein_similarity) / 2

def generate_verification_message(is_verified, confidence, qr_data, document_data):
    if is_verified:
        return f"Degree is VERIFIED (Confidence: {confidence}%)"
    else:
        return f"Degree is FAKE or UNVERIFIED (Confidence: {confidence}%)"