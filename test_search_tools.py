"""
Simple test script to verify search tools work with real data
"""
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from competitor_agent.tools.search_tools import search_competitors, search_company_info

def test_search_tools():
    """Test the search tools with real data"""
    print("Testing Search Tools with Real Data")
    print("=" * 40)
    
    # Test API key availability
    api_key = os.getenv("GEMINI_API_KEY")
    print(f"API Key available: {api_key is not None}")
    
    if not api_key:
        print("Please set GEMINI_API_KEY in your .env file")
        return
    
    print("\n1. Testing search_competitors:")
    competitors = search_competitors("E2M Solutions", "White Label Digital Agency")
    print(f"   Found {len(competitors)} competitors")
    print("   Sample competitor:")
    if competitors:
        print(f"     Name: {competitors[0]['name']}")
        print(f"     URL: {competitors[0]['url']}")
        print(f"     Description: {competitors[0]['description'][:100]}...")
    
    print("\n2. Testing search_company_info:")
    company_info = search_company_info("E2M Solutions")
    print("   Company info:")
    for key, value in company_info.items():
        print(f"     {key}: {value}")

if __name__ == "__main__":
    test_search_tools()