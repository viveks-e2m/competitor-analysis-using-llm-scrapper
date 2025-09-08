"""
Data validation and processing tools for competitor analysis
"""
import re
from typing import Dict, Any, List, Union
from urllib.parse import urlparse

def validate_url(url: str) -> bool:
    """
    Validate if a string is a proper URL
    
    Args:
        url (str): URL to validate
        
    Returns:
        bool: True if valid URL, False otherwise
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def validate_email(email: str) -> bool:
    """
    Validate if a string is a proper email address
    
    Args:
        email (str): Email to validate
        
    Returns:
        bool: True if valid email, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def clean_company_name(name: str) -> str:
    """
    Clean and standardize company name
    
    Args:
        name (str): Company name to clean
        
    Returns:
        str: Cleaned company name
    """
    # Remove extra whitespace
    name = re.sub(r'\s+', ' ', name.strip())
    
    # Remove common suffixes for comparison
    suffixes = ['Inc', 'Inc.', 'LLC', 'Ltd', 'Corporation', 'Corp', 'Corp.', 'Company', 'Co', 'Co.']
    for suffix in suffixes:
        pattern = r'\b' + re.escape(suffix) + r'\.?'
        name = re.sub(pattern, '', name, flags=re.IGNORECASE)
    
    return name.strip()

def format_revenue(revenue: str) -> str:
    """
    Format revenue string to standard format
    
    Args:
        revenue (str): Revenue string to format
        
    Returns:
        str: Formatted revenue string
    """
    # Remove non-numeric characters except for M, B, K
    revenue = re.sub(r'[^\d.MBKB]', '', revenue.upper())
    
    # Standardize million/billion representations
    revenue = re.sub(r'M$', 'M', revenue)
    revenue = re.sub(r'B$', 'B', revenue)
    
    return revenue

def validate_competitor_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate and clean competitor data
    
    Args:
        data (Dict[str, Any]): Competitor data to validate
        
    Returns:
        Dict[str, Any]: Validated and cleaned data
    """
    validated_data = {}
    
    # Validate company name
    if 'name' in data and data['name']:
        validated_data['name'] = str(data['name']).strip()
    
    # Validate URL
    if 'url' in data and data['url']:
        url = str(data['url']).strip()
        if validate_url(url):
            validated_data['url'] = url
    
    # Validate revenue
    if 'revenue' in data and data['revenue']:
        validated_data['revenue'] = format_revenue(str(data['revenue']))
    
    # Validate operating areas
    if 'areas' in data and data['areas']:
        if isinstance(data['areas'], list):
            validated_data['areas'] = [str(area).strip() for area in data['areas'] if area]
        else:
            validated_data['areas'] = str(data['areas']).strip()
    
    # Copy other fields
    for key, value in data.items():
        if key not in validated_data and value is not None:
            validated_data[key] = value
    
    return validated_data