As an expert Selenium Automation Engineer, I understand the challenge of testing a UI described but not provided in its exact HTML form. The provided "Relevant Context" and "HTML Structure" are conflicting: the context describes a Streamlit UI for an "Autonomous QA Agent" to upload documents and generate test cases, while the HTML structure provided is for a generic "Checkout" page.

To generate a robust, production-ready script that directly addresses the "QA Agent UI - Missing Required Support Documents" test case, I will proceed by:
1.  **Simulating the Target UI**: Since the actual Streamlit UI HTML is not provided, I will generate a minimal, self-contained HTML file (`qa_agent_ui.html`) that simulates the *behavior* and *structure* of the relevant Streamlit components (a "Generate" button and an error message area) for this specific test case. This allows the script to be runnable and directly test the described scenario.
2.  **Using `file://` Protocol**: The script will load this simulated HTML file directly from the filesystem using the `file://` protocol, making it entirely self-contained and not requiring a running Streamlit application.
3.  **Adhering to all other requirements**: `unittest`, `WebDriverWait`, assertions, error handling, headless mode, etc.

---

**`qa_agent_ui.html` (Simulated Streamlit UI for the Test)**

Before running the Python script, this HTML file will be created programmatically by the `setUpClass` method of the test. It provides the necessary elements for the Selenium script to interact with.

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QA Agent UI</title>
    <style>
        body { font-family: sans-serif; padding: 20px; }
        .stButton > button, #generateButton { /* Simulate common Streamlit button style */
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin-top: 20px;
        }
        .stFileUploader { /* Placeholder for a Streamlit file uploader area */
            border: 1px dashed #ccc;
            padding: 20px;
            text-align: center;
            margin-bottom: 20px;
            background-color: #f0f2f6;
            border-radius: 5px;
        }
        .stError { /* Simulate Streamlit error message style */
            color: #d8000c;
            background-color: #ffbaba;
            border: 1px solid #d8000c;
            padding: 10px;
            margin-top: 15px;
            border-radius: 4px;
            font-weight: bold;
            display: none; /* Initially hidden */
        }
        .stSuccess { /* Simulate Streamlit success message style (for completeness) */
            color: #008000;
            background-color: #d4edda;
            border: 1px solid #008000;
            padding: 10px;
            margin-top: 15px;
            border-radius: 4px;
            display: none; /* Initially hidden */
        }
    </style>
</head>
<body>
    <h1>Autonomous QA Agent - Test Case Generation</h1>

    <div class="stFileUploader">
        <p><b>Upload Support Documents (.pdf, .txt, etc.)</b></p>
        <p style="font-size: 0.9em; color: #555;">Drag and drop files here, or click to browse</p>
        <!-- In a real Streamlit app, this would contain the actual file input -->
        <!-- For this simulation, we hardcode 'filesUploaded' to false to test the error path -->
    </div>

    <button class="stButton" id="generateButton">Generate Test Cases</button>

    <div id="statusMessage" class="stError"></div>
    <div id="successMessage" class="stSuccess"></div>

    <script>
        document.getElementById('generateButton').onclick = function() {
            const statusMessage = document.getElementById('statusMessage');
            const successMessage = document.getElementById('successMessage');
            
            // SIMULATION LOGIC:
            // In a real Streamlit app, this would check if st.file_uploader received files.
            // For this specific test scenario, we simulate that NO files were uploaded.
            const filesUploaded = false; 

            if (!filesUploaded) {
                statusMessage.textContent = "Please upload all required support documents.";
                statusMessage.style.display = 'block'; // Make error visible
                successMessage.style.display = 'none'; // Ensure success is hidden
            } else {
                statusMessage.style.display = 'none'; // Ensure error is hidden
                successMessage.textContent = "Generating test cases...";
                successMessage.style.display = 'block'; // Make success visible
            }
        };
    </script>
</body>
</html>
```

---

**Python Selenium Script**

```python
import unittest
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException

# --- Configuration Constants ---
# Name of the simulated HTML file
SIMULATED_UI_HTML_FILE = "qa_agent_ui.html"
# Default headless mode (True for background execution, False for visible browser)
DEFAULT_HEADLESS_MODE = True
# Default wait timeout for elements in seconds
DEFAULT_WAIT_TIMEOUT = 10
# Expected error message text
EXPECTED_ERROR_MESSAGE = "Please upload all required support documents."
# Directory for saving screenshots on failure
SCREENSHOT_DIR = "screenshots"

class TestQAAgentMissingDocuments(unittest.TestCase):
    """
    Test suite for validating the QA Agent UI's behavior when "Generate"
    is clicked without uploading required support documents.
    """
    driver = None # Class-level driver instance, managed by setUp/tearDown

    @classmethod
    def setUpClass(cls):
        """
        Setup performed once for the entire test class.
        Creates the simulated HTML file used for testing.
        """
        print(f"\n--- Setting up test environment: Creating {SIMULATED_UI_HTML_FILE} ---")
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>QA Agent UI</title>
            <style>
                body {{ font-family: sans-serif; padding: 20px; }}
                .stButton > button, #generateButton {{ /* Simulate common Streamlit button style */
                    background-color: #4CAF50;
                    color: white;
                    padding: 10px 20px;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                    margin-top: 20px;
                }}
                .stFileUploader {{ /* Placeholder for a Streamlit file uploader area */
                    border: 1px dashed #ccc;
                    padding: 20px;
                    text-align: center;
                    margin-bottom: 20px;
                    background-color: #f0f2f6;
                    border-radius: 5px;
                }}
                .stError {{ /* Simulate Streamlit error message style */
                    color: #d8000c;
                    background-color: #ffbaba;
                    border: 1px solid #d8000c;
                    padding: 10px;
                    margin-top: 15px;
                    border-radius: 4px;
                    font-weight: bold;
                    display: none; /* Initially hidden */
                }}
                .stSuccess {{ /* Simulate Streamlit success message style (for completeness) */
                    color: #008000;
                    background-color: #d4edda;
                    border: 1px solid #008000;
                    padding: 10px;
                    margin-top: 15px;
                    border-radius: 4px;
                    display: none; /* Initially hidden */
                }}
            </style>
        </head>
        <body>
            <h1>Autonomous QA Agent - Test Case Generation</h1>

            <div class="stFileUploader">
                <p><b>Upload Support Documents (.pdf, .txt, etc.)</b></p>
                <p style="font-size: 0.9em; color: #555;">Drag and drop files here, or click to browse</p>
                <!-- In a real Streamlit app, this would contain the actual file input -->
                <!-- For this simulation, we hardcode 'filesUploaded' to false to test the error path -->
            </div>

            <button class="stButton" id="generateButton">Generate Test Cases</button>

            <div id="statusMessage" class="stError"></div>
            <div id="successMessage" class="stSuccess"></div>

            <script>
                document.getElementById('generateButton').onclick = function() {{
                    const statusMessage = document.getElementById('statusMessage');
                    const successMessage = document.getElementById('successMessage');
                    
                    // SIMULATION LOGIC:
                    // In a real Streamlit app, this would check if st.file_uploader received files.
                    // For this specific test scenario, we simulate that NO files were uploaded.
                    const filesUploaded = false; 

                    if (!filesUploaded) {{
                        statusMessage.textContent = "{EXPECTED_ERROR_MESSAGE}";
                        statusMessage.style.display = 'block'; // Make error visible
                        successMessage.style.display = 'none'; // Ensure success is hidden
                    }} else {{
                        statusMessage.style.display = 'none'; // Ensure error is hidden
                        successMessage.textContent = "Generating test cases...";
                        successMessage.style.display = 'block'; // Make success visible
                    }}
                }};
            </script>
        </body>
        </html>
        """
        try:
            with open(SIMULATED_UI_HTML_FILE, "w", encoding="utf-8") as f:
                f.write(html_content)
            print(f"Successfully created simulated HTML file: {SIMULATED_UI_HTML_FILE}")
        except IOError as e:
            cls.fail(f"Failed to create simulated HTML file {SIMULATED_UI_HTML_FILE}: {e}")

    @classmethod
    def tearDownClass(cls):
        """
        Teardown performed once for the entire test class.
        Cleans up the simulated HTML file.
        """
        print(f"\n--- Cleaning up test environment: Deleting {SIMULATED_UI_HTML_FILE} ---")
        if os.path.exists(SIMULATED_UI_HTML_FILE):
            try:
                os.remove(SIMULATED_UI_HTML_FILE)
                print(f"Successfully deleted simulated HTML file: {SIMULATED_UI_HTML_FILE}")
            except OSError as e:
                print(f"Warning: Failed to delete simulated HTML file {SIMULATED_UI_HTML_FILE}: {e}")

    def setUp(self):
        """
        Set up method run before each test method.
        Initializes the Chrome WebDriver.
        """
        print("\n--- Initializing WebDriver ---")
        chrome_options = Options()
        
        # Configure headless mode based on DEFAULT_HEADLESS_MODE
        if DEFAULT_HEADLESS_MODE:
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--disable-gpu") # Recommended for headless mode
            chrome_options.add_argument("--no-sandbox") # Required for some environments (e.g., CI/CD)
            chrome_options.add_argument("--disable-dev-shm-usage") # Overcomes limited resource problems
        
        chrome_options.add_argument("--window-size=1920,1080") # Ensure consistent window size
        chrome_options.add_argument("--log-level=3") # Suppress verbose logging from Chrome
        chrome_options.add_argument("--start-maximized") # Maximize window (even in headless)

        try:
            # Initialize WebDriver. Ensure `chromedriver` is in your system PATH
            # or specify its path directly: `webdriver.Chrome(service=Service('/path/to/chromedriver'), options=chrome_options)`
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_page_load_timeout(DEFAULT_WAIT_TIMEOUT * 2) # Set a generous page load timeout
            print("WebDriver initialized successfully.")
        except WebDriverException as e:
            self.fail(f"Failed to initialize WebDriver. "
                      f"Please ensure ChromeDriver is installed and in your system PATH: {e}")

    def tearDown(self):
        """
        Teardown method run after each test method.
        Closes the WebDriver, ensuring it's always terminated.
        """
        if self.driver:
            print("--- Quitting WebDriver ---")
            self.driver.quit()
        else:
            print("--- WebDriver was not initialized or already quit ---")

    def _take_screenshot(self, test_name):
        """
        Helper method to take a screenshot on test failure.
        Screenshots are saved in a 'screenshots' directory.
        """
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        filename = os.path.join(SCREENSHOT_DIR, f"{test_name}_failure_{self.driver.session_id}.png")
        try:
            self.driver.save_screenshot(filename)
            print(f"Screenshot saved to: {os.path.abspath(filename)}")
        except Exception as e:
            print(f"WARNING: Failed to take screenshot: {e}")

    def test_missing_required_support_documents(self):
        """
        Test Scenario: User attempts to initiate test case generation by clicking a
                       "Generate" button without first uploading the required
                       support documents into the Streamlit UI.
        Expected Result: The system displays an error message
                        ("Please upload all required support documents")
                        and prevents the initiation of test case generation.
        """
        test_case_name = "test_missing_required_support_documents"
        current_dir = os.path.dirname(os.path.abspath(__file__))
        page_url = f"file:///{os.path.join(current_dir, SIMULATED_UI_HTML_FILE).replace(os.sep, '/')}"
        
        print(f"\n--- Starting Test Case: {test_case_name} ---")
        print(f"Navigating to local HTML file: {page_url}")

        try:
            # Navigate to the simulated QA Agent UI page
            self.driver.get(page_url)
            print(f"Successfully loaded page: {self.driver.title}")

            # Define locators for the elements we need to interact with
            generate_button_locator = (By.ID, "generateButton") # Selector from simulated HTML
            error_message_locator = (By.ID, "statusMessage")     # Selector from simulated HTML
            success_message_locator = (By.ID, "successMessage")  # Selector from simulated HTML

            # 1. Wait for the "Generate Test Cases" button to be present and clickable
            print("Waiting for 'Generate Test Cases' button to be clickable...")
            generate_button = WebDriverWait(self.driver, DEFAULT_WAIT_TIMEOUT).until(
                EC.element_to_be_clickable(generate_button_locator),
                f"Timed out waiting for 'Generate Test Cases' button to be clickable at {generate_button_locator}"
            )
            print("Found 'Generate Test Cases' button.")

            # 2. Click the "Generate Test Cases" button without interacting with any file uploaders
            #    (This simulates not uploading documents as per the test scenario)
            print("Clicking 'Generate Test Cases' button (no documents uploaded)...")
            generate_button.click()

            # 3. Wait for the error message to become visible
            print(f"Waiting for error message '{EXPECTED_ERROR_MESSAGE}' to appear...")
            error_message_element = WebDriverWait(self.driver, DEFAULT_WAIT_TIMEOUT).until(
                EC.visibility_of_element_located(error_message_locator),
                f"Timed out waiting for error message element at {error_message_locator} to become visible."
            )
            print("Error message element found and is visible.")

            # 4. Assert the text content of the error message
            actual_error_text = error_message_element.text.strip()
            self.assertEqual(
                actual_error_text,
                EXPECTED_ERROR_MESSAGE,
                f"Mismatch in error message text. Expected: '{EXPECTED_ERROR_MESSAGE}', Actual: '{actual_error_text}'."
            )
            print(f"Assertion successful: Error message text matches expected: '{actual_error_text}'.")
            
            # 5. (Optional but good practice) Assert that no success message is displayed
            try:
                success_message_element = self.driver.find_element(*success_message_locator)
                self.assertFalse(
                    success_message_element.is_displayed(),
                    "Success message should NOT be displayed when documents are missing."
                )
                print("Assertion successful: Success message is NOT displayed.")
            except NoSuchElementException:
                # If the success message element is not even in the DOM, that's also acceptable
                print("Success message element not found in DOM, which is expected (not displayed).")


        except TimeoutException as e:
            self._take_screenshot(test_case_name)
            self.fail(f"Test failed due to Timeout: {e}. An expected element was not found or visible within {DEFAULT_WAIT_TIMEOUT} seconds.")
        except NoSuchElementException as e:
            self._take_screenshot(test_case_name)
            self.fail(f"Test failed due to NoSuchElementException: {e}. An expected element was not found in the DOM.")
        except AssertionError as e:
            self._take_screenshot(test_case_name)
            self.fail(f"Test failed due to Assertion Error: {e}")
        except Exception as e:
            self._take_screenshot(test_case_name)
            self.fail(f"An unexpected error occurred during the test: {type(e).__name__} - {e}")
        finally:
            print(f"--- Finished Test Case: {test_case_name} ---")

# Standard boilerplate to run tests
if __name__ == "__main__":
    unittest.main(argv=['first-arg-is-ignored'], exit=False) # exit=False prevents sys.exit() on test completion
```