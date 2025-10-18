# shop_util.py
import cv2
import time
import keyboard
import random
from window_util import *
from color_util import *
from config import *

class ShopManager:
    def __init__(self):
        self.rod_level = ROD_LEVEL
        self.bait_level = BAIT_LEVEL
        
    def set_equipment_levels(self, rod_level=1, bait_level=1):
        """Set preferred equipment levels"""
        self.rod_level = rod_level
        self.bait_level = bait_level
        
    def match_template_anywhere(self, full_img, template_path, match_method=cv2.TM_CCOEFF_NORMED):
        """Match template anywhere in the image"""
        try:
            template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
            if template is None:
                log(f"Template not found: {template_path}")
                return 0, (0, 0), (0, 0)
                
            full_gray = cv2.cvtColor(full_img, cv2.COLOR_BGR2GRAY)
            
            # Search entire image
            res = cv2.matchTemplate(full_gray, template, match_method)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
            best_score = max_val if match_method in [cv2.TM_CCOEFF_NORMED, cv2.TM_CCORR_NORMED] else -min_val
            
            return best_score, max_loc, template.shape
        except Exception as e:
            log(f"Error in match_template_anywhere: {e}")
            return 0, (0, 0), (0, 0)
    
    def click_template(self, hwnd, full_img, template_path, width, height, confidence=0.7):
        """Find and click on a template image"""
        try:
            score, location, shape = self.match_template_anywhere(full_img, template_path)
            
            if score > confidence:
                # Calculate click position (center of template)
                x = location[0] + shape[1] // 2
                y = location[1] + shape[0] // 2
                
                click_mouse_window(hwnd, x, y)
                log(f"Clicked template: {template_path} at ({x}, {y}) with score: {score:.3f}")
                return True
            else:
                log(f"Template not found: {template_path} (score: {score:.3f})")
                return False
                
        except Exception as e:
            log(f"Error clicking template: {e}")
            return False
    
    def open_shop(self, hwnd, window, width, height):
        """Open the shop interface"""
        try:
            log("Opening shop...")
            window.activate()
            time.sleep(0.5)
            
            # Press shop key
            keyboard.press(SHOP_KEY)
            time.sleep(0.1)
            keyboard.release(SHOP_KEY)
            time.sleep(SHOP_OPEN_DELAY)
            
            # Verify shop opened by checking for shop elements
            full_img = capture_window(hwnd)
            if full_img is None:
                return False
                
            # Check for common shop elements
            shop_indicators = [
                "assets/Purchase_Rod.PNG",  # "Go to purchase" text
                "assets/Purchase_L1.PNG",   # Any rod image
                "assets/Purchase_B1.PNG"    # Any bait image
            ]
            
            for indicator in shop_indicators:
                score, _, _ = self.match_template_anywhere(full_img, indicator)
                if score > 0.7:
                    log("✅ Shop opened successfully")
                    return True
                    
            log("❌ Shop may not have opened properly")
            return False
            
        except Exception as e:
            log(f"Error opening shop: {e}")
            return False
    
    def navigate_to_rods(self, hwnd, width, height):
        """Navigate to fishing rods section"""
        try:
            # Click on fishing equipment tab (adjust position as needed)
            rod_tab_x, rod_tab_y = get_scale_point(ROD_SHOP_TAB_POS, width, height)
            click_mouse_window(hwnd, rod_tab_x, rod_tab_y)
            time.sleep(1)
            return True
        except Exception as e:
            log(f"Error navigating to rods: {e}")
            return False
    
    def navigate_to_bait(self, hwnd, width, height):
        """Navigate to bait section"""
        try:
            # Click on bait tab (adjust position as needed)
            bait_tab_x, bait_tab_y = get_scale_point(BAIT_SHOP_TAB_POS, width, height)
            click_mouse_window(hwnd, bait_tab_x, bait_tab_y)
            time.sleep(1)
            return True
        except Exception as e:
            log(f"Error navigating to bait: {e}")
            return False
    
    def purchase_rod(self, hwnd, width, height):
        """Purchase fishing rod based on configured level"""
        try:
            log(f"Purchasing rod level {self.rod_level}")
            
            if not self.navigate_to_rods(hwnd, width, height):
                return False
            
            # Select rod based on level
            rod_templates = {
                1: "assets/Purchase_L1.PNG",  # Regular Fishing Pole
                2: "assets/Purchase_L2.PNG",  # Sturdy Fishing Pole  
                3: "assets/Purchase_L3.PNG"   # Flexible Fishing Pole
            }
            
            template_path = rod_templates.get(self.rod_level, rod_templates[1])
            full_img = capture_window(hwnd)
            if full_img is None:
                return False
                
            if self.click_template(hwnd, full_img, template_path, width, height, confidence=0.7):
                log(f"✅ Selected rod level {self.rod_level}")
                time.sleep(1)
                
                # Complete purchase
                if self.complete_purchase(hwnd, width, height):
                    log("✅ Rod purchased successfully")
                    return True
                    
            log("❌ Failed to purchase rod")
            return False
            
        except Exception as e:
            log(f"Error purchasing rod: {e}")
            return False
    
    def purchase_bait(self, hwnd, width, height):
        """Purchase bait based on configured level"""
        try:
            log(f"Purchasing bait level {self.bait_level}")
            
            if not self.navigate_to_bait(hwnd, width, height):
                return False
            
            # Select bait based on level
            bait_templates = {
                1: "assets/Purchase_B1.PNG",  # Regular Bait
                2: "assets/Purchase_B2.PNG",  # Precise Bait
                3: "assets/Purchase_B3.PNG"   # Special Bait
            }
            
            template_path = bait_templates.get(self.bait_level, bait_templates[1])
            full_img = capture_window(hwnd)
            if full_img is None:
                return False
                
            if self.click_template(hwnd, full_img, template_path, width, height, confidence=0.7):
                log(f"✅ Selected bait level {self.bait_level}")
                time.sleep(1)
                
                # Complete purchase
                if self.complete_purchase(hwnd, width, height):
                    log("✅ Bait purchased successfully")
                    return True
                    
            log("❌ Failed to purchase bait")
            return False
            
        except Exception as e:
            log(f"Error purchasing bait: {e}")
            return False
    
    def complete_purchase(self, hwnd, width, height):
        """Complete the purchase process"""
        try:
            # Click purchase button
            purchase_x, purchase_y = get_scale_point(SHOP_PURCHASE_POS, width, height)
            click_mouse_window(hwnd, purchase_x, purchase_y)
            time.sleep(1)
            
            # Confirm purchase
            confirm_x, confirm_y = get_scale_point(SHOP_CONFIRM_POS, width, height)
            click_mouse_window(hwnd, confirm_x, confirm_y)
            time.sleep(1)
            
            # Close shop
            close_x, close_y = get_scale_point(SHOP_CLOSE_POS, width, height)
            click_mouse_window(hwnd, close_x, close_y)
            time.sleep(1)
            
            return True
            
        except Exception as e:
            log(f"Error completing purchase: {e}")
            return False
    
    def needs_bait(self, full_img):
        """Check if we need to purchase bait using template matching"""
        try:
            # Check for "no bait" indicator - we'll use the add_rod logic as reference
            # Since we don't have a specific no_bait image, we'll check if bait is missing
            # by looking for low scores on all bait templates
            
            bait_templates = [
                "assets/Purchase_B1.PNG",
                "assets/Purchase_B2.PNG", 
                "assets/Purchase_B3.PNG"
            ]
            
            max_bait_score = 0
            for template in bait_templates:
                score, _, _ = self.match_template_anywhere(full_img, template)
                max_bait_score = max(max_bait_score, score)
            
            # If no bait templates are found with good confidence, we need bait
            needs_bait = max_bait_score < NO_BAIT_THRESHOLD
            if needs_bait:
                log(f"Bait needed - max bait score: {max_bait_score:.3f}")
            
            return needs_bait
            
        except Exception as e:
            log(f"Error checking bait: {e}")
            return False
    
    def check_and_purchase_equipment(self, hwnd, window, width, height):
        """Main method to check equipment and purchase if needed"""
        try:
            full_img = capture_window(hwnd)
            if full_img is None:
                return False
            
            # Check if we need equipment
            need_bait = self.needs_bait(full_img)
            
            # Use existing rod check from game_logic
            from game_logic import check_and_replace_rod
            # We'll assume if rod replacement is needed, we should purchase
            need_rod = check_and_replace_rod(full_img, width, height, hwnd, window)
            
            if need_rod or need_bait:
                log("Equipment needs detected - opening shop")
                if self.open_shop(hwnd, window, width, height):
                    success = True
                    if need_rod:
                        success = success and self.purchase_rod(hwnd, width, height)
                    if need_bait:
                        success = success and self.purchase_bait(hwnd, width, height)
                    
                    if success:
                        log("✅ Equipment purchase completed")
                    else:
                        log("❌ Equipment purchase partially failed")
                    
                    return success
                    
            return False
            
        except Exception as e:
            log(f"Error in check_and_purchase_equipment: {e}")
            return False

# Global instance
shop_manager = ShopManager()