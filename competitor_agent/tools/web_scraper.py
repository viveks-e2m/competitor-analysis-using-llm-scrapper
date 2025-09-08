"""
Web scraping tools for competitor analysis
"""
import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, List
import re
from urllib.parse import urljoin, urlparse

def scrape_website_info(url: str) -> Dict[str, Any]:
    """
    Scrape basic information from a company website
    
    Args:
        url (str): The URL of the company website
        
    Returns:
        Dict[str, Any]: Extracted company information
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title
        title = soup.find('title')
        title_text = title.get_text().strip() if title else ""
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        description = meta_desc.get('content', '').strip() if meta_desc else ""
        
        # Extract keywords
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        keywords = meta_keywords.get('content', '').strip() if meta_keywords else ""
        
        # Extract text content for analysis
        paragraphs = soup.find_all('p')
        text_content = ' '.join([p.get_text().strip() for p in paragraphs[:10]])  # First 10 paragraphs
        
        return {
            "url": url,
            "title": title_text,
            "description": description,
            "keywords": keywords,
            "text_content": text_content[:1000]  # Limit to first 1000 characters
        }
    except Exception as e:
        return {
            "url": url,
            "error": f"Failed to scrape website: {str(e)}"
        }

def extract_social_links(url: str) -> Dict[str, str]:
    """
    Extract social media links from a website
    
    Args:
        url (str): The URL of the company website
        
    Returns:
        Dict[str, str]: Dictionary of social media links
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        social_links = {}
        social_patterns = {
            'linkedin': r'linkedin\.com/company/',
            'twitter': r'twitter\.com/',
            'facebook': r'facebook\.com/',
            'instagram': r'instagram\.com/',
            'youtube': r'youtube\.com/'
        }
        
        # Find all links
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link['href']
            for platform, pattern in social_patterns.items():
                if re.search(pattern, href, re.IGNORECASE):
                    # Convert relative URLs to absolute
                    absolute_url = urljoin(url, href)
                    social_links[platform] = absolute_url
                    break
        
        return social_links
    except Exception as e:
        return {
            "error": f"Failed to extract social links: {str(e)}"
        }

def extract_contact_info(url: str) -> Dict[str, Any]:
    """
    Extract contact information from a website
    
    Args:
        url (str): The URL of the company website
        
    Returns:
        Dict[str, Any]: Contact information
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract emails using regex - more specific pattern to avoid false positives
        email_pattern = r'\b[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,}\b'
        emails = list(set(re.findall(email_pattern, str(soup))))
        
        # Filter out likely false positives (image files, etc.)
        filtered_emails = []
        for email in emails:
            # Skip if it looks like an image filename or other non-email pattern
            if not any(ext in email.lower() for ext in ['.jpg', '.png', '.gif', '.jpeg', '.svg', '.webp']):
                filtered_emails.append(email)
        
        # Extract phone numbers (US format)
        phone_pattern = r'(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}'
        phones = list(set(re.findall(phone_pattern, str(soup))))
        
        return {
            "emails": filtered_emails[:5],  # Limit to first 5 emails
            "phones": phones[:5]   # Limit to first 5 phone numbers
        }
    except Exception as e:
        return {
            "error": f"Failed to extract contact info: {str(e)}"
        }