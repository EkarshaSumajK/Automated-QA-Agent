The following Python Selenium script is designed to robustly test the discount code functionality as described. It leverages the `unittest` framework for structure, `WebDriverWait` for dynamic elements, and a temporary HTML file to simulate the checkout page with interactive JavaScript for price calculations and discount application.

**Key Design Decisions & Rationale:**

1.  **Dynamic HTML for Price Calculation:** The provided `checkout.html` snippet was largely static, lacking interactive JavaScript to calculate and display the total price dynamically, which is crucial for verifying "The total price is reduced by 15%". To make the test meaningful and runnable, I've embedded a JavaScript block within the HTML structure. This JS handles:
    *   Adding products to a `cart`.
    *   Calculating `subtotal`, `shippingCost`, `discountAmount`, and `total`.
    *   Updating new display elements (`id="subtotal-display"`, `id="shipping-display"`, `id="discount-amount-display"`, `id="total-price-display"`) in a `cart-summary` section.
    *   Implementing the `applyDiscount()` function to adjust `discountPercentage` and show success/error messages.
    This modification ensures the HTML becomes a testable environment that reflects the expected dynamic behavior of a real e-commerce checkout.

2.  **Temporary HTML File:** The HTML content is saved to a temporary local file (`.html`) which the Selenium WebDriver then navigates to using a `file:///` URL. This makes the test self-contained and runnable without needing a web server.

3.  **Explicit Waits (`WebDriverWait`):** Every interaction with a dynamic element (clicking buttons, entering text, waiting for messages or prices to update) uses `WebDriverWait` with specific `expected_conditions`. This eliminates flaky tests often caused by `time.sleep()` and makes the test resilient to varying page load times.

4.  **`unittest` Framework:** The test is structured within a `unittest.TestCase` class, allowing for proper test setup (`setUpClass`, `setUp`), execution, and teardown (`tearDown`, `tearDownClass`).

5.  **Robust Error Handling & Screenshots:**
    *   `try-except` blocks wrap critical operations to catch `Selenium` specific exceptions (`TimeoutException`, `NoSuchElementException`, `WebDriverException`) and general `Exception`s, providing informative failure messages.
    *   A `take_screenshot` helper function is implemented to capture a screenshot on test failure within the `tearDown` method, aiding in debugging.
    *   `tearDownClass` ensures the WebDriver is always quit and the temporary HTML file is cleaned up, regardless of test outcomes.

6.  **Headless Mode:** The Chrome driver is configured to run in headless mode by default for faster execution and CI/CD environments. It can be easily toggled off by changing `options.headless = True` to `False`.

7.  **Clear Assertions:** Assertions precisely check:
    *   The visibility and text content of the discount success message.
    *   The numerical value of the total price, verifying it matches the 15% reduction. `assertAlmostEqual` is used for floating-point comparisons to handle potential precision issues.

8.  **Constants for Maintainability:** Locators, test data, and expected messages are defined as constants at the top of the script for easy modification and readability.

---

```python
import unittest
import os
import tempfile
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

# --- Configuration Constants ---
# Set to True for headless mode, False to run with GUI
RUN_HEADLESS = True
# Test data
VALID_DISCOUNT_CODE = "SAVE15"
DISCOUNT_PERCENTAGE = 0.15 # 15% discount
PRODUCT1_PRICE = 100.00
EXPECTED_SUCCESS_MESSAGE = f"Discount '{VALID_DISCOUNT_CODE}' applied successfully! You saved {int(DISCOUNT_PERCENTAGE * 100)}%!"
WAIT_TIMEOUT_SECONDS = 10

# --- Locators ---
LOCATORS = {
    "ADD_TO_CART_PRODUCT1_BUTTON": (By.CSS_SELECTOR, 'button.add-to-cart[data-product="1"]'),
    "DISCOUNT_CODE_INPUT": (By.ID, "discount-code"),
    "APPLY_DISCOUNT_BUTTON": (By.CLASS_NAME, "apply-discount"),
    "DISCOUNT_SUCCESS_MESSAGE": (By.ID, "discount-success"),
    "DISCOUNT_ERROR_MESSAGE": (By.ID, "discount-error"), # For completeness, though not tested in this scenario
    "SUBTOTAL_DISPLAY": (By.ID, "subtotal-display"),
    "SHIPPING_DISPLAY": (By.ID, "shipping-display"),
    "DISCOUNT_AMOUNT_DISPLAY": (By.ID, "discount-amount-display"),
    "TOTAL_PRICE_DISPLAY": (By.ID, "total-price-display")
}

# --- HTML Content with Embedded JavaScript for Dynamic Behavior ---
# This HTML content is enhanced with JavaScript to simulate cart functionality
# and dynamic price updates, which are necessary to fully test the discount logic.
HTML_CONTENT = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Checkout - E-Commerce Store</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }}
        .product {{
            border: 1px solid #ddd;
            padding: 15px;
            margin: 10px 0;
        }}
        .add-to-cart {{
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            cursor: pointer;
            margin: 5px;
        }}
        .discount-section {{
            margin: 20px 0;
            padding: 15px;
            background-color: #f9f9f9;
            border: 1px solid #ddd;
        }}
        .discount-input {{
            padding: 8px;
            width: 200px;
            margin-right: 10px;
        }}
        .apply-discount {{
            background-color: #2196F3;
            color: white;
            padding: 8px 15px;
            border: none;
            cursor: pointer;
        }}
        .error-message {{
            color: red;
            font-size: 12px;
            margin-top: 5px;
        }}
        .user-form {{
            margin: 20px 0;
        }}
        .form-group {{
            margin: 15px 0;
        }}
        .form-group label {{
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
        }}
        .form-group input {{
            width: 100%;
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
        .shipping-section, .payment-section {{
            margin: 20px 0;
            padding: 15px;
            border: 1px solid #ddd;
        }}
        .radio-group {{
            margin: 10px 0;
        }}
        .radio-group input[type="radio"] {{
            width: auto;
            margin-right: 10px;
        }}
        .pay-now {{
            background-color: #4CAF50;
            color: white;
            padding: 15px 30px;
            font-size: 16px;
            border: none;
            cursor: pointer;
            width: 100%;
            margin-top: 20px;
        }}
        .pay-now:hover {{
            background-color: #45a049;
        }}
        .success-message {{
            color: green;
            font-size: 18px;
            font-weight: bold;
            margin-top: 20px;
        }}
        .cart-summary {{
            margin: 20px 0;
            padding: 15px;
            background-color: #f0f0f0;
            border: 1px solid #ddd;
        }}
    </style>
</head>
<body>
    <h1>Checkout</h1>

    <div class="product">
        <h2>Product 1</h2>
        <p>Price: $<span id="product1-price">{PRODUCT1_PRICE:.2f}</span></p>
        <button class="add-to-cart" data-product="1" data-price="{PRODUCT1_PRICE}">Add to Cart</button>
    </div>

    <div class="product">
        <h2>Product 2</h2>
        <p>Price: $50.00</p>
        <button class="add-to-cart" data-product="2" data-price="50">Add to Cart</button>
    </div>

    <div class="cart-summary">
        <h3>Order Summary</h3>
        <p>Subtotal: $<span id="subtotal-display">0.00</span></p>
        <p>Shipping: $<span id="shipping-display">0.00</span></p>
        <p>Discount: $<span id="discount-amount-display">0.00</span></p>
        <p><strong>Total: $<span id="total-price-display">0.00</span></strong></p>
    </div>

    <div class="discount-section">
        <h3>Discount Code</h3>
        <input type="text" id="discount-code" class="discount-input" placeholder="Enter discount code">
        <button class="apply-discount" onclick="applyDiscount()">Apply Discount</button>
        <div id="discount-error" class="error-message" style="display: none;"></div>
        <div id="discount-success" class="success-message" style="display: none;"></div>
    </div>

    <div class="user-form">
        <h3>Customer Information</h3>
        <div class="form-group">
            <label for="name">Full Name *</label>
            <input type="text" id="name" name="name" required>
            <div id="name-error" class="error-message"></div>
        </div>
        <div class="form-group">
            <label for="email">Email *</label>
            <input type="email" id="email" name="email" required>
            <div id="email-error" class="error-message"></div>
        </div>
        <div class="form-group">
            <label for="phone">Phone Number</label>
            <input type="tel" id="phone" name="phone">
        </div>
    </div>

    <div class="shipping-section">
        <h3>Shipping Options</h3>
        <div class="radio-group">
            <input type="radio" id="standard-shipping" name="shipping" value="standard" checked>
            <label for="standard-shipping">Standard Shipping (Free)</label>
        </div>
        <div class="radio-group">
            <input type="radio" id="express-shipping" name="shipping" value="express">
            <label for="express-shipping">Express Shipping ($10)</label>
        </div>
    </div>

    <div class="payment-section">
        <h3>Payment Method</h3>
        <div class="radio-group">
            <input type="radio" id="credit-card" name="payment" value="credit" checked>
            <label for="credit-card">Credit Card</label>
        </div>
        <div class="radio-group">
            <input type="radio" id="paypal" name="payment" value="paypal">
            <label for="paypal">PayPal</label>
        </div>
    </div>

    <button class="pay-now" onclick="processPayment()">Pay Now</button>
    <div id="payment-success-message" class="success-message" style="display: none;">Payment Successful!</div>

    <script>
        let cart = [];
        let subtotal = 0;
        let shippingCost = 0;
        let discountPercentage = 0;
        let discountAmount = 0;
        let total = 0;

        // Ensure this constant matches the Python constant for test validity
        const JS_VALID_DISCOUNT_CODE = "{VALID_DISCOUNT_CODE}";

        function updateCartSummary() {{
            subtotal = cart.reduce((sum, item) => sum + item.price, 0);

            // Determine shipping cost based on selected radio button
            const standardShippingRadio = document.getElementById('standard-shipping');
            const expressShippingRadio = document.getElementById('express-shipping');
            if (standardShippingRadio && standardShippingRadio.checked) {{
                shippingCost = 0;
            }} else if (expressShippingRadio && expressShippingRadio.checked) {{
                shippingCost = 10;
            }} else {{
                shippingCost = 0; // Default to standard if neither is checked
            }}

            let currentTotalBeforeDiscount = subtotal + shippingCost;
            discountAmount = currentTotalBeforeDiscount * (discountPercentage / 100);
            total = currentTotalBeforeDiscount - discountAmount;

            document.getElementById('subtotal-display').innerText = subtotal.toFixed(2);
            document.getElementById('shipping-display').innerText = shippingCost.toFixed(2);
            document.getElementById('discount-amount-display').innerText = discountAmount.toFixed(2);
            document.getElementById('total-price-display').innerText = total.toFixed(2);
        }}

        // Event listeners for Add to Cart buttons
        document.querySelectorAll('.add-to-cart').forEach(button => {{
            button.addEventListener('click', function() {{
                const price = parseFloat(this.dataset.price);
                const product = this.dataset.product;
                cart.push({{ product: product, price: price }});
                updateCartSummary();
                // Hide discount messages when cart changes
                document.getElementById('discount-error').style.display = 'none';
                document.getElementById('discount-success').style.display = 'none';
            }});
        }});

        // Event listeners for shipping radio buttons
        document.querySelectorAll('input[name="shipping"]').forEach(radio => {{
            radio.addEventListener('change', updateCartSummary);
        }});

        function applyDiscount() {{
            const discountCodeInput = document.getElementById('discount-code');
            const discountErrorDiv = document.getElementById('discount-error');
            const discountSuccessDiv = document.getElementById('discount-success');

            // Reset messages
            discountErrorDiv.style.display = 'none';
            discountSuccessDiv.style.display = 'none';
            discountSuccessDiv.innerText = '';

            const code = discountCodeInput.value.trim();

            if (code === JS_VALID_DISCOUNT_CODE) {{
                discountPercentage = 15;
                discountSuccessDiv.innerText = `Discount '${code}' applied successfully! You saved ${{discountPercentage}}%!`;
                discountSuccessDiv.style.display = 'block';
                discountErrorDiv.style.display = 'none';
            }} else if (code === '') {{
                discountPercentage = 0;
                discountErrorDiv.innerText = 'Please enter a discount code.';
                discountErrorDiv.style.display = 'block';
            }} else {{
                discountPercentage = 0;
                discountErrorDiv.innerText = 'Invalid discount code.';
                discountErrorDiv.style.display = 'block';
            }}
            updateCartSummary(); // Recalculate total after applying discount
        }}

        function processPayment() {{
            // Placeholder for actual payment processing logic
            const payNowButton = document.querySelector('.pay-now');
            const paymentSuccessMessage = document.getElementById('payment-success-message');

            payNowButton.style.display = 'none';
            paymentSuccessMessage.style.display = 'block';
        }}

        // Initial update when page loads to set default values
        document.addEventListener('DOMContentLoaded', updateCartSummary);
    </script>
</body>
</html>
"""

class TestDiscountCodeFeature(unittest.TestCase):
    """
    Test suite for the Discount Code feature on the checkout page.
    """
    driver = None
    temp_html_file_path = None

    @classmethod
    def setUpClass(cls):
        """
        Set up the WebDriver for all tests in this class.
        Creates a temporary HTML file from the provided content.
        """
        # Create a temporary HTML file
        try:
            fd, path = tempfile.mkstemp(suffix=".html", prefix="checkout_page_")
            with os.fdopen(fd, 'w', encoding='utf-8') as tmp:
                tmp.write(HTML_CONTENT)
            cls.temp_html_file_path = f"file:///{path}"
            print(f"Temporary HTML file created at: {cls.temp_html_file_path}")
        except IOError as e:
            cls.fail(f"Failed to create temporary HTML file: {e}")

        # Configure Chrome options
        options = webdriver.ChromeOptions()
        options.headless = RUN_HEADLESS
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--start-maximized")
        # options.add_argument("--incognito") # Optional: run in incognito mode

        try:
            service = Service(ChromeDriverManager().install())
            cls.driver = webdriver.Chrome(service=service, options=options)
            # Set implicit wait, but prefer explicit waits for specific elements
            cls.driver.implicitly_wait(WAIT_TIMEOUT_SECONDS)
            print("WebDriver initialized successfully.")
        except Exception as e:
            cls.fail(f"Failed to initialize WebDriver: {e}")

    @classmethod
    def tearDownClass(cls):
        """
        Quit the WebDriver and clean up the temporary HTML file after all tests.
        """
        if cls.driver:
            print("Quitting WebDriver.")
            cls.driver.quit()
        if cls.temp_html_file_path and os.path.exists(cls.temp_html_file_path.replace("file:///", "")):
            try:
                os.remove(cls.temp_html_file_path.replace("file:///", ""))
                print(f"Temporary HTML file removed: {cls.temp_html_file_path}")
            except OSError as e:
                print(f"Error removing temporary HTML file {cls.temp_html_file_path}: {e}")

    def setUp(self):
        """
        Navigate to the checkout page before each test method.
        """
        try:
            self.driver.get(self.temp_html_file_path)
            # Wait for a core element to confirm the page has loaded
            WebDriverWait(self.driver, WAIT_TIMEOUT_SECONDS).until(
                EC.presence_of_element_located(LOCATORS["TOTAL_PRICE_DISPLAY"])
            )
            print(f"Navigated to: {self.temp_html_file_path}")
        except WebDriverException as e:
            self.fail(f"Failed to load page {self.temp_html_file_path}: {e}")

    def take_screenshot(self, test_name):
        """
        Captures a screenshot and saves it to the 'screenshots' directory.
        """
        screenshots_dir = "screenshots"
        if not os.path.exists(screenshots_dir):
            os.makedirs(screenshots_dir)
        screenshot_path = os.path.join(screenshots_dir, f"{test_name}_failure_{time.strftime('%Y%m%d-%H%M%S')}.png")
        try:
            self.driver.save_screenshot(screenshot_path)
            print(f"Screenshot saved to: {screenshot_path}")
        except WebDriverException as e:
            print(f"Failed to capture screenshot: {e}")

    def tearDown(self):
        """
        Captures screenshot on test failure.
        """
        # Check if the test method encountered an error
        # _outcome.errors is a list of tuples: [(test_method, (type, value, traceback))]
        for method, error_tuple in self._outcome.errors:
            if error_tuple: # If error_tuple is not None, an error occurred
                test_method_name = self._testMethodName
                print(f"Test '{test_method_name}' failed. Capturing screenshot.")
                self.take_screenshot(test_method_name)
                # You can also log the full traceback if needed
                # import traceback
                # traceback.print_exception(type(error_tuple[1]), error_tuple[1], error_tuple[2])


    def test_apply_valid_discount_code_save15(self):
        """
        Test Scenario: Apply the valid discount code 'SAVE15'.
        Expected Result: The total price is reduced by 15% and a success message is displayed.
        """
        print(f"\n--- Running Test: {self._testMethodName} ---")
        try:
            # 1. Add Product 1 to the cart to establish an initial total
            add_to_cart_btn = WebDriverWait(self.driver, WAIT_TIMEOUT_SECONDS).until(
                EC.element_to_be_clickable(LOCATORS["ADD_TO_CART_PRODUCT1_BUTTON"])
            )
            add_to_cart_btn.click()
            print(f"Action: Clicked 'Add to Cart' for Product 1 (Price: ${PRODUCT1_PRICE:.2f}).")

            # Wait for the subtotal/total to update after adding the product
            # The JS sets subtotal-display to PRODUCT1_PRICE (100.00) if no other products, shipping 0 by default.
            WebDriverWait(self.driver, WAIT_TIMEOUT_SECONDS).until(
                EC.text_to_be_present_in_element(LOCATORS["SUBTOTAL_DISPLAY"], f"{PRODUCT1_PRICE:.2f}")
            )

            # Retrieve initial total price from the UI
            initial_total_str = self.driver.find_element(*LOCATORS["TOTAL_PRICE_DISPLAY"]).text
            initial_total = float(initial_total_str)
            print(f"Info: Initial total price before discount: ${initial_total:.2f}")
            # Assert initial total is correct (Product 1 price + 0 shipping)
            self.assertEqual(initial_total, PRODUCT1_PRICE,
                             f"Initial total should be ${PRODUCT1_PRICE:.2f} but found ${initial_total:.2f}.")


            # 2. Enter the valid discount code
            discount_input = WebDriverWait(self.driver, WAIT_TIMEOUT_SECONDS).until(
                EC.visibility_of_element_located(LOCATORS["DISCOUNT_CODE_INPUT"])
            )
            discount_input.send_keys(VALID_DISCOUNT_CODE)
            print(f"Action: Entered discount code: '{VALID_DISCOUNT_CODE}'.")

            # 3. Click the "Apply Discount" button
            apply_discount_btn = WebDriverWait(self.driver, WAIT_TIMEOUT_SECONDS).until(
                EC.element_to_be_clickable(LOCATORS["APPLY_DISCOUNT_BUTTON"])
            )
            apply_discount_btn.click()
            print("Action: Clicked 'Apply Discount' button.")

            # 4. Verify the success message is displayed and correct
            discount_success_message_element = WebDriverWait(self.driver, WAIT_TIMEOUT_SECONDS).until(
                EC.visibility_of_element_located(LOCATORS["DISCOUNT_SUCCESS_MESSAGE"])
            )
            self.assertTrue(discount_success_message_element.is_displayed(), "Assertion Failed: Discount success message should be displayed.")
            self.assertEqual(discount_success_message_element.text.strip(), EXPECTED_SUCCESS_MESSAGE,
                             f"Assertion Failed: Expected success message: '{EXPECTED_SUCCESS_MESSAGE}' but got '{discount_success_message_element.text.strip()}'.")
            print(f"Verification: Discount success message verified: '{discount_success_message_element.text.strip()}'.")


            # 5. Verify the total price is reduced by 15%
            # Calculate the expected discounted total based on the initial total
            expected_discounted_total = round(initial_total * (1 - DISCOUNT_PERCENTAGE), 2)

            # Wait for the total price display to update to the expected discounted value
            # This is a custom explicit wait for the text content to match the expected value
            WebDriverWait(self.driver, WAIT_TIMEOUT_SECONDS).until(
                lambda driver: float(driver.find_element(*LOCATORS["TOTAL_PRICE_DISPLAY"]).text) == expected_discounted_total
            )

            final_total_str = self.driver.find_element(*LOCATORS["TOTAL_PRICE_DISPLAY"]).text
            final_total = float(final_total_str)
            print(f"Info: Final total price after discount: ${final_total:.2f}")

            # Use assertAlmostEqual for floating-point comparisons
            self.assertAlmostEqual(final_total, expected_discounted_total, places=2,
                                   f"Assertion Failed: Expected total price to be ${expected_discounted_total:.2f} but got ${final_total:.2f}.")
            print(f"Verification: Total price reduction by {int(DISCOUNT_PERCENTAGE * 100)}% verified. Final total: ${final_total:.2f}.")

            print(f"--- Test '{self._testMethodName}' PASSED ---")

        except (TimeoutException, NoSuchElementException) as e:
            # Specific Selenium element not found or timed out
            self.fail(f"Test failed due to element interaction error: {e}")
        except WebDriverException as e:
            # Other WebDriver related issues
            self.fail(f"Test failed due to WebDriver error: {e}")
        except AssertionError as e:
            # Assertion failures
            self.fail(f"Test failed due to an assertion error: {e}")
        except Exception as e:
            # Catch any other unexpected errors
            self.fail(f"Test failed due to an unexpected error: {e}")

if __name__ == "__main__":
    # To run the test suite directly
    suite = unittest.TestSuite()
    suite.addTest(unittest.makeSuite(TestDiscountCodeFeature))

    # Use TextTestRunner for command-line output
    runner = unittest.TextTestRunner(verbosity=2) # verbosity=2 shows more detailed test output
    runner.run(suite)
```