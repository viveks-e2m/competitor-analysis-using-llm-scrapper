"""
Test script for the competitor analysis agent
"""
from typing import Any,Dict


import json
from competitor_agent.enhanced_agent import CompetitorAnalysisAgent

def test_agent():
    """Test the competitor analysis agent with a sample URL"""
    print("Testing Competitor Analysis Agent")
    print("=" * 50)
    
    # Create agent instance
    agent = CompetitorAnalysisAgent()
    
    # Test with NVIDIA website
    test_url = "https://www.webearl.com/"
    print(f"Analyzing: {test_url}")
    
    # Run analysis
    result: Dict[str, Any] = agent.analyze(company_url=test_url)
    
    # Save result
    with open("test_result.json", "w") as f:
        json.dump(result, f, indent=2)
    
    # Print summary
    print("\nResults Summary:")
    print("-" * 20)
    
    if "error" in result:
        print(f"Error: {result['error']}")
    elif "analysis" in result:
        print("Raw analysis output received")
        print(f"Output length: {len(result['analysis'])} characters")
    else:
        print("Structured analysis completed!")
        print(f"Company: {result['company_details']['name']}")
        print(f"Industry: {result['company_details']['industry']}")
        print(f"Scope: {result['company_details']['scope_level']}")
        
        # Count competitors
        global_competitors = result['competitors']['global']
        regional_competitors = result['competitors']['regional_business']
        
        global_count = sum(len(comps) for comps in global_competitors.values())
        regional_count = sum(len(comps) for comps in regional_competitors.values())
        
        print(f"Global competitors found: {global_count}")
        print(f"Regional competitors found: {regional_count}")

if __name__ == "__main__":
    test_agent()