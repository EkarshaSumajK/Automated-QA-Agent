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
        # Retrieve relevant documents
        query = f"{test_case.get('Feature', '')} {test_case.get('Test_Scenario', '')}"
        rag_context = await retrieve_relevant_docs(query, 5)
        context_text = format_rag_context(rag_context)
        
        # Read checkout.html if provided
        html_content = ""
        if checkout_html_path and os.path.exists(checkout_html_path):
            with open(checkout_html_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
        
        # Generate Selenium script
        prompt = f"""You are an expert Selenium Automation Engineer. Generate a robust, production-ready Python Selenium script for the following test case.

Test Case:
- Feature: {test_case.get('Feature', '')}
- Test Scenario: {test_case.get('Test_Scenario', '')}
- Expected Result: {test_case.get('Expected_Result', '')}

Relevant Context:
{context_text}

{f'HTML Structure (use actual selectors from this HTML):\n{html_content[:5000]}' if html_content else ''}

Requirements:
1.  **Framework**: Use `unittest` framework for structure.
2.  **Selectors**: Use ACTUAL HTML selectors from the provided HTML structure. Do not guess.
3.  **Waits**: ALWAYS use `WebDriverWait` and `expected_conditions` for dynamic elements. NEVER use `time.sleep()` unless absolutely necessary for debugging.
4.  **Robustness**: Include `try-except-finally` blocks to ensure the driver is always closed, even if errors occur.
5.  **Assertions**: Add clear assertions to verify the Expected Result.
6.  **Error Handling**: Capture screenshots on failure (if possible in the script logic) or print detailed error messages.
7.  **Comments**: Add comments explaining complex logic.
8.  **Headless**: Configure the driver to run in headless mode by default, but allow it to be easily switched off.

Generate a complete, runnable Python script:"""

        response = await self.model.generate_content_async(prompt)
        script = response.text
        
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

