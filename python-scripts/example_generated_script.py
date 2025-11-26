from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time

def test_discount_code():
    """
    Test Case: Apply valid discount code SAVE15
    Expected: 15% discount applied, total updated
    """
    # Initialize WebDriver
    driver = webdriver.Chrome()
    driver.maximize_window()
    
    try:
        # Navigate to checkout page
        driver.get("file:///path/to/checkout.html")
        
        # Wait for page to load
        wait = WebDriverWait(driver, 10)
        
        # Enter discount code
        discount_input = wait.until(
            EC.presence_of_element_located((By.ID, "discount-code"))
        )
        discount_input.clear()
        discount_input.send_keys("SAVE15")
        
        # Click apply discount button
        apply_button = driver.find_element(By.CLASS_NAME, "apply-discount")
        apply_button.click()
        
        # Wait for discount to be applied
        time.sleep(1)
        
        # Verify success message
        success_div = driver.find_element(By.ID, "discount-success")
        assert "Discount applied" in success_div.text, "Discount not applied"
        assert success_div.value_of_css_property("color") == "rgba(0, 128, 0, 1)", "Success message not green"
        
        print("Test passed: Discount code applied successfully")
        
    except Exception as e:
        print(f"Test failed: {e}")
        raise
    finally:
        driver.quit()

if __name__ == "__main__":
    test_discount_code()
