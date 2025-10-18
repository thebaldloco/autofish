# gui_main.py
import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import sys
import io
from datetime import datetime, timedelta
import ctypes
import time
import keyboard
from config import *
from window_util import *
from color_util import *
from utils import get_randomized_delay
from game_logic import check_and_replace_rod
from purchase_util import purchase_manager

class FishingBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("BPSR Auto Fishing Bot")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Dark blue theme colors
        self.bg_color = "#1a2332"
        self.fg_color = "#ffffff"
        self.accent_color = "#2d3e50"
        self.button_color = "#3498db"
        self.button_hover = "#2980b9"
        self.success_color = "#27ae60"
        self.error_color = "#e74c3c"
        
        # Configure root background
        self.root.configure(bg=self.bg_color)
        
        # Bot state
        self.is_running = False
        self.bot_thread = None
        self.start_time = None
        self.fish_caught = 0
        self.rods_replaced = 0
        self.bait_purchased = 0
        self.fishing_attempts = 0
        
        # Settings
        self.rod_level = tk.IntVar(value=ROD_LEVEL)
        self.bait_level = tk.IntVar(value=BAIT_LEVEL)
        self.bait_quantity = tk.IntVar(value=200)
        self.rod_quantity = tk.IntVar(value=1)
        
        self.create_widgets()
        self.redirect_output()
        self.update_timer()
        
    def create_widgets(self):
        # Main container with padding
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # === HEADER ===
        header_frame = tk.Frame(main_frame, bg=self.accent_color, relief=tk.RAISED, bd=2)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(
            header_frame, 
            text="🎣 BPSR Auto Fishing Bot",
            font=("Arial", 16, "bold"),
            bg=self.accent_color,
            fg=self.fg_color
        )
        title_label.pack(pady=10)
        
        # === STATISTICS PANEL ===
        stats_frame = tk.LabelFrame(
            main_frame,
            text="Statistics",
            bg=self.accent_color,
            fg=self.fg_color,
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            bd=2
        )
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        stats_grid = tk.Frame(stats_frame, bg=self.accent_color)
        stats_grid.pack(padx=10, pady=10, fill=tk.X)
        
        # Configure grid columns
        for i in range(4):
            stats_grid.columnconfigure(i, weight=1)
        
        # Statistics labels
        stats = [
            ("⏱️ Runtime:", "runtime_label"),
            ("🐟 Fish Caught:", "fish_label"),
            ("🎣 Rods Replaced:", "rods_label"),
            ("🪱 Bait Purchased:", "bait_label"),
            ("🎯 Attempts:", "attempts_label"),
            ("📊 Success Rate:", "success_label"),
        ]
        
        for idx, (label_text, attr_name) in enumerate(stats):
            row = idx // 2
            col = (idx % 2) * 2
            
            label = tk.Label(
                stats_grid,
                text=label_text,
                bg=self.accent_color,
                fg=self.fg_color,
                font=("Arial", 9, "bold")
            )
            label.grid(row=row, column=col, sticky="w", padx=5, pady=3)
            
            value_label = tk.Label(
                stats_grid,
                text="0" if "Rate" not in label_text else "0%",
                bg=self.accent_color,
                fg=self.success_color,
                font=("Arial", 9)
            )
            value_label.grid(row=row, column=col+1, sticky="w", padx=5, pady=3)
            setattr(self, attr_name, value_label)
        
        # === SETTINGS PANEL ===
        settings_frame = tk.LabelFrame(
            main_frame,
            text="Settings",
            bg=self.accent_color,
            fg=self.fg_color,
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            bd=2
        )
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        settings_grid = tk.Frame(settings_frame, bg=self.accent_color)
        settings_grid.pack(padx=10, pady=10, fill=tk.X)
        
        # Configure grid
        settings_grid.columnconfigure(1, weight=1)
        settings_grid.columnconfigure(3, weight=1)
        
        # Rod Level
        tk.Label(
            settings_grid, text="Rod Level:",
            bg=self.accent_color, fg=self.fg_color, font=("Arial", 9)
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        
        rod_spinbox = tk.Spinbox(
            settings_grid,
            from_=1, to=3,
            textvariable=self.rod_level,
            width=10,
            font=("Arial", 9),
            state="readonly"
        )
        rod_spinbox.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        # Bait Level
        tk.Label(
            settings_grid, text="Bait Level:",
            bg=self.accent_color, fg=self.fg_color, font=("Arial", 9)
        ).grid(row=0, column=2, sticky="w", padx=5, pady=5)
        
        bait_spinbox = tk.Spinbox(
            settings_grid,
            from_=1, to=3,
            textvariable=self.bait_level,
            width=10,
            font=("Arial", 9),
            state="readonly"
        )
        bait_spinbox.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        
        # Bait Quantity
        tk.Label(
            settings_grid, text="Bait Qty:",
            bg=self.accent_color, fg=self.fg_color, font=("Arial", 9)
        ).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        
        bait_qty_spinbox = tk.Spinbox(
            settings_grid,
            from_=50, to=999,
            increment=50,
            textvariable=self.bait_quantity,
            width=10,
            font=("Arial", 9)
        )
        bait_qty_spinbox.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        
        # Rod Quantity
        tk.Label(
            settings_grid, text="Rod Qty:",
            bg=self.accent_color, fg=self.fg_color, font=("Arial", 9)
        ).grid(row=1, column=2, sticky="w", padx=5, pady=5)
        
        rod_qty_spinbox = tk.Spinbox(
            settings_grid,
            from_=1, to=10,
            textvariable=self.rod_quantity,
            width=10,
            font=("Arial", 9)
        )
        rod_qty_spinbox.grid(row=1, column=3, sticky="w", padx=5, pady=5)
        
        # === CONTROL PANEL ===
        control_frame = tk.Frame(main_frame, bg=self.bg_color)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.start_button = tk.Button(
            control_frame,
            text="▶️ START BOT",
            command=self.toggle_bot,
            font=("Arial", 12, "bold"),
            bg=self.success_color,
            fg=self.fg_color,
            activebackground=self.button_hover,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2",
            width=20,
            height=2
        )
        self.start_button.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
        
        reset_button = tk.Button(
            control_frame,
            text="🔄 RESET STATS",
            command=self.reset_stats,
            font=("Arial", 10),
            bg=self.button_color,
            fg=self.fg_color,
            activebackground=self.button_hover,
            relief=tk.RAISED,
            bd=2,
            cursor="hand2",
            width=15
        )
        reset_button.pack(side=tk.LEFT, padx=5)
        
        # === LOG PANEL ===
        log_frame = tk.LabelFrame(
            main_frame,
            text="Activity Log",
            bg=self.accent_color,
            fg=self.fg_color,
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            bd=2
        )
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        # Log text area with scrollbar
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            bg="#0d1117",
            fg="#c9d1d9",
            font=("Consolas", 9),
            relief=tk.FLAT,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.log_text.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
        
        # Configure log tags for colors
        self.log_text.tag_config("success", foreground="#27ae60")
        self.log_text.tag_config("error", foreground="#e74c3c")
        self.log_text.tag_config("warning", foreground="#f39c12")
        self.log_text.tag_config("info", foreground="#3498db")
        
        # Status bar
        status_frame = tk.Frame(main_frame, bg=self.accent_color, relief=tk.SUNKEN, bd=1)
        status_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.status_label = tk.Label(
            status_frame,
            text="⚫ Bot Status: Idle",
            bg=self.accent_color,
            fg=self.fg_color,
            font=("Arial", 9),
            anchor="w"
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=3)
        
    def redirect_output(self):
        """Redirect print statements to GUI log"""
        sys.stdout = TextRedirector(self.log_text, "stdout")
        sys.stderr = TextRedirector(self.log_text, "stderr")
        
    def log_message(self, message, tag=None):
        """Add message to log with optional color tag"""
        self.log_text.configure(state=tk.NORMAL)
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        self.log_text.insert(tk.END, f"{timestamp} {message}\n", tag)
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)
        
    def update_timer(self):
        """Update runtime display"""
        if self.is_running and self.start_time:
            elapsed = datetime.now() - self.start_time
            hours, remainder = divmod(int(elapsed.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            self.runtime_label.config(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        
        self.root.after(1000, self.update_timer)
        
    def update_stats(self):
        """Update statistics display"""
        self.fish_label.config(text=str(self.fish_caught))
        self.rods_label.config(text=str(self.rods_replaced))
        self.bait_label.config(text=str(self.bait_purchased))
        self.attempts_label.config(text=str(self.fishing_attempts))
        
        # Calculate success rate
        if self.fishing_attempts > 0:
            success_rate = (self.fish_caught / self.fishing_attempts) * 100
            self.success_label.config(text=f"{success_rate:.1f}%")
        else:
            self.success_label.config(text="0%")
            
    def reset_stats(self):
        """Reset all statistics"""
        if self.is_running:
            self.log_message("⚠️ Cannot reset stats while bot is running", "warning")
            return
            
        self.fish_caught = 0
        self.rods_replaced = 0
        self.bait_purchased = 0
        self.fishing_attempts = 0
        self.start_time = None
        self.runtime_label.config(text="00:00:00")
        self.update_stats()
        self.log_message("✅ Statistics reset", "success")
        
    def toggle_bot(self):
        """Start or stop the bot"""
        if not self.is_running:
            self.start_bot()
        else:
            self.stop_bot()
            
    def start_bot(self):
        """Start the fishing bot"""
        self.is_running = True
        self.start_time = datetime.now()
        
        # Update settings in config
        purchase_manager.set_equipment_levels(
            self.rod_level.get(),
            self.bait_level.get()
        )
        
        # Update button
        self.start_button.config(
            text="⏹️ STOP BOT",
            bg=self.error_color
        )
        self.status_label.config(text="🟢 Bot Status: Running")
        
        self.log_message("=" * 50, "info")
        self.log_message("🚀 Bot started!", "success")
        self.log_message(f"⚙️ Rod Level: {self.rod_level.get()}", "info")
        self.log_message(f"⚙️ Bait Level: {self.bait_level.get()}", "info")
        self.log_message("=" * 50, "info")
        
        # Start bot thread
        self.bot_thread = threading.Thread(target=self.run_bot, daemon=True)
        self.bot_thread.start()
        
    def stop_bot(self):
        """Stop the fishing bot"""
        self.is_running = False
        self.start_button.config(
            text="▶️ START BOT",
            bg=self.success_color
        )
        self.status_label.config(text="⚫ Bot Status: Stopped")
        self.log_message("🛑 Bot stopped by user", "warning")
        
    def run_bot(self):
        """Main bot loop (runs in separate thread)"""
        try:
            # Find game window
            hwnds = find_window_by_process_name(PROCESS_NAME)
            if not hwnds:
                self.log_message(f"❌ Window {PROCESS_NAME} not found", "error")
                self.is_running = False
                return
                
            hwnd = hwnds[0]
            window = get_window_by_hwnd(hwnd)
            if not window:
                self.log_message(f"❌ Failed to get window handle", "error")
                self.is_running = False
                return
                
            self.log_message(f"✅ Found game window: {win32gui.GetWindowText(hwnd)}", "success")
            window.activate()
            time.sleep(1)
            
            # Main fishing loop
            last_key = [None]
            
            while self.is_running:
                try:
                    self.fishing_attempts += 1
                    self.root.after(0, self.update_stats)
                    
                    full_img = capture_window(hwnd)
                    if full_img is None:
                        self.log_message("⚠️ Failed to capture window", "warning")
                        time.sleep(1)
                        continue
                        
                    height, width = full_img.shape[:2]
                    
                    # Check equipment
                    equipment_purchased = purchase_manager.check_and_purchase_equipment(hwnd, window, width, height)
                    if equipment_purchased:
                        self.bait_purchased += 1
                        self.root.after(0, self.update_stats)
                        time.sleep(2)
                        continue
                    
                    # Check rod durability
                    rod_replaced = check_and_replace_rod(full_img, width, height, hwnd, window)
                    if rod_replaced:
                        self.rods_replaced += 1
                        self.root.after(0, self.update_stats)
                        time.sleep(2)
                        continue
                    
                    # Cast hook
                    click_mouse_window(hwnd, *get_scale_point(CLICK_POS, width, height))
                    self.log_message("🎣 Casting hook...")
                    
                    # Initial delay
                    time.sleep(2.5)
                    
                    # Check for fish escape
                    delay_start = time.time()
                    blue_detected = False
                    while time.time() - delay_start < (START_DELAY - 2):
                        if not self.is_running:
                            break
                        full_img = capture_window(hwnd)
                        if full_img is not None:
                            if is_blue_target(full_img, get_scale_area(BLUE_ROI, width, height), BLUE_COLORS, tolerance=BLUE_TOLERANCE):
                                self.log_message("❌ Fish escaped", "error")
                                blue_detected = True
                                break
                        time.sleep(0.05)
                    
                    if blue_detected:
                        continue
                    
                    # Find red dot (bobber)
                    full_img = capture_window(hwnd)
                    found_red = False
                    count = 0
                    red_rect = None
                    red_ratio = 0
                    
                    while not found_red and count < 3:
                        offset = count * 100
                        center = (RED_SEARCH_REGION_CENTER[0], RED_SEARCH_REGION_CENTER[1] + offset)
                        red_rect, red_ratio = find_max_red_region(
                            full_img,
                            get_search_region(get_scale_point(center, width, height), RED_SEARCH_REGION_OFFSET),
                            RED_DETECT_BOX_SIZE,
                            RED_THRESHOLD
                        )
                        count += 1
                        if red_ratio >= RED_THRESHOLD:
                            found_red = True
                            break
                    
                    if red_ratio < RED_THRESHOLD:
                        self.log_message("⚠️ Red dot not found", "warning")
                        continue
                    
                    # Monitor bobber
                    is_pressed = False
                    cycle_active = True
                    blue_check_enable = True
                    minigame_start_time = None
                    last_continue_check = 0
                    
                    self.log_message("👀 Watching bobber...")
                    
                    while cycle_active and self.is_running:
                        full_img = capture_window(hwnd)
                        if full_img is None:
                            time.sleep(0.1)
                            continue
                        
                        if blue_check_enable and is_blue_target(full_img, get_scale_area(BLUE_ROI, width, height), BLUE_COLORS, tolerance=BLUE_TOLERANCE):
                            self.log_message("❌ Fish escaped during fight", "error")
                            if is_pressed:
                                release_mouse()
                            break
                        
                        x1, y1, x2, y2 = red_rect
                        
                        if not is_pressed:
                            roi = full_img[y1:y2, x1:x2]
                            red = is_red_dominant(roi, threshold=RED_THRESHOLD)
                            white = is_white_dominant(roi, threshold=0.2)
                        
                        # Fish bit!
                        if not is_pressed and not red and white:
                            press_mouse_window(hwnd, *get_scale_point(CLICK_POS, width, height))
                            is_pressed = True
                            minigame_start_time = time.time()
                            last_continue_check = time.time()
                            self.log_message("🎯 Fish bit! Starting minigame...", "success")
                        
                        # Minigame logic
                        if is_pressed:
                            # Timeout check
                            if minigame_start_time and time.time() - minigame_start_time > 60:
                                self.log_message("⏱️ Minigame timeout", "warning")
                                release_mouse()
                                if last_key[0]:
                                    keyboard.release(last_key[0])
                                last_key[0] = None
                                cycle_active = False
                                break
                            
                            # Check for continue button
                            current_time = time.time()
                            if current_time - last_continue_check >= 2.0:
                                last_continue_check = current_time
                                if detect_continue_button(full_img, width, height):
                                    self.log_message("✅ Fish caught!", "success")
                                    self.fish_caught += 1
                                    self.root.after(0, self.update_stats)
                                    release_mouse()
                                    is_pressed = False
                                    
                                    continue_x, continue_y = get_continue_button_position(width, height)
                                    click_mouse_window(hwnd, continue_x, continue_y)
                                    
                                    continue_delay = get_randomized_delay(CONTINUE_MIN_DELAY, CONTINUE_MAX_DELAY)
                                    time.sleep(continue_delay)
                                    cycle_active = False
                                    if last_key[0]:
                                        keyboard.release(last_key[0])
                                    last_key[0] = None
                                    break
                            
                            # A/D controls
                            best_rect, best_score = find_best_water_region(full_img, red_rect, "assets/water_left.png")
                            target_key = None
                            
                            if best_score < 0.001:
                                target_key = last_key[0]
                            else:
                                center_x = best_rect[0] + best_rect[2] / 2
                                if abs(center_x - width / 2) <= 200:
                                    target_key = None
                                elif center_x < width / 2:
                                    target_key = "a"
                                else:
                                    target_key = "d"
                            
                            if target_key != last_key[0]:
                                if last_key[0]:
                                    keyboard.release(last_key[0])
                                last_key[0] = target_key
                            
                            if target_key:
                                keyboard.press(target_key)
                            
                            # Check for completion
                            cx1, cy1, cx2, cy2 = get_scale_area(COLOR_CHECK_AREA, width, height)
                            if is_color_match(full_img, cx1, cy1, cx2, cy2, TARGET_COLOR):
                                self.log_message("✅ Fishing completed!", "success")
                                self.fish_caught += 1
                                self.root.after(0, self.update_stats)
                                release_mouse()
                                is_pressed = False
                                
                                time.sleep(2)
                                
                                # Check for continue button
                                continue_detected = False
                                for i in range(5):
                                    full_img = capture_window(hwnd)
                                    if full_img is not None:
                                        if detect_continue_button(full_img, width, height):
                                            continue_x, continue_y = get_continue_button_position(width, height)
                                            click_mouse_window(hwnd, continue_x, continue_y)
                                            continue_detected = True
                                            break
                                    time.sleep(1)
                                
                                if not continue_detected:
                                    time.sleep(AFTER_DETECT_CLICK_DELAY)
                                    click_mouse_window(hwnd, *get_scale_point(SECOND_CLICK_POS, width, height))
                                
                                continue_delay = get_randomized_delay(CONTINUE_MIN_DELAY, CONTINUE_MAX_DELAY)
                                time.sleep(continue_delay)
                                cycle_active = False
                                if last_key[0]:
                                    keyboard.release(last_key[0])
                                last_key[0] = None
                        else:
                            if last_key[0]:
                                keyboard.release(last_key[0])
                                last_key[0] = None
                        
                        time.sleep(0.04)
                        
                except Exception as e:
                    self.log_message(f"❌ Error in fishing cycle: {e}", "error")
                    import traceback
                    traceback.print_exc()
                    time.sleep(2)
                    
        except Exception as e:
            self.log_message(f"❌ Fatal error: {e}", "error")
            import traceback
            traceback.print_exc()
        finally:
            self.is_running = False
            self.root.after(0, lambda: self.start_button.config(text="▶️ START BOT", bg=self.success_color))
            self.root.after(0, lambda: self.status_label.config(text="⚫ Bot Status: Idle"))
            self.log_message("🛑 Bot stopped", "warning")

def detect_continue_button(full_img, width, height):
    """Detect continue button (from original code)"""
    button_area = get_scale_area((width//2, height//2, width, height), width, height)
    bx1, by1, bx2, by2 = button_area
    
    if (bx1 >= 0 and by1 >= 0 and bx2 <= full_img.shape[1] and by2 <= full_img.shape[0]):
        button_region = full_img[by1:by2, bx1:bx2]
        
        if button_region.size > 0:
            gray = cv2.cvtColor(button_region, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
            
            white_pixels = cv2.countNonZero(thresh)
            total_pixels = gray.shape[0] * gray.shape[1]
            white_ratio = white_pixels / total_pixels
            
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            text_areas = [cv2.contourArea(cnt) for cnt in contours if cv2.contourArea(cnt) > 50]
            
            if white_ratio > 0.02 and len(text_areas) > 0:
                return True
    
    return False

def get_continue_button_position(width, height):
    """Get continue button position"""
    continue_x = width - 200
    continue_y = height - 100
    return continue_x, continue_y

class TextRedirector:
    """Redirect text output to GUI"""
    def __init__(self, widget, tag="stdout"):
        self.widget = widget
        self.tag = tag
        
    def write(self, text):
        self.widget.configure(state=tk.NORMAL)
        
        # Determine tag based on content
        tag = None
        if "✅" in text or "success" in text.lower():
            tag = "success"
        elif "❌" in text or "error" in text.lower() or "failed" in text.lower():
            tag = "error"
        elif "⚠️" in text or "warning" in text.lower():
            tag = "warning"
        elif any(emoji in text for emoji in ["🎣", "🐟", "👀", "🎯"]):
            tag = "info"
            
        self.widget.insert(tk.END, text, tag)
        self.widget.see(tk.END)
        self.widget.configure(state=tk.DISABLED)
        
    def flush(self):
        pass

if __name__ == "__main__":
    root = tk.Tk()
    app = FishingBotGUI(root)
    root.mainloop()
