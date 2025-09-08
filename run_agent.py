#!/usr/bin/env python3
"""
Simple script to run the competitor analysis agent
"""
import sys
import json
import os
from competitor_agent.enhanced_agent import CompetitorAnalysisAgent

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_agent.py <company_url>")
        print("Example: python run_agent.py https://www.nvidia.com/en-in/")
        return
    
    company_url = sys.argv[1]
    
    print(f"Running competitor analysis for: {company_url}")
    print("=" * 50)
    
    # Check if API key is set
    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY not found in environment variables!")
        print("Please set your Google API key in a .env file or environment variable.")
        return
    
    try:
        agent = CompetitorAnalysisAgent()
        result = agent.analyze(company_url)
        
        # Save to file
        output_file = "competitor_analysis_result.json"
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        
        print(f"Analysis complete! Results saved to {output_file}")
        
        # Print a summary
        if "error" in result:
            print(f"Error occurred: {result['error']}")
        elif "analysis" in result:
            print("Analysis completed with raw output")
        else:
            print("Analysis completed successfully!")
            if "company_details" in result:
                print(f"Company: {result['company_details'].get('name', 'Unknown')}")
                print(f"Industry: {result['company_details'].get('industry', 'Unknown')}")
                services = result['company_details'].get('products_services', [])
                print(f"Services: {', '.join(services[:3])}{'...' if len(services) > 3 else ''}")
    
    except Exception as e:
        print(f"Failed to run analysis: {str(e)}")
        return

if __name__ == "__main__":
    main()