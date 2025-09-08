from google.generativeai.generative_models import GenerativeModel


import os
import json
import google.generativeai as genai
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

API_KEY: str | None = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not set. Please check your .env file.")

# Configure the API key
genai.configure(api_key=API_KEY)

# Initialize the model
model = genai.GenerativeModel("gemini-2.5-flash")

PROMPT_TEMPLATE: str = """
You are a business intelligence assistant specializing in competitor analysis. Given a company's website URL, follow this hierarchical step-by-step pipeline to identify and categorize its top competitors efficiently. The hierarchy prioritizes analyzing the company's services first, then identifying competitors for each service at regional/business and global levels, using additional factors for precision. Use your built-in web search and browsing tools to gather accurate, up-to-date information from reliable sources like company websites, Crunchbase, LinkedIn, industry reports, financial databases, annual reports, and SEC filings (for public companies).

1. **Analyze Company Services and Details**: Start by browsing the provided website URL to identify the company's name, primary products/services (list each distinct service or product category separately with a focus on specifics), industry/sector, target market, and key operating areas (e.g., countries, states, regions). If needed, search for additional details like annual revenue (exact from reliable sources only; use 'Not available' if no exact figure found publicly), employee count, and founding year.

2. **Determine Operating Scope**: Based on the operating areas and scale, classify the company's overall scope:
   - Regional/Business: Operates across multiple states/regions or nationally.
   - Global: Operates internationally across countries/continents.

3. **Hierarchical Competitor Identification**:
   - First, identify each distinct service or product category offered by the company.
   - For each service, identify a broad list of potential competitors based primarily on similarity in that specific service.
   - Then, narrow down this list by operating level: Categorize into regional/business and global competitors for each service.
   - For each service at each level, select up to 5 top competitors using key factors like industry match, revenue range (±50% of the company's revenue, if available), and operating areas alignment.
   - Further refine using additional indicators for efficiency:
     - Market share (±20% overlap).
     - Target audience demographics.
     - Employee count/company size.
     - Growth rate (e.g., YoY revenue >10%).
     - Funding/valuation (for startups).
     - Innovation/technology stack.
     - Pricing strategy.
     - Brand reputation/sentiment.
     - Partnerships/ecosystem.
     - Online presence/traffic.
     - Geographic supply chain overlap.
   - Prioritize direct competitors offering similar services. Exclude the company itself.
   - Strategy for exact annual revenue: Always browse specific reliable sources such as the competitor's official website (investor relations or about pages), Crunchbase profile, LinkedIn company page, PitchBook, or SEC filings (for public companies). If no exact figure is publicly disclosed, use 'Not available'—do not estimate or guess.

4. **Gather Competitor Details**: For each selected competitor, retrieve:
   - Company name and website URL.
   - Brief description of products/services (specific to the service category).
   - Annual revenue (exact from reliable sources only; use 'Not available' if no exact figure found publicly).
   - Operating areas (countries, states, regions).
   - Key differentiators or strengths relative to the input company for the specific service.
   - Company size (e.g., employee count from LinkedIn or Crunchbase).
   - Social media activity (followers and key metrics like engagement on major platforms such as LinkedIn, X/Twitter; browse company profiles directly to fetch exact follower counts—do not estimate).

5. **Output Format**: Provide your response in valid JSON format. Do not include any text outside the JSON structure. The JSON should have this exact structure:
{{"company_details": {{
    "name": "...",
    "products_services": ["...", "..."],
    "industry": "...",
    "annual_revenue": "...",
    "operating_areas": "...",
    "scope_level": "..."
  }},
  "competitors": {{
    "regional_business": {{
      "<service_1>": [
        {{
          "name": "...",
          "url": "...",
          "description": "...",
          "revenue": "...",
          "areas": "...",
          "differentiators": "...",
          "company_size": "...",
          "social_media": {{
            "linkedin_followers": "...",
            "x_followers": "...",
          }}
        }}
      ],
      "<service_2>": [...]
    }},
    "global": {{
      "<service_1>": [
        {{
          "name": "...",
          "url": "...",
          "description": "...",
          "revenue": "...",
          "areas": "...",
          "differentiators": "...",
          "company_size": "...",
          "social_media": {{
            "linkedin_followers": "...",
            "x_followers": "...",
          }}
        }}
      ],
      "<service_2>": [...]
    }}
  }}
}}

Website URL: {url}
"""

def run_competitor_pipeline(company_url: str) -> Dict[str, Any]:
    """
    Runs the competitor analysis pipeline using Gemini.

    Args:
        company_url (str): The website URL of the company to analyze.

    Returns:
        dict: Parsed JSON response from Gemini.
    """
    try:
        # Format the prompt with the company URL
        prompt = PROMPT_TEMPLATE.format(url=company_url)
        
        print(f"Sending prompt for URL: {company_url}")  # Debug line to verify URL substitution
        
        # Generate content using the model
        response = model.generate_content(prompt)
        
        # Print the raw response for debugging
        print("Raw response from model:")
        print(response.text)
        
        # Extract and clean the response text
        json_text = response.text.strip()
        
        # Handle potential markdown code blocks
        if json_text.startswith("```json"):
            json_text = json_text[7:]  # Remove ```json
        if json_text.startswith("```"):
            json_text = json_text[3:]  # Remove ```
        if json_text.endswith("```"):
            json_text = json_text[:-3]  # Remove ```
        
        # Parse the JSON response
        result = json.loads(json_text)
        return result
        
    except json.JSONDecodeError as e:
        print(f"Error: Response was not valid JSON. Error: {e}")
        print(f"Response text was: {json_text}")
        return {"error": "Invalid JSON response", "raw_response": json_text}
    except Exception as e:
        print(f"Error occurred during API call: {e}")
        return {"error": f"API call failed: {str(e)}"}

# Example usage
if __name__ == "__main__":
    # Example URL - replace with your target company
    example_url = "https://www.nvidia.com/en-in/"
    
    print("Running competitor analysis...")
    result: Dict[str, Any] = run_competitor_pipeline(company_url=example_url)
    
    # Save result to JSON file instead of printing
    import json
    with open("result.json", "w") as f:
        json.dump(result, f, indent=2)
    
    print("Results saved to result.json")
