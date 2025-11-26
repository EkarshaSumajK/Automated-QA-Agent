```python
import unittest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class TestDiscountCodeIncorrectCasing(unittest.TestCase):
    """
    Test case to verify the behavior of applying a discount code with incorrect casing.
    Expected: An "Invalid discount code" error message is displayed, and the discount is not applied.
    """

    # The HTML content provided, including the necessary JavaScript for discount logic
    HTML_CONTENT = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Checkout - E-Commerce Store</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
            }
            .product {
                border: 1px solid #ddd;
                padding: 15px;
                margin: 10px 0;
            }
            .add-to-cart {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border: none;
                cursor: pointer;
                margin: 5px;
            }
            .discount-section {
                margin: 20px 0;
                padding: 15px;
                background-color: #f9f9f9;
                border: 1px solid #ddd;
            }
            .discount-input {
                padding: 8px;
                width: 200px;
                margin-right: 10px;
            }
            .apply-discount {
                background-color: #2196F3;
                color: white;
                padding: 8px 15px;
                border: none;
                cursor: pointer;
            }
            .error-message {
                color: red;
                font-size: 12px;
                margin-top: 5px;
            }
            .success-message { /* Added for explicit check */
                color: green;
                font-size: 12px;
                margin-top: 5px;
            }
            .user-form {
                margin: 20px 0;
            }
            .form-group {
                margin: 15px 0;
            }
            .form-group label {
                display: block;
                margin-bottom: 5px;
                font-weight: bold;
            }
            .form-group input {
                width: 100%;
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            .shipping-section, .payment-section {
                margin: 20px 0;
                padding: 15px;
                border: 1px solid #ddd;
            }
            .radio-group {
                margin: 10px 0;
            }
            .radio-group input[type="radio"] {
                width: auto;
                margin-right: 10px;
            }
        </style>
        <script>
            document.addEventListener('DOMContentLoaded', function() {
                const discountInput = document.querySelector('.discount-input');
                const applyDiscountButton = document.querySelector('.apply-discount');
                const errorMessageDiv = document.querySelector('.error-message');
                const successMessageDiv = document.querySelector('.success-message');

                // Ensure initial state
                if (errorMessageDiv) errorMessageDiv.style.display = 'none';
                if (successMessageDiv) successMessageDiv.style.display = 'none';

                if (applyDiscountButton) {
                    applyDiscountButton.addEventListener('click', function() {
                        const code = discountInput.value;
                        if (errorMessageDiv) {
                            errorMessageDiv.style.display = 'none';
                            errorMessageDiv.textContent = '';
                        }
                        if (successMessageDiv) {
                            successMessageDiv.style.display = 'none';
                            successMessageDiv.textContent = '';
                        }

                        // The rule "The discount code SAVE15 applies a 15% discount." implies case-sensitivity.
                        if (code === 'SAVE15') { 
                            if (successMessageDiv) {
                                successMessageDiv.textContent = 'Discount "SAVE15" applied: 15% off!';
                                successMessageDiv.style.display = 'block';
                            }
                        } else {
                            if (errorMessageDiv) {
                                errorMessageDiv.textContent = 'Invalid discount code';
                                errorMessageDiv.style.display = 'block';
                            }
                        }
                    });
                }
            });
        </script>
    </head>
    <body>
        <h1>E-Commerce Checkout</h1>

        <div class="discount-section">
            <h3>Discount Code</h3>
            <input type="text" class="discount-input" placeholder="Enter discount code">
            <button type="button" class="apply-discount">Apply Discount</button>
            <div class="error-message" style="display: none;"></div>
            <div class="success-message" style="display: none;"></div> <!-- Added for completeness -->
        </div>

        <!-- Other sections like user form, shipping, payment are omitted for brevity -->
    </body>
    </html>
    """

    def setUp(self):
        """
        Set up the WebDriver and load the HTML content before each test.
        """
        # Initialize Chrome WebDriver. Ensure chromedriver is in your PATH.
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        
        # Load the HTML content directly into the browser using a data URI
        self.driver.get("data:text/html;charset=utf-8," + self.HTML_CONTENT)
        
        # Initialize WebDriverWait for explicit waits
        self.wait = WebDriverWait(self.driver, 10) # Wait for a maximum of 10 seconds

    def test_incorrect_casing_discount_code(self):
        """
        Tests applying a discount code with incorrect casing (e.g., 'save15' instead of 'SAVE15').
        Asserts that an "Invalid discount code" error message is displayed.
        """
        incorrect_code = 'save15'  # The code with incorrect casing
        expected_error_message = 'Invalid discount code'

        try:
            # 1. Locate the discount code input field using its class name
            discount_input = self.wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "discount-input")),
                "Timed out waiting for discount input field to be present."
            )

            # 2. Locate the apply discount button using its class name
            apply_button = self.wait.until(
                EC.element_to_be_clickable((By.CLASS_NAME, "apply-discount")),
                "Timed out waiting for apply discount button to be clickable."
            )

            # 3. Enter the incorrect discount code into the input field
            discount_input.send_keys(incorrect_code)

            # 4. Click the "Apply Discount" button
            apply_button.click()

            # 5. Wait for the error message to become visible
            # The error message div has the class 'error-message' and is initially hidden.
            error_message_element = self.wait.until(
                EC.visibility_of_element_located((By.CLASS_NAME, "error-message")),
                "Timed out waiting for the error message to become visible."
            )
            
            # Also wait for the error message text to be present and check its content
            self.wait.until(
                EC.text_to_be_present_in_element((By.CLASS_NAME, "error-message"), expected_error_message),
                f"Timed out waiting for expected error message '{expected_error_message}'."
            )

            # 6. Assert that the displayed error message matches the expected text
            self.assertEqual(error_message_element.text, expected_error_message,
                             f"Expected error message to be '{expected_error_message}', but got '{error_message_element.text}'.")
            
            # 7. Assert that the success message is NOT displayed
            # We explicitly check for the absence of the success message to confirm the discount was not applied.
            success_message_element = self.driver.find_element(By.CLASS_NAME, "success-message")
            self.assertFalse(success_message_element.is_displayed(), 
                             "Success message should not be displayed for an incorrectly cased discount code.")

        except TimeoutException as e:
            self.fail(f"Test failed due to timeout: {e}")
        except NoSuchElementException as e:
            self.fail(f"Required element not found: {e}")
        except Exception as e:
            self.fail(f"An unexpected error occurred during the test: {e}")

    def tearDown(self):
        """
        Close the browser after each test.
        """
        if self.driver:
            self.driver.quit()

# This allows running the tests directly from the script
if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
```