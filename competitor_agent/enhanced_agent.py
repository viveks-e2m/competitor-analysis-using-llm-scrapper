"""
Enhanced competitor analysis agent with better tool integration
"""
import os
import json
from typing import Dict, Any, List
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.tools import tool

# Import our custom tools
from competitor_agent.tools.web_scraper import scrape_website_info, extract_social_links, extract_contact_info
from competitor_agent.tools.search_tools import search_competitors, search_company_info
from competitor_agent.tools.data_validator import validate_competitor_data

# Load environment variables
load_dotenv()

# Get API key
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not set. Please check your .env file.")

class CompetitorAnalysisAgent:
    def __init__(self):
        # Initialize the LLM
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=API_KEY)
        
        # Define custom tools
        self.tools = self._create_tools()
        
        # Create the prompt template
        self.prompt = self._create_prompt()
        
        # Create the agent
        self.agent = create_tool_calling_agent(self.llm, self.tools, self.prompt)
        
        # Create the agent executor
        self.agent_executor = AgentExecutor(
            agent=self.agent, 
            tools=self.tools, 
            verbose=True, 
            handle_parsing_errors=True,
            max_iterations=20
        )
    
    def _create_tools(self):
        """Create and return the list of tools"""
        @tool
        def scrape_website(url: str) -> Dict[str, Any]:
            """
            Scrape information from a company website.
            
            Args:
                url (str): The URL of the company website to scrape
                
            Returns:
                Dict[str, Any]: Extracted website information
            """
            return scrape_website_info(url)

        @tool
        def get_social_links(url: str) -> Dict[str, str]:
            """
            Extract social media links from a company website.
            
            Args:
                url (str): The URL of the company website
                
            Returns:
                Dict[str, str]: Dictionary of social media links
            """
            return extract_social_links(url)

        @tool
        def get_contact_info(url: str) -> Dict[str, Any]:
            """
            Extract contact information from a website.
            
            Args:
                url (str): The URL of the company website
                
            Returns:
                Dict[str, Any]: Contact information
            """
            return extract_contact_info(url)

        @tool
        def find_competitors(company_name: str, industry: str, location: str = "") -> List[Dict[str, Any]]:
            """
            Search for competitors in the same industry.
            
            Args:
                company_name (str): Name of the company
                industry (str): Industry of the company
                location (str): Geographic location filter
                
            Returns:
                List[Dict[str, Any]]: List of potential competitors
            """
            return search_competitors(company_name, industry, location)

        @tool
        def get_company_info(company_name: str) -> Dict[str, Any]:
            """
            Get detailed information about a company.
            
            Args:
                company_name (str): Name of the company
                
            Returns:
                Dict[str, Any]: Company information
            """
            return search_company_info(company_name)
        
        return [
            scrape_website,
            get_social_links,
            get_contact_info,
            find_competitors,
            get_company_info
        ]
    
    def _create_prompt(self):
        """Create and return the prompt template"""
        return ChatPromptTemplate.from_messages([
            ("system", """
You are a business intelligence assistant specializing in competitor analysis. 
Given a company's website URL, your task is to identify and categorize its top competitors.

Follow these steps:
1. **Analyze Company**: Start by scraping the provided website URL to identify the company's name, primary products/services, industry/sector, and key operating areas.
2. **Identify Services**: List each distinct service or product category offered by the company.
3. **Determine Operating Scope**: Classify the company's overall scope as Regional/Business or Global.
4. **Find Competitors**: For each service, identify potential competitors based on similarity in that specific service.
5. **Categorize Competitors**: Narrow down competitors by operating level: Regional/Business and Global for each service.
6. **Gather Details**: For each competitor, retrieve company details including name, URL, description, revenue, operating areas, and differentiators.
7. **Validate Data**: Ensure all data is properly formatted and validated.
8. **Structure Output**: Provide your final response in valid JSON format as specified.

Use your tools effectively to gather accurate, up-to-date information from reliable sources.
Always return your final answer in the specified JSON format.
"""),
            MessagesPlaceholder("chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ])
    
    def analyze(self, company_url: str) -> Dict[str, Any]:
        """
        Run competitor analysis for a given company URL.
        
        Args:
            company_url (str): The website URL of the company to analyze
            
        Returns:
            Dict[str, Any]: Competitor analysis results
        """
        try:
            # Run the agent
            result = self.agent_executor.invoke({
                "input": f"""
Analyze competitors for the company at {company_url}. 

Follow this structured approach:
1. First, scrape the company's website to understand their business
2. Extract key information like company name, industry, services, and operating areas
3. Search for competitors in the same industry and location
4. Gather detailed information about each competitor
5. Validate all data to ensure accuracy
6. Structure your final response in this exact JSON format:
{{
  "company_details": {{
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
            "other_metrics": "..."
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
            "other_metrics": "..."
          }}
        }}
      ],
      "<service_2>": [...]
    }}
  }}
}}

Important: Return ONLY the JSON structure as your final answer. Do not include any other text.
"""
            })
            
            # Try to parse the result as JSON
            try:
                # If the result contains JSON, parse it
                if "```json" in result["output"]:
                    json_str = result["output"].split("```json")[1].split("```")[0]
                    return json.loads(json_str)
                elif result["output"].strip().startswith("{"):
                    return json.loads(result["output"])
                else:
                    # Return the raw output if no JSON found
                    return {"analysis": result["output"]}
            except:
                # Return the raw output if JSON parsing fails
                return {"analysis": result["output"]}
                
        except Exception as e:
            return {"error": f"Failed to run competitor analysis: {str(e)}"}

# Example usage
if __name__ == "__main__":
    # Example URL - replace with your target company
    example_url = "https://www.e2msolutions.com/"
    
    print("Running competitor analysis...")
    agent = CompetitorAnalysisAgent()
    result = agent.analyze(example_url)
    
    # Save to file
    output_file = "competitor_analysis_result.json"
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2)
    
    # Pretty print the result
    print(json.dumps(result, indent=2))