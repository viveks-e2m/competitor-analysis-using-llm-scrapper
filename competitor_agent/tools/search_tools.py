"""
Search tools for competitor analysis
"""
from typing import List, Dict, Any
import requests
from urllib.parse import quote_plus
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI

# Initialize the LLM for search tools
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=API_KEY)
else:
    llm = None

def search_competitors(company_name: str, industry: str, location: str = "") -> List[Dict[str, Any]]:
    """
    Search for competitors using Gemini AI to find real competitor data
    
    Args:
        company_name (str): Name of the company
        industry (str): Industry of the company
        location (str): Geographic location filter (optional)
        
    Returns:
        List[Dict[str, Any]]: List of potential competitors with real data
    """
    # Handle None location by converting to empty string
    if location is None:
        location = ""
    
    # If we don't have an API key, fall back to simulated data
    if not llm:
        search_queries = [
            f"{company_name} competitors {industry}",
            f"{industry} companies similar to {company_name}",
            f"top {industry} companies {location}".strip(),
            f"{company_name} alternatives {industry}"
        ]
        
        competitors = []
        for query in search_queries:
            competitors.extend([
                {
                    "name": f"Competitor for {company_name}",
                    "query": query,
                    "simulated": True
                }
            ])
        return competitors
    
    # Use Gemini to find real competitors
    try:
        prompt = f"""
        Find real competitors for {company_name} in the {industry} industry.
        {"Location focus: " + location if location else ""}
        
        Provide a list of 3-5 real companies that are actual competitors.
        For each competitor, include:
        - Company name
        - Website URL
        - Brief description of what they do
        - Their main differentiators
        
        Format your response as a JSON array of objects with these fields:
        [
            {{
                "name": "Company Name",
                "url": "https://www.company.com",
                "description": "Brief description",
                "differentiators": "What makes them unique"
            }}
        ]
        
        Only return valid JSON, nothing else.
        """
        
        response = llm.invoke(prompt)
        content = response.content.strip()
        
        # Try to parse as JSON
        try:
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            competitors = json.loads(content)
            return competitors
        except json.JSONDecodeError:
            # If JSON parsing fails, return structured data based on the text
            return _extract_competitors_from_text(content, company_name, industry)
            
    except Exception as e:
        # Fallback to simulated data if there's an error
        search_queries = [
            f"{company_name} competitors {industry}",
            f"{industry} companies similar to {company_name}",
            f"top {industry} companies {location}".strip(),
            f"{company_name} alternatives {industry}"
        ]
        
        competitors = []
        for query in search_queries:
            competitors.extend([
                {
                    "name": f"Competitor for {company_name}",
                    "query": query,
                    "simulated": True,
                    "error": str(e)
                }
            ])
        return competitors

def _extract_competitors_from_text(text: str, company_name: str, industry: str) -> List[Dict[str, Any]]:
    """
    Extract competitor information from unstructured text
    
    Args:
        text (str): Text response from LLM
        company_name (str): Name of the company
        industry (str): Industry of the company
        
    Returns:
        List[Dict[str, Any]]: List of competitors
    """
    # Simple extraction - in a real implementation, you might use more sophisticated NLP
    lines = text.split('\n')
    competitors = []
    
    for line in lines:
        if company_name.lower() not in line.lower() and len(line.strip()) > 10:
            # This is a heuristic - you'd want a more sophisticated approach in production
            competitors.append({
                "name": line.strip()[:50],  # First 50 characters as name
                "url": f"https://www.{line.strip().lower().replace(' ', '')}.com",
                "description": f"Competitor in {industry}",
                "differentiators": "Extracted from search results",
                "extracted": True
            })
            
            if len(competitors) >= 5:  # Limit to 5 competitors
                break
    
    return competitors if competitors else [{
        "name": f"Competitor for {company_name}",
        "url": "https://www.example.com",
        "description": f"Generic competitor in {industry}",
        "differentiators": "Standard competitor profile",
        "fallback": True
    }]

def search_company_info(company_name: str) -> Dict[str, Any]:
    """
    Search for detailed company information using Gemini AI
    
    Args:
        company_name (str): Name of the company
        
    Returns:
        Dict[str, Any]: Company information
    """
    # If we don't have an API key, fall back to simulated data
    if not llm:
        return {
            "name": company_name,
            "description": f"Information about {company_name}",
            "industry": "Technology",
            "employees": "1000-5000",
            "founded": "2010",
            "simulated": True
        }
    
    # Use Gemini to get real company information
    try:
        prompt = f"""
        Provide detailed information about {company_name} as a company.
        
        Include the following information:
        - Company description (what they do)
        - Industry/sector
        - Approximate number of employees
        - Year founded (if known)
        - Headquarters location (if known)
        
        Format your response as a JSON object with these fields:
        {{
            "name": "{company_name}",
            "description": "Company description",
            "industry": "Industry name",
            "employees": "Employee count or range",
            "founded": "Year or 'Unknown'",
            "headquarters": "Location or 'Unknown'"
        }}
        
        Only return valid JSON, nothing else.
        """
        
        response = llm.invoke(prompt)
        content = response.content.strip()
        
        # Try to parse as JSON
        try:
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            company_info = json.loads(content)
            return company_info
        except json.JSONDecodeError:
            # If JSON parsing fails, create structured data from the text
            return _extract_company_info_from_text(content, company_name)
            
    except Exception as e:
        # Fallback to simulated data if there's an error
        return {
            "name": company_name,
            "description": f"Information about {company_name}",
            "industry": "Technology",
            "employees": "1000-5000",
            "founded": "2010",
            "error": str(e),
            "simulated": True
        }

def _extract_company_info_from_text(text: str, company_name: str) -> Dict[str, Any]:
    """
    Extract company information from unstructured text
    
    Args:
        text (str): Text response from LLM
        company_name (str): Name of the company
        
    Returns:
        Dict[str, Any]: Company information
    """
    # Simple extraction - in a real implementation, you might use more sophisticated NLP
    return {
        "name": company_name,
        "description": text[:200] if text else f"Information about {company_name}",
        "industry": "Technology",
        "employees": "Unknown",
        "founded": "Unknown",
        "headquarters": "Unknown",
        "extracted": True
    }