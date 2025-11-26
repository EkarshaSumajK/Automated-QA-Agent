from lib.rag import retrieve_relevant_docs, format_rag_context
import os
import json

# Load environment variables (already loaded in main.py, but ensure it's available)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # Already loaded in main.py or will be loaded manually

class TestCase:
    def __init__(self, test_id: str, feature: str, test_scenario: str, expected_result: str, grounded_in: str):
        self.Test_ID = test_id
        self.Feature = feature
        self.Test_Scenario = test_scenario
        self.Expected_Result = expected_result
        self.Grounded_In = grounded_in
    
    def to_dict(self):
        return {
            "Test_ID": self.Test_ID,
            "Feature": self.Feature,
            "Test_Scenario": self.Test_Scenario,
            "Expected_Result": self.Expected_Result,
            "Grounded_In": self.Grounded_In
        }

class TestCaseAgent:
    def __init__(self):
        # Use Google Gemini via OpenAI-compatible API
        api_key = os.getenv("GOOGLE_GENERATIVE_AI_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_GENERATIVE_AI_API_KEY environment variable is required")
        
        # For Google Gemini, we'll use the Google Generative AI SDK directly
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    async def generate_test_cases(self, query: str):
        """Generate test cases using RAG"""
        # Retrieve relevant documents
        rag_context = await retrieve_relevant_docs(query, 5)
        context_text = format_rag_context(rag_context)
        
        # Extract source filenames
        source_files = [doc["metadata"]["filename"] for doc in rag_context["documents"]]
        unique_sources = list(set(source_files))
        
        # Generate test cases using Gemini
        prompt = f"""You are a QA test case generator. Based on the following context, generate positive and negative test cases.

{context_text}

Generate test cases in the following format (one per line, use | as separator):
Test_ID|Feature|Test_Scenario|Expected_Result|Grounded_In

Requirements:
- Generate both positive and negative test cases
- Each test case must reference at least one source document
- Use clear, specific test scenarios
- Expected results should be detailed
- Grounded_In should be one of the source filenames: {', '.join(unique_sources)}

Generate at least 5 test cases:"""

        response = await self.model.generate_content_async(prompt)
        text = response.text
        
        # Parse the generated test cases
        test_cases = self._parse_test_cases(text, unique_sources)
        return [tc.to_dict() for tc in test_cases]
    
    def _parse_test_cases(self, text: str, sources: list):
        """Parse generated test cases from text"""
        lines = [line.strip() for line in text.split('\n') if line.strip() and '|' in line]
        test_cases = []
        
        for idx, line in enumerate(lines):
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 4:
                test_case = TestCase(
                    test_id=parts[0] if parts[0] else f"TC_{idx + 1}",
                    feature=parts[1] if len(parts) > 1 and parts[1] else "Unknown",
                    test_scenario=parts[2] if len(parts) > 2 and parts[2] else "",
                    expected_result=parts[3] if len(parts) > 3 and parts[3] else "",
                    grounded_in=parts[4] if len(parts) > 4 and parts[4] else (sources[0] if sources else "unknown")
                )
                test_cases.append(test_case)
        
        return test_cases

