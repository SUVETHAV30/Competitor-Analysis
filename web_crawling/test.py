"""
Automated Competitor Analysis Tool - OpenAI Version
Analyzes a company website and generates competitor reports using OpenAI GPT-4
"""

import openai
import os
import json
import requests
from datetime import datetime
from bs4 import BeautifulSoup

class CompetitorAnalyzer:
    def __init__(self, api_key=None, model="gpt-4o"):
        """
        Initialize the analyzer with OpenAI API
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env variable)
            model: OpenAI model to use (gpt-4o, gpt-4-turbo, gpt-4, gpt-3.5-turbo)
        """
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("API key required. Set OPENAI_API_KEY or pass api_key parameter")
        
        openai.api_key = self.api_key
        self.model = model
        self.client = openai.OpenAI(api_key=self.api_key)
    
    def fetch_website_content(self, url):
        """
        Fetch and extract text content from website
        
        Args:
            url: Website URL to fetch
            
        Returns:
            str: Extracted text content
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
           
            for script in soup(["script", "style", "meta", "link"]):
                script.decompose()
            
            
            text = soup.get_text(separator='\n', strip=True)
            
            
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            text = '\n'.join(lines)
            
            
            return text[:3000]
            
        except Exception as e:
            return f"Error fetching website: {str(e)}"
    
    def analyze_competitor(self, company_url, additional_context="", use_web_fetch=True):
        """
        Analyze a company and generate competitor report
        
        Args:
            company_url: URL of the company website to analyze
            additional_context: Optional additional information about the company
            use_web_fetch: Whether to fetch and include website content
            
        Returns:
            dict: Analysis results including competitors and insights
        """
        
        
        website_content = ""
        if use_web_fetch:
            print(f"📄 Fetching website content...")
            website_content = self.fetch_website_content(company_url)
        
        prompt = f"""Analyze the company at this website: {company_url}

{f"Website Content Summary:\n{website_content}\n" if website_content else ""}

{additional_context}

Please provide a comprehensive competitor analysis report including:

1. **Company Overview** - Products/services, target market, positioning, value proposition
2. **Direct Competitors** - Companies offering similar products/services (list 5-7 with brief descriptions)
3. **Indirect Competitors** - Companies solving the same customer problem differently
4. **Competitive Analysis** - Compare features, pricing, strengths, weaknesses
5. **Market Position** - Where this company stands in the competitive landscape
6. **SWOT Analysis** - Strengths, Weaknesses, Opportunities, Threats
7. **Strategic Recommendations** - Actionable advice to compete effectively

Format the response as a detailed, well-structured markdown report with clear sections and bullet points."""

        try:
            print(f"🤖 Generating analysis using {self.model}...")
            
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an expert business analyst specializing in competitive intelligence and market analysis. Provide detailed, actionable insights."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=4000
            )
            
            
            analysis = response.choices[0].message.content
            
            return {
                "status": "success",
                "company_url": company_url,
                "analysis": analysis,
                "timestamp": datetime.now().isoformat(),
                "model": self.model,
                "tokens_used": {
                    "prompt": response.usage.prompt_tokens,
                    "completion": response.usage.completion_tokens,
                    "total": response.usage.total_tokens
                },
                "cost_estimate": self._estimate_cost(response.usage)
            }
            
        except openai.APIError as e:
            return {
                "status": "error",
                "error": f"OpenAI API Error: {str(e)}",
                "company_url": company_url,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "company_url": company_url,
                "timestamp": datetime.now().isoformat()
            }
    
    def _estimate_cost(self, usage):
        """Estimate API cost based on token usage"""
       
        pricing = {
            "gpt-4o": {"input": 2.50, "output": 10.00},  # per 1M tokens
            "gpt-4-turbo": {"input": 10.00, "output": 30.00},
            "gpt-4": {"input": 30.00, "output": 60.00},
            "gpt-3.5-turbo": {"input": 0.50, "output": 1.50}
        }
        
        model_pricing = pricing.get(self.model, pricing["gpt-4o"])
        
        input_cost = (usage.prompt_tokens / 1_000_000) * model_pricing["input"]
        output_cost = (usage.completion_tokens / 1_000_000) * model_pricing["output"]
        
        return {
            "input_cost": f"${input_cost:.4f}",
            "output_cost": f"${output_cost:.4f}",
            "total_cost": f"${(input_cost + output_cost):.4f}"
        }
    
    def search_competitors(self, company_name, industry=""):
        """
        Use GPT to find competitor names and websites
        
        Args:
            company_name: Name of the company
            industry: Industry/sector (optional)
            
        Returns:
            list: List of competitor names and URLs
        """
        prompt = f"""List the top 10 competitors of {company_name}{f' in the {industry} industry' if industry else ''}.

For each competitor, provide:
1. Company name
2. Website URL
3. One-line description

Format as JSON array:
[
  {{"name": "Company Name", "url": "https://example.com", "description": "Brief description"}},
  ...
]"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a business research assistant. Provide accurate, current information."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content
            
            
            import re
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                competitors = json.loads(json_match.group())
                return competitors
            else:
                return {"error": "Could not parse competitor list", "raw_response": content}
                
        except Exception as e:
            return {"error": str(e)}
    
    def save_report(self, results, output_file="competitor_analysis.md"):
        """
        Save analysis report to a file
        
        Args:
            results: Analysis results from analyze_competitor()
            output_file: Path to save the report
        """
        if results["status"] == "success":
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"# Competitor Analysis Report\n\n")
                f.write(f"**Generated:** {results['timestamp']}\n")
                f.write(f"**Company URL:** {results['company_url']}\n")
                f.write(f"**Model:** {results['model']}\n")
                f.write(f"**Tokens Used:** {results['tokens_used']['total']:,} "
                       f"({results['tokens_used']['prompt']:,} prompt + "
                       f"{results['tokens_used']['completion']:,} completion)\n")
                f.write(f"**Estimated Cost:** {results['cost_estimate']['total_cost']}\n\n")
                f.write("---\n\n")
                f.write(results['analysis'])
            
            print(f"✅ Report saved to {output_file}")
            print(f"📊 Tokens: {results['tokens_used']['total']:,} | Cost: {results['cost_estimate']['total_cost']}")
        else:
            print(f"❌ Error: {results['error']}")
    
    def batch_analyze(self, company_urls, output_dir="reports"):
        """
        Analyze multiple companies in batch
        
        Args:
            company_urls: List of company URLs to analyze
            output_dir: Directory to save reports
            
        Returns:
            list: Results for all companies
        """
        os.makedirs(output_dir, exist_ok=True)
        
        results = []
        total_cost = 0.0
        
        for i, url in enumerate(company_urls, 1):
            print(f"\n{'='*60}")
            print(f"🔍 Analyzing {i}/{len(company_urls)}: {url}")
            print(f"{'='*60}")
            
            result = self.analyze_competitor(url)
            results.append(result)
            
            if result["status"] == "success":
                # Generate filename from URL
                filename = url.replace("https://", "").replace("http://", "")
                filename = filename.replace("/", "_").replace(".", "_")[:100] + ".md"
                filepath = os.path.join(output_dir, filename)
                
                self.save_report(result, filepath)
                
                
                cost = float(result['cost_estimate']['total_cost'].replace('$', ''))
                total_cost += cost
            
            print()
        
        # Summary
        print("\n" + "="*60)
        print("📊 BATCH ANALYSIS SUMMARY")
        print("="*60)
        successful = sum(1 for r in results if r["status"] == "success")
        print(f"✅ Successful: {successful}/{len(results)}")
        print(f"💰 Total Estimated Cost: ${total_cost:.4f}")
        print(f"📁 Reports saved in: {output_dir}/")
        
        return results



def example_single_analysis():
    """Example: Analyze a single company"""

    
    analyzer = CompetitorAnalyzer(model="gpt-4o")
    
    
    results = analyzer.analyze_competitor(
        company_url="https://mykaoshop.com/pages/biore",
        additional_context="Focus on skincare and pore care products"
    )
    
   
    analyzer.save_report(results, "biore_competitor_analysis.md")
    
    return results


def example_batch_analysis():
    """Example: Analyze multiple companies"""
    
    analyzer = CompetitorAnalyzer(model="gpt-4o")
    
    companies = [
        "https://mykaoshop.com/pages/biore",
        "https://www.cerave.com",
        "https://www.neutrogena.com"
    ]
    
    results = analyzer.batch_analyze(companies, output_dir="competitor_reports")
    
    return results


def example_find_and_analyze():
    """Example: Find competitors, then analyze them"""
    
    analyzer = CompetitorAnalyzer(model="gpt-4o")
    
    # Step 1: Find competitors
    print("🔍 Finding competitors...")
    competitors = analyzer.search_competitors("Biore", "skincare")
    
    if isinstance(competitors, list):
        print(f"\n✅ Found {len(competitors)} competitors:")
        for comp in competitors:
            print(f"  • {comp['name']}: {comp['url']}")
        
        # Step 2: Analyze each competitor
        urls = [c['url'] for c in competitors[:3]]  # Analyze first 3
        print(f"\n📊 Analyzing top {len(urls)} competitors...")
        results = analyzer.batch_analyze(urls)
        
        return results
    else:
        print(f"❌ Error finding competitors: {competitors.get('error')}")


# CLI Interface
if __name__ == "__main__":
    import sys
    
    print("🤖 Competitor Analysis Tool - OpenAI GPT-4 Version\n")
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python competitor_analyzer.py <company_url> [output_file] [model]")
        print("\nExamples:")
        print("  python competitor_analyzer.py https://mykaoshop.com/pages/biore")
        print("  python competitor_analyzer.py https://company.com report.md gpt-4o")
        print("\nAvailable Models:")
        print("  • gpt-4o (recommended - fast & smart)")
        print("  • gpt-4-turbo")
        print("  • gpt-4")
        print("  • gpt-3.5-turbo (cheapest)")
        sys.exit(1)
    
    company_url = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "competitor_analysis.md"
    model = sys.argv[3] if len(sys.argv) > 3 else "gpt-4o"
    
    try:
        analyzer = CompetitorAnalyzer(model=model)
        print(f"🔍 Analyzing: {company_url}")
        print(f"🤖 Using model: {model}\n")
        
        results = analyzer.analyze_competitor(company_url)
        analyzer.save_report(results, output_file)
        
    except ValueError as e:
        print(f"\n❌ Error: {e}")
        print("\nPlease set your API key:")
        print("  export OPENAI_API_KEY='your-api-key-here'")
        print("\nOr get one at: https://platform.openai.com/api-keys")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)