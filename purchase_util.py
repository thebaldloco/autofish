# purchase_util.py
import cv2
import time
import keyboard
import pyautogui
import numpy as np
from window_util import *
from color_util import *
from config import *
from utils import save_screenshot

class PurchaseManager:
    def __init__(self):
        self.rod_level = ROD_LEVEL
        self.bait_level = BAIT_LEVEL
        
    def set_equipment_levels(self, rod_level=1, bait_level=1):
        """Set preferred equipment levels"""
        self.rod_level = rod_level
        self.bait_level = bait_level
        
    def find_pic(self, screenshot_cv, template_path, confidence=0.4):
        """Template matching function from the other bot"""
        try:
            template = cv2.imread(template_path)
            if template is None:
                log(f"Cannot read template image: {template_path}")
                return None
                
            template_height, template_width = template.shape[:2]
            
            # Use the template as-is (no scaling for now)
            result = cv2.matchTemplate(screenshot_cv, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= confidence:
                top_left = max_loc
                window_info = {
                    'left': top_left[0],
                    'top': top_left[1],
                    'width': template_width,
                    'height': template_height,
                    'confidence': max_val
                }
                return window_info
            else:
                return None
        except Exception as e:
            log(f"Error in find_pic: {e}")
            return None
    
    def search_and_click(self, template_path, confidence=0.7, delay=0.5, max_attempts=3):
        """Search for template and click on it"""
        for attempt in range(max_attempts):
            screenshot = pyautogui.screenshot()
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            result = self.find_pic(screenshot_cv, template_path, confidence)
            if result:
                x = result['left'] + result['width'] // 2
                y = result['top'] + result['height'] // 2
                
                pyautogui.moveTo(x, y)
                pyautogui.click()
                log(f"Clicked {template_path} at ({x}, {y}) - confidence: {result['confidence']:.3f}")
                time.sleep(delay)
                return True
                
            time.sleep(0.5)
            
        log(f"Failed to find {template_path} after {max_attempts} attempts")
        return False
    
    def youganma(self, yugan_region, yuer_region):
        """Check if we have rod and bait - adapted from the other bot"""
        try:
            # Check rod
            screenshot = pyautogui.screenshot(region=yugan_region)
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            nogan_result = self.find_pic(screenshot_cv, "assets/nogan.png", confidence=0.8)
            if nogan_result:
                log("❌ No fishing rod detected")
                self.purchase_rod()
                return False
            else:
                log("✅ Fishing rod OK")
            
            # Check bait  
            screenshot = pyautogui.screenshot(region=yuer_region)
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            nogan_result = self.find_pic(screenshot_cv, "assets/nogan.png", confidence=0.8)
            if nogan_result:
                log("❌ No bait detected")
                self.purchase_bait()
                return False
            else:
                log("✅ Bait OK")
            
            return True
            
        except Exception as e:
            log(f"Error in youganma: {e}")
            return False
    
    def purchase_rod(self):
        """Purchase fishing rod"""
        try:
            log(f"Purchasing rod level {self.rod_level}")
            # Open shop with M key
            pyautogui.keyDown('m')
            time.sleep(0.1)
            pyautogui.keyUp('m')
            time.sleep(2)

            # NEW STEP: Click the 'Go To Purchase' button for rod
            if not self.search_and_click("assets/Purchase_Rod.PNG", confidence=0.7, delay=1, max_attempts=3):
                log("Failed to find 'Go To Purchase' for rod. Aborting rod purchase.")
                return False

            # Now proceed to purchase the specific rod level
            rod_templates = {
                1: "assets/Purchase_L1.PNG",
                2: "assets/Purchase_L2.PNG", 
                3: "assets/Purchase_L3.PNG"
            }
            
            template_path = rod_templates.get(self.rod_level, rod_templates[1])
            
            # Use the other bot's purchase flow
            self.complete_purchase_flow(template_path, 'rod')
            log("✅ Rod purchase completed")
            return True
            
        except Exception as e:
            log(f"Error purchasing rod: {e}")
            return False
    
    def purchase_bait(self):
        """Purchase bait based on level"""
        try:
            log(f"Purchasing bait level {self.bait_level}")
            
            # Open shop with N key (from other bot)
            pyautogui.keyDown('n')
            time.sleep(0.1)
            pyautogui.keyUp('n')
            time.sleep(2)
            
            # Select bait based on level
            bait_templates = {
                1: "assets/Purchase_B1.PNG",
                2: "assets/Purchase_B2.PNG",
                3: "assets/Purchase_B3.PNG"
            }
            
            template_path = bait_templates.get(self.bait_level, bait_templates[1])
            
            # Use the other bot's purchase flow
            self.complete_purchase_flow(template_path, 'bait')
            log("✅ Bait purchase completed")
            return True
            
        except Exception as e:
            log(f"Error purchasing bait: {e}")
            return False
    
    def complete_purchase_flow(self, item_template, item_type):
        """Complete purchase flow adapted from the other bot"""
        try:
            # Step 1: Find and click the item
            if not self.search_and_click(item_template, confidence=0.7, delay=1):
                log(f"Failed to find {item_template}")
                return False
            
            # Step 2: Click purchase/number selection
            self.search_and_click("assets/shop_num.png", confidence=0.8, delay=0.5)
            
            # Step 3: Enter quantity (200 as in the other bot)
            self.search_and_click("assets/shop_2.png", confidence=0.8, delay=0.2)
            self.search_and_click("assets/shop_0.png", confidence=0.8, delay=0.2)
            self.search_and_click("assets/shop_0.png", confidence=0.8, delay=0.2)
            
            # Step 4: Confirm
            self.search_and_click("assets/shop_OK.png", confidence=0.8, delay=0.5)
            self.search_and_click("assets/shop_buy.png", confidence=0.8, delay=0.5)
            
            # Step 5: Additional confirmation for bait
            if item_type == 'bait':
                self.search_and_click("assets/shop_yes.png", confidence=0.8, delay=0.5)
            
            # Step 6: Close shop
            self.search_and_click("assets/shop_x.png", confidence=0.8, delay=0.5)
            
            return True
            
        except Exception as e:
            log(f"Error in purchase flow: {e}")
            return False
    
    def get_equipment_regions(self, game_window):
        """Calculate equipment regions based on the other bot's logic"""
        # These ratios come from the other bot's fish_area_cac function
        yuer_region = (
            int(game_window[0] + 0.715 * game_window[2]),
            int(game_window[1] + 0.915 * game_window[3]),
            int(0.05 * 9 / 16 * game_window[2]),
            int(0.05 * game_window[3]),
        )
        
        yugan_region = (
            int(game_window[0] + 0.855 * game_window[2]),
            int(game_window[1] + 0.915 * game_window[3]),
            int(0.05 * 9 / 16 * game_window[2]),
            int(0.05 * game_window[3]),
        )
        
        return yuer_region, yugan_region
    
    def check_and_purchase_equipment(self, hwnd, window, width, height):
        """Main method to check and purchase equipment"""
        try:
            # Get game window coordinates
            client_rect = get_client_rect(hwnd)
            game_window = (client_rect[0], client_rect[1], width, height)
            
            # Get equipment regions
            yuer_region, yugan_region = self.get_equipment_regions(game_window)
            
            # Check equipment and purchase if needed
            equipment_ok = self.youganma(yugan_region, yuer_region)
            
            if not equipment_ok:
                log("Equipment purchase was attempted")
                return True  # Return True because we attempted purchase
            else:
                log("Equipment is OK")
                return False
                
        except Exception as e:
            log(f"Error in check_and_purchase_equipment: {e}")
            return False

# Global instance
purchase_manager = PurchaseManager()