# Competitor Analysis Agent

This project implements a competitor analysis system using Langchain agents with custom tools for business intelligence research.

## Features

- **Langchain Agent**: Uses Google's Gemini model with tool calling capabilities
- **Custom Tools**: Includes web scraping, search, and data validation tools
- **Modular Design**: Easily extensible with new tools and functionality
- **Structured Output**: Returns results in a consistent JSON format

## Directory Structure

```
competitor_agent/
├── __init__.py
├── enhanced_agent.py     # Main agent implementation
└── tools/
    ├── __init__.py
    ├── web_scraper.py    # Web scraping tools
    ├── search_tools.py   # Search functionality
    └── data_validator.py # Data validation utilities
```

## Installation

1. Install required dependencies:
```bash
pip install langchain langchain-google-genai beautifulsoup4 requests python-dotenv
```

2. Set up your environment variables:
Create a `.env` file with your Google API key:
```
GEMINI_API_KEY=your_api_key_here
```

## Usage

### As a Module

```python
from competitor_agent.enhanced_agent import CompetitorAnalysisAgent

agent = CompetitorAnalysisAgent()
result = agent.analyze("https://www.example.com")
print(result)
```

### As a Script

```bash
python run_agent.py https://www.example.com
```

## Custom Tools

The agent includes several custom tools:

1. **Web Scraper**: Extracts information from company websites
2. **Social Link Extractor**: Finds social media profiles
3. **Contact Info Extractor**: Gathers contact information
4. **Competitor Finder**: Searches for industry competitors
5. **Company Info Lookup**: Retrieves detailed company information

## Extending the Agent

To add new tools:

1. Create a new tool function in the appropriate file in `competitor_agent/tools/`
2. Decorate it with `@tool` 
3. Add it to the `tools` list in `enhanced_agent.py`
4. Update the prompt if needed to inform the agent about the new capability

## Output Format

The agent returns results in this JSON structure:

```json
{
  "company_details": {
    "name": "...",
    "products_services": ["...", "..."],
    "industry": "...",
    "annual_revenue": "...",
    "operating_areas": "...",
    "scope_level": "..."
  },
  "competitors": {
    "regional_business": {
      "<service_1>": [
        {
          "name": "...",
          "url": "...",
          "description": "...",
          "revenue": "...",
          "areas": "...",
          "differentiators": "...",
          "company_size": "...",
          "social_media": {
            "linkedin_followers": "...",
            "x_followers": "...",
            "other_metrics": "..."
          }
        }
      ]
    },
    "global": {
      // Similar structure for global competitors
    }
  }
}
```