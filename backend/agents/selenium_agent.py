from lib.rag import retrieve_relevant_docs, format_rag_context
import google.generativeai as genai
import os

# Load environment variables (already loaded in main.py, but ensure it's available)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # Already loaded in main.py or will be loaded manually

class SeleniumAgent:
    def __init__(self):
        api_key = os.getenv("GOOGLE_GENERATIVE_AI_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_GENERATIVE_AI_API_KEY environment variable is required")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    async def generate_selenium_script(self, test_case: dict, checkout_html_path: str = None):
        """Generate Selenium script for a test case"""
        # Retrieve relevant documents (reduced to 2 for speed)
        query = f"{test_case.get('Feature', '')} {test_case.get('Test_Scenario', '')}"
        rag_context = await retrieve_relevant_docs(query, 2)
        context_text = format_rag_context(rag_context)
        
        # Read checkout.html if provided
        html_content = ""
        if checkout_html_path and os.path.exists(checkout_html_path):
            with open(checkout_html_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
        
        # Limit HTML content to avoid token limits and reduce processing time
        html_snippet = html_content[:2000] if html_content else ""
        
        # Generate Selenium script with optimized prompt
        prompt = f"""Generate a Python Selenium test script.

Test: {test_case.get('Feature', '')} - {test_case.get('Test_Scenario', '')}
Expected: {test_case.get('Expected_Result', '')}

Context:
{context_text}

HTML:
{html_snippet if html_snippet else 'No HTML provided'}

Requirements:
1. Use unittest framework
2. Use actual selectors from HTML (IDs, names, classes)
3. Use WebDriverWait for elements
4. Add try-finally to close driver
5. Add assertions for expected result
6. Make it concise but complete

Generate the script now:"""

        # Add timeout and retry logic for Gemini API
        import asyncio
        try:
            response = await asyncio.wait_for(
                self.model.generate_content_async(prompt),
                timeout=90.0  # 90 second timeout
            )
            script = response.text
        except asyncio.TimeoutError:
            raise Exception("Script generation timed out. The API is taking too long to respond. Please try again.")
        except Exception as e:
            raise Exception(f"Error generating script: {str(e)}")
        
        return self._format_script(script)
    
    def _format_script(self, script: str):
        """Ensure script has proper imports"""
        if 'from selenium' not in script:
            script = """from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time

""" + script
        
        return script

