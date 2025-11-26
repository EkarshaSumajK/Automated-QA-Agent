```python
import unittest
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

class TestDiscountCodeApplication(unittest.TestCase):
    """
    Test scenario: Apply a valid discount code 'SAVE15' and verify a 15% reduction in total price.
    """

    def setUp(self):
        """
        Set up the WebDriver and navigate to the local checkout HTML file.
        The HTML content is dynamically created as a temporary file for self-contained execution.
        """
        try:
            # Initialize Chrome WebDriver (ensure chromedriver is in PATH or specify path)
            self.driver = webdriver.Chrome() 
            self.driver.maximize_window()
            # WebDriverWait for explicit waits
            self.wait = WebDriverWait(self.driver, 10)

            # Provided HTML content
            html_content = """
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
                    /* JavaScript to make elements interactive */
                    #cart-items { list-style: none; padding: 0; }
                    #cart-items li { display: flex; justify-content: space-between; margin-bottom: 5px; }
                </style>
            </head>
            <body>
                <h1>Checkout</h1>
                
                <div id="products-list">
                    <h2>Products</h2>
                    <div class="product" data-product-id="prod1">
                        <h3>Gadget Pro</h3>
                        <p>A high-performance gadget for everyday use.</p>
                        <p>Price: <span class="price-value">$99.99</span></p>
                        <button class="add-to-cart">Add to Cart</button>
                    </div>
                    <div class="product" data-product-id="prod2">
                        <h3>Super Widget</h3>
                        <p>An essential widget for every home.</p>
                        <p>Price: <span class="price-value">$29.99</span></p>
                        <button class="add-to-cart">Add to Cart</button>
                    </div>
                </div>
            
                <div class="cart-section">
                    <h2>Your Cart</h2>
                    <ul id="cart-items">
                        <!-- Cart items will be dynamically added here by JavaScript -->
                    </ul>
                    <div class="summary">
                        <h4>Order Summary</h4>
                        <p>Total: <span id="cart-total">$0.00</span></p>
                    </div>
                </div>
            
                <div class="discount-section">
                    <h4>Discount Code</h4>
                    <input type="text" id="discount-code-input" placeholder="Enter discount code">
                    <button class="apply-discount">Apply Discount</button>
                    <div id="discount-message" class="error-message"></div>
                </div>
            
                <div class="user-form">
                    <h2>Shipping Information</h2>
                    <div class="form-group">
                        <label for="name">Full Name:</label>
                        <input type="text" id="name" name="name" required>
                    </div>
                    <div class="form-group">
                        <label for="email">Email:</label>
                        <input type="email" id="email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label for="address">Address:</label>
                        <input type="text" id="address" name="address" required>
                    </div>
                </div>
            
                <div class="shipping-section">
                    <h2>Shipping Method</h2>
                    <div class="radio-group">
                        <input type="radio" id="standard-shipping" name="shipping" value="standard" checked>
                        <label for="standard-shipping">Standard Shipping (Free)</label>
                    </div>
                    <div class="radio-group">
                        <input type="radio" id="express-shipping" name="shipping" value="express">
                        <label for="express-shipping">Express Shipping ($10.00)</label>
                    </div>
                </div>
            
                <div class="payment-section">
                    <h2>Payment Information</h2>
                    <div class="form-group">
                        <label for="card-number">Card Number:</label>
                        <input type="text" id="card-number" name="card-number" required>
                    </div>
                    <div class="form-group">
                        <label for="expiry-date">Expiry Date (MM/YY):</label>
                        <input type="text" id="expiry-date" name="expiry-date" placeholder="MM/YY" required>
                    </div>
                    <div class="form-group">
                        <label for="cvv">CVV:</label>
                        <input type="text" id="cvv" name="cvv" required>
                    </div>
                    <button id="pay-now-button" class="add-to-cart">Pay Now</button>
                    <div id="payment-message" style="margin-top: 10px; font-weight: bold;"></div>
                </div>
            
                <script>
                    document.addEventListener('DOMContentLoaded', () => {
                        const cartItemsList = document.getElementById('cart-items');
                        const cartTotalSpan = document.getElementById('cart-total');
                        const discountCodeInput = document.getElementById('discount-code-input');
                        const applyDiscountButton = document.querySelector('.apply-discount');
                        const discountMessage = document.getElementById('discount-message');
                        const payNowButton = document.getElementById('pay-now-button');
                        const paymentMessage = document.getElementById('payment-message');
            
                        let cart = [];
                        let total = 0;
                        let discountApplied = false;
            
                        function updateCartDisplay() {
                            cartItemsList.innerHTML = '';
                            total = 0;
                            cart.forEach(item => {
                                const li = document.createElement('li');
                                li.innerHTML = `<span>${item.name}</span> <span>$${item.price.toFixed(2)}</span>`;
                                cartItemsList.appendChild(li);
                                total += item.price;
                            });
                            cartTotalSpan.textContent = `$${total.toFixed(2)}`;
                            applyDiscountButton.disabled = cart.length === 0 || discountApplied; // Disable if no items or discount already applied
                            discountCodeInput.disabled = discountApplied;
                        }
            
                        function applyDiscount(code) {
                            if (cart.length === 0) {
                                discountMessage.textContent = 'Please add items to your cart before applying a discount.';
                                discountMessage.style.color = 'red';
                                return;
                            }
                            if (code === 'SAVE15' && !discountApplied) {
                                total *= 0.85; // 15% discount
                                cartTotalSpan.textContent = `$${total.toFixed(2)}`;
                                discountMessage.textContent = 'Discount "SAVE15" applied! You saved 15%.';
                                discountMessage.style.color = 'green';
                                discountApplied = true;
                                applyDiscountButton.disabled = true;
                                discountCodeInput.disabled = true;
                            } else if (code === 'SAVE15' && discountApplied) {
                                 discountMessage.textContent = 'Discount already applied.';
                                 discountMessage.style.color = 'orange';
                            }
                            else {
                                discountMessage.textContent = 'Invalid discount code.';
                                discountMessage.style.color = 'red';
                            }
                        }
            
                        document.querySelectorAll('.add-to-cart').forEach(button => {
                            button.addEventListener('click', (event) => {
                                const productDiv = event.target.closest('.product');
                                const productName = productDiv.querySelector('h3').textContent;
                                const productPrice = parseFloat(productDiv.querySelector('.price-value').textContent.replace('$', ''));
                                
                                cart.push({ name: productName, price: productPrice });
                                updateCartDisplay();
                                
                                // Reset discount state if new item added after discount applied (re-evaluate business logic if complex)
                                // For this test, we assume discount applies only to the total *at the time of application*.
                                // Adding new items after discount means the discount is not automatically reapplied to new items.
                                // To keep the test simple, we ensure the product is added *before* the discount is applied.
                            });
                        });
            
                        applyDiscountButton.addEventListener('click', () => {
                            const code = discountCodeInput.value.trim();
                            applyDiscount(code);
                        });
            
                        payNowButton.addEventListener('click', () => {
                            // Simple form validation check
                            const name = document.getElementById('name').value;
                            const email = document.getElementById('email').value;
                            const address = document.getElementById('address').value;
                            const cardNumber = document.getElementById('card-number').value;
                            const expiryDate = document.getElementById('expiry-date').value;
                            const cvv = document.getElementById('cvv').value;
            
                            if (!name || !email || !address || !cardNumber || !expiryDate || !cvv) {
                                paymentMessage.textContent = 'Please fill in all required payment and shipping fields.';
                                paymentMessage.style.color = 'red';
                            } else {
                                paymentMessage.textContent = 'Payment Successful!';
                                paymentMessage.style.color = 'green';
                                // In a real app, this would involve API calls, etc.
                            }
                        });
            
                        updateCartDisplay(); // Initialize cart display
                    });
                </script>
            </body>
            </html>
            """
            
            # Create a temporary HTML file
            self.html_file_name = "checkout_test_page.html"
            self.html_file_path = os.path.abspath(self.html_file_name)
            with open(self.html_file_path, "w") as f:
                f.write(html_content)
            
            # Navigate to the temporary HTML file
            self.driver.get(f"file:///{self.html_file_path}")

        except WebDriverException as e:
            self.fail(f"Failed to initialize WebDriver or load page: {e}. "
                      "Ensure Chrome is installed and chromedriver is in your system's PATH.")
        except Exception as e:
            self.fail(f"An unexpected error occurred during setup: {e}")

    def tearDown(self):
        """
        Close the browser and remove the temporary HTML file.
        """
        try:
            if self.driver:
                self.driver.quit()
        finally:
            if os.path.exists(self.html_file_path):
                os.remove(self.html_file_path)

    def _get_current_total(self) -> float:
        """
        Helper method to get and parse the current total from the cart.
        Waits for the cart total element to be visible.
        """
        total_element = self.wait.until(EC.visibility_of_element_located((By.ID, "cart-total")))
        return float(total_element.text.replace('$', ''))

    def test_apply_valid_discount_code_save15(self):
        """
        Test that applying the 'SAVE15' discount code correctly reduces the total price by 15%.
        """
        print("\n--- Starting Test: Apply 'SAVE15' Discount ---")

        # 1. Add 'Gadget Pro' to the cart to establish an initial total price
        print("1. Adding 'Gadget Pro' to cart...")
        gadget_pro_add_button = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-product-id='prod1'] .add-to-cart"))
        )
        gadget_pro_add_button.click()
        
        # Wait for the cart total to update and retrieve the initial total
        initial_total = self._get_current_total()
        print(f"   Initial cart total: ${initial_total:.2f}")
        # Assert that the initial total is greater than 0, confirming product was added
        self.assertGreater(initial_total, 0, "Cart total should be greater than $0.00 after adding a product.")
        
        # The price of Gadget Pro is $99.99, so initial_total should be 99.99
        self.assertAlmostEqual(initial_total, 99.99, places=2, msg="Initial cart total does not match expected product price.")

        # 2. Locate the discount code input field and enter 'SAVE15'
        print("2. Entering discount code 'SAVE15'...")
        discount_input = self.wait.until(
            EC.visibility_of_element_located((By.ID, "discount-code-input"))
        )
        discount_input.send_keys("SAVE15")

        # 3. Locate and click the "Apply Discount" button
        print("3. Clicking 'Apply Discount' button...")
        apply_discount_button = self.wait.until(
            EC.element_to_be_clickable((By.CLASS_NAME, "apply-discount"))
        )
        apply_discount_button.click()

        # 4. Wait for the cart total to update (i.e., become less than the initial total)
        print("4. Waiting for cart total to update after discount...")
        try:
            self.wait.until(
                lambda driver: self._get_current_total() < initial_total
            )
        except TimeoutException:
            self.fail("Cart total did not update or decrease after applying discount within the timeout.")

        # 5. Retrieve the new total price after the discount has been applied
        new_total = self._get_current_total()
        print(f"   Cart total after discount: ${new_total:.2f}")

        # 6. Calculate the expected discounted price (15% off)
        expected_discounted_total = initial_total * (1 - 0.15)
        print(f"   Expected discounted total (15% off ${initial_total:.2f}): ${expected_discounted_total:.2f}")

        # 7. Assert that the new total is approximately equal to the expected discounted total
        self.assertAlmostEqual(new_total, expected_discounted_total, places=2,
                               msg=f"Expected total ${expected_discounted_total:.2f}, but got ${new_total:.2f} after discount.")
        
        # Optional: Verify the discount success message
        discount_message_element = self.wait.until(EC.visibility_of_element_located((By.ID, "discount-message")))
        self.assertIn("Discount", discount_message_element.text)
        self.assertIn("applied", discount_message_element.text)
        self.assertIn("15%", discount_message_element.text)
        # Check if the message color indicates success (green in the provided JS)
        self.assertIn("green", discount_message_element.get_attribute("style"), 
                      "Discount message color should be green for success.")

        print("--- Test Finished Successfully: Total price was reduced by 15% as expected. ---")

if __name__ == '__main__':
    unittest.main()
```