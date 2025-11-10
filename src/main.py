import os
import sys
import time
import json
from datetime import datetime
from pathlib import Path
import pygame
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageFilter, ImageEnhance
import threading
import shutil
import math
import random

# Windows-only imports (won't work on Linux/Mac)
try:
    import winshell
    from win32com.client import Dispatch
    WINDOWS_AVAILABLE = True
except ImportError:
    WINDOWS_AVAILABLE = False
    print("⚠️ Running on non-Windows system. Startup shortcut feature disabled.")

class BirthdaySurprise:
    def __init__(self):
        # Cross-platform app directory
        if sys.platform == 'win32':
            # Windows: use APPDATA
            app_data = os.getenv('APPDATA')
            self.app_dir = Path(app_data) / 'BirthdaySurprise'
        else:
            # Linux/Mac: use home directory
            self.app_dir = Path.home() / '.birthday_surprise'
        
        self.app_dir.mkdir(exist_ok=True)
        # Extract bundled assets on first run
        self._extract_bundled_assets()
        self.config_file = self.app_dir / 'config.json'
        self.load_config()
        self.last_checked_date = None
        
    def _extract_bundled_assets(self):
        """Extract bundled files from PyInstaller exe to APPDATA or copy local files"""
        assets = ['birthday_song.mp3', 'birthday_image.jpg']
        
        if getattr(sys, 'frozen', False):
            # Running as compiled exe
            base = getattr(sys, '_MEIPASS', None)
            if base:
                for asset_name in assets:
                    src = os.path.join(base, asset_name)
                    dst = self.app_dir / asset_name
                    try:
                        if os.path.exists(src) and not dst.exists():
                            shutil.copy(src, dst)
                            print(f"Extracted: {asset_name}")
                    except Exception as e:
                        print(f"Could not extract {asset_name}: {e}")
        else:
            # Running as Python script - copy from project directory
            project_dir = Path(__file__).parent.parent
            for asset_name in assets:
                src = project_dir / asset_name
                dst = self.app_dir / asset_name
                try:
                    if src.exists() and not dst.exists():
                        shutil.copy(src, dst)
                        print(f"Copied {asset_name} to app directory")
                except Exception as e:
                    print(f"Could not copy {asset_name}: {e}")
    
    def load_config(self):
        """Load configuration - HARDCODED FOR STANDALONE EXE"""
        # 🎂 BIRTHDAY SETTINGS - Everything is built into the EXE!
        self.config = {
            'birthday_month': 11,  # November
            'birthday_day': 12,    # 19th  
            'birthday_hour': 0,    # Midnight (0-23)
            'birthday_minute': 0,  # Minute (0-59)
            'message_title': '🎂 Happy Birthday My Love! 🎉',
            'message_body': 'You are the sunshine in my life!\n\nEvery moment with you is a treasure.\n\nHere\'s to another amazing year together!\n\nI love you more than words can say! ❤️',
            'song_path': str(self.app_dir / 'birthday_song.mp3'),
            'image_path': str(self.app_dir / 'birthday_image.jpg'),
            'triggered_date': None,
            'check_interval': 10,  # Check every 10 seconds
            'animation_enabled': True,
            'confetti_enabled': True
        }
        
        # Create/update config file for reference (optional)
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
        except:
            pass  # Ignore errors - EXE works without external config
    
    def save_config(self):
        """Save configuration"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
    
    def refresh_image_cache(self):
        """Force refresh image cache - call this when image file is replaced"""
        print("🔄 Starting comprehensive image cache refresh...")
        
        # Delete canvas image
        if hasattr(self, 'romantic_image') and self.romantic_image:
            try:
                self.canvas.delete(self.romantic_image)
                self.romantic_image = None
                print("🔄 Canvas image deleted")
            except:
                pass
        
        # Clear PhotoImage reference
        if hasattr(self.canvas, 'image'):
            try:
                del self.canvas.image
                print("🔄 PhotoImage reference cleared")
            except:
                pass
        
        # Clear any other image references
        for attr in ['canvas_image', 'photo_image', 'current_image']:
            if hasattr(self, attr):
                try:
                    delattr(self, attr)
                    print(f"🔄 Cleared {attr}")
                except:
                    pass
        
        # Force garbage collection
        import gc
        gc.collect()
        print("🔄 Garbage collection completed")
        
        # Clear PIL image cache if possible
        try:
            from PIL import Image
            if hasattr(Image, '_cache'):
                Image._cache.clear()
                print("🔄 PIL cache cleared")
        except:
            pass
            
        print("✅ Image cache refresh completed")
    
    def create_startup_shortcut(self):
        """Add to Windows startup"""
        if not WINDOWS_AVAILABLE:
            print("⚠️ Startup shortcut not available on this platform")
            return False
            
        try:
            startup_folder = winshell.startup()
            shortcut_path = os.path.join(startup_folder, 'BirthdaySurprise.lnk')
            
            if os.path.exists(shortcut_path):
                return True
            
            target = sys.executable
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.TargetPath = target
            shortcut.WorkingDirectory = os.path.dirname(target)
            shortcut.WindowStyle = 7  # Minimized
            shortcut.save()
            
            print("✅ Added to Windows startup")
            return True
        except Exception as e:
            print(f"Error creating startup shortcut: {e}")
            return False
    
    def is_screen_locked(self):
        """Check if Windows screen is locked"""
        try:
            import ctypes
            # Try to open the default desktop
            hDesk = ctypes.windll.user32.OpenDesktopW("default", 0, False, 0x0100)
            if not hDesk:
                return True  # Likely locked
            ctypes.windll.user32.CloseDesktop(hDesk)
            
            # Additional check using GetForegroundWindow
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            if hwnd == 0:
                return True  # No foreground window suggests lock screen
                
            return False
        except Exception as e:
            print(f"Lock detection error: {e}")
            return False  # Assume unlocked if can't detect
    
    def play_attention_sound(self):
        """Play system sound that works through lock screen"""
        try:
            import ctypes
            # Play system sound (works through lock screen)
            ctypes.windll.user32.MessageBeep(0x00000040)  # MB_ICONASTERISK
            
            # Also try Windows beep
            try:
                import winsound
                winsound.Beep(800, 1000)  # 800Hz for 1 second
            except:
                pass
                
            print("🔊 Played attention sound")
        except Exception as e:
            print(f"Attention sound error: {e}")
    
    def wait_for_unlock(self):
        """Wait for screen unlock then show surprise - non-blocking and elegant"""
        # Set flag to show surprise when unlocked
        self.waiting_for_unlock = True
        
        def check_unlock_gracefully():
            if not hasattr(self, 'waiting_for_unlock') or not self.waiting_for_unlock:
                return  # Already handled or cancelled
                
            if not self.is_screen_locked():
                print("🔓 Screen unlocked - showing birthday surprise gracefully!")
                self.waiting_for_unlock = False
                # Small delay to ensure screen is fully ready
                threading.Timer(2.0, lambda: (self.play_song(), self.show_message())).start()
            else:
                print("🔒 Still locked - checking again quietly...")
                # Check again in 3 seconds (more responsive)
                threading.Timer(3.0, check_unlock_gracefully).start()

        # Start gentle unlock checking
        print("🎂 Birthday surprise ready - will appear when screen is unlocked")
        check_unlock_gracefully()
    
    def check_birthday(self):
        """Check if today is the birthday and right time with lock screen handling"""
        now = datetime.now()
        
        # Check if it's the birthday date
        is_birthday_date = (now.month == self.config['birthday_month'] and 
                           now.day == self.config['birthday_day'])
        
        if not is_birthday_date:
            return False
        
        # Check if already triggered today
        today_str = now.strftime('%Y-%m-%d')
        if self.config['triggered_date'] == today_str:
            return False
        
        # Check time if specified
        is_right_time = True
        if self.config['birthday_hour'] is not None:
            is_right_time = (now.hour == self.config['birthday_hour'] and 
                           now.minute == self.config['birthday_minute'])
        
        if is_right_time:
            print(f"🎉 IT'S BIRTHDAY TIME! {now.strftime('%Y-%m-%d %H:%M:%S')}")
            return True
        
        return False
    
    def play_song(self):
        """Play birthday song on loop"""
        try:
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.init()
            if os.path.exists(self.config['song_path']):
                pygame.mixer.music.load(self.config['song_path'])
                pygame.mixer.music.play(-1)  # Loop infinitely until stopped
                pygame.mixer.music.set_volume(0.7)  # Set comfortable volume
                print("🎵 Birthday song is now playing on loop!")
                return True
            else:
                print(f"⚠️ Song file not found: {self.config['song_path']}")
                return False
        except Exception as e:
            print(f"Error playing song: {e}")
            return False
    
    def show_message(self):
        """Display interactive multi-stage birthday surprise"""
        self.root = tk.Tk()
        self.root.title("💝 A Special Surprise 💝")
        self.root.geometry("1000x700")
        self.root.configure(bg='#0d1421')
        
        # Make it fullscreen for better experience
        self.root.attributes('-fullscreen', True)
        
        # Force window to appear on top and stay focused
        self.root.attributes('-topmost', True)
        self.root.lift()  # Bring to front
        self.root.focus_force()  # Force focus
        self.root.grab_set()  # Make it modal (user must interact with this window)
        
        # Windows-specific focus forcing
        try:
            if sys.platform == 'win32':
                import ctypes
                from ctypes import wintypes
                # Get window handle
                hwnd = self.root.winfo_id()
                # Force window to foreground
                ctypes.windll.user32.SetForegroundWindow(hwnd)
                ctypes.windll.user32.BringWindowToTop(hwnd)
                # Flash the window to get attention (multiple times)
                for i in range(5):
                    self.root.after(i * 500, lambda: ctypes.windll.user32.FlashWindow(hwnd, True))
                # Play system sound to get attention
                ctypes.windll.user32.MessageBeep(0x00000040)  # MB_ICONASTERISK sound
        except Exception as e:
            print(f"Windows focus forcing failed: {e}")
        
        # Alternative attention-getting: window state changes
        def ensure_visible():
            self.root.deiconify()  # Ensure not minimized
            self.root.lift()       # Bring to front again
            self.root.focus_force() # Force focus again
        
        # Repeat focus attempts every 2 seconds for first 10 seconds
        for i in range(5):
            self.root.after(i * 2000, ensure_visible)
        
        # Keep it on top during critical moments (first 10 seconds)
        self.root.after(10000, lambda: self.root.attributes('-topmost', False))
        
        # Initialize stage tracking
        self.current_stage = 1
        self.message_lines = [
            "🎉 SURPRISE! It's party time for my favorite person! 🎉",
    "The most amazing, beautiful, incredible person! ✨",
    "",
    "Today we celebrate YOU and all your awesomeness! 🌟",
    "Your laugh that makes my day brighter 😄",
    "Your hugs that make everything better 🤗",
    "Your smile that melts my heart 😍",
    "",
    "You're like a real-life superhero 🦸‍♀️",
    "Saving my days with your love and kindness 💖",
    "Making ordinary moments extraordinary 🎪",
    "",
    "So let's celebrate with music, and love! 🎵💕",
    "Because you deserve all the happiness in the world! 🌈",
    "",
    "I promise to love you through all of life's seasons 🌺",
    "To be your strength when you need support 💪",
    "And to cherish every moment we share 💎",
    "",
    "Happy Birthday my amazing jaan 🎁",
    "You're simply the best! 🏆❤️",
    "Forever yours... 💝"
        ]
        
        self.setup_stage_1()
        
        # Keyboard shortcut to close (ESC)
        self.root.bind('<Escape>', lambda e: self.close_application())
        
        self.root.mainloop()
    
    def setup_stage_1(self):
        """Stage 1: Initial teaser with celebration button"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
            
        # Main container
        main_frame = tk.Frame(self.root, bg='#0d1421')
        main_frame.pack(fill='both', expand=True)
        
        # Canvas for background animations
        self.canvas = tk.Canvas(main_frame, bg='#0d1421', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Animation variables
        self.confetti_items = []
        self.sparkle_items = []
        self.animation_running = True
        
        # Create magical sparkles
        self._create_sparkles(self.canvas, 30)
        
        # Title with bounce animation
        self.stage1_title = self.canvas.create_text(
            screen_width//2, screen_height//3,
            text="🎊 Something Special is Happening! 🎊",
            font=('Comic Sans MS', 32, 'bold'),
            fill='#ff6b9d',
            anchor='center'
        )
        
        # Subtitle
        self.stage1_subtitle = self.canvas.create_text(
            screen_width//2, screen_height//3 + 60,
            text="Can you feel the excitement in the air? ✨",
            font=('Georgia', 18, 'italic'),
            fill='#ffeaa7',
            anchor='center'
        )
        
        # Animated button frame
        button_frame = tk.Frame(main_frame, bg='#0d1421')
        button_frame.place(relx=0.5, rely=0.6, anchor='center')
        
        # Main celebration button with hover effects
        self.celebrate_btn = tk.Button(
            button_frame,
            text="🎉 YAY! Today is Someone's Birthday! 🎉",
            font=('Arial', 20, 'bold'),
            bg='#e84393',
            fg='white',
            activebackground='#fd79a8',
            activeforeground='white',
            command=self.setup_stage_2,
            padx=40,
            pady=20,
            relief='flat',
            cursor='hand2',
            bd=0,
            borderwidth=3
        )
        self.celebrate_btn.pack(pady=20)
        
        # Add glowing border effect
        self.celebrate_btn.configure(highlightbackground='#fd79a8', highlightthickness=3)
        
        # Button hover animations
        def on_enter_celebrate(e):
            self.celebrate_btn.configure(
                bg='#fd79a8',
                font=('Arial', 22, 'bold'),
                highlightthickness=5
            )
            
        def on_leave_celebrate(e):
            self.celebrate_btn.configure(
                bg='#e84393',
                font=('Arial', 20, 'bold'),
                highlightthickness=3
            )
        
        self.celebrate_btn.bind('<Enter>', on_enter_celebrate)
        self.celebrate_btn.bind('<Leave>', on_leave_celebrate)
        
        # Start animations
        self._animate_sparkles(self.canvas)
        self._bounce_animation(self.canvas, self.stage1_title)
        
    def setup_stage_2(self):
        """Stage 2: Birthday greeting with message button"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
            
        # Main container  
        main_frame = tk.Frame(self.root, bg='#2d3436')
        main_frame.pack(fill='both', expand=True)
        
        # Canvas for animations
        self.canvas = tk.Canvas(main_frame, bg='#2d3436', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Reset animation items
        self.heart_items = []
        self.animation_running = True
        
        # Create floating hearts
        self._create_floating_hearts_stage2(self.canvas)
        
        # Big birthday title with glow effect
        self.stage2_title = self.canvas.create_text(
            screen_width//2, screen_height//6,
            text="🎂 Happy Birthday My Everything! 🎂",
            font=('Brush Script MT', 42, 'bold'),
            fill='#ff7675',
            anchor='center'
        )
        
        # Romantic subtitle
        self.stage2_subtitle = self.canvas.create_text(
            screen_width//2, screen_height//6 + 80,
            text="You light up my world in ways words cannot describe 💖",
            font=('Georgia', 20, 'italic'),
            fill='#ffeaa7',
            anchor='center'
        )
        
        # Beautiful image display with animated frame
        self._display_romantic_image(main_frame, screen_width, screen_height)
        
        # Button frame (moved down to accommodate image)
        button_frame = tk.Frame(main_frame, bg='#2d3436')
        button_frame.place(relx=0.5, rely=0.85, anchor='center')
        
        # Message button with pulse effect
        self.message_btn = tk.Button(
            button_frame,
            text="💌 I Have Something Special to Say 💌",
            font=('Arial', 18, 'bold'),
            bg='#e17055',
            fg='white',
            activebackground='#fab1a0',
            activeforeground='white',
            command=self.setup_stage_3,
            padx=35,
            pady=18,
            relief='flat',
            cursor='hand2',
            bd=0
        )
        self.message_btn.pack(pady=20)
        
        # Button hover effects
        def on_enter_message(e):
            self.message_btn.configure(
                bg='#fab1a0',
                font=('Arial', 20, 'bold')
            )
            
        def on_leave_message(e):
            self.message_btn.configure(
                bg='#e17055', 
                font=('Arial', 18, 'bold')
            )
        
        self.message_btn.bind('<Enter>', on_enter_message)
        self.message_btn.bind('<Leave>', on_leave_message)
        
        # Start animations
        self._animate_floating_hearts_stage2(self.canvas)
        self._glow_text_animation(self.canvas, self.stage2_title)
        
    def _display_romantic_image(self, main_frame, screen_width, screen_height):
        """Display romantic image with beautiful animated frame in Stage 2"""
        try:
            import os
            if not os.path.exists(self.config['image_path']):
                print(f"📸 Image not found: {self.config['image_path']}")
                return
            
            # Clean up any existing image to prevent caching issues
            if hasattr(self, 'romantic_image') and self.romantic_image:
                try:
                    self.canvas.delete(self.romantic_image)
                    self.romantic_image = None
                    print("🧹 Cleaned up previous image")
                except:
                    pass
            
            # Clear any existing PhotoImage reference to free memory
            if hasattr(self.canvas, 'image'):
                try:
                    del self.canvas.image
                    print("🧹 Cleared PhotoImage cache")
                except:
                    pass
            
            # Force garbage collection to clear any lingering references
            import gc
            gc.collect()
                
            # Load and process the image with aggressive cache bypass
            from PIL import Image, ImageTk, ImageFilter, ImageEnhance
            print(f"📸 Loading fresh image from: {self.config['image_path']}")
            
            # Get file modification time to detect changes
            import os
            file_mtime = os.path.getmtime(self.config['image_path'])
            print(f"📸 File modified at: {file_mtime}")
            
            # Multiple cache bypass techniques
            try:
                # Method 1: Direct file reading with binary mode
                with open(self.config['image_path'], 'rb') as f:
                    img_data = f.read()
                    
                # Method 2: Create image from bytes to bypass file caching
                import io
                img = Image.open(io.BytesIO(img_data))
                img.load()  # Force immediate load into memory
                
                original_width, original_height = img.width, img.height
                print(f"📸 Loaded fresh image: {original_width}x{original_height} (from bytes)")
                
            except Exception as e:
                print(f"⚠️ Fallback to normal loading: {e}")
                # Fallback to normal loading if bytes method fails
                img = Image.open(self.config['image_path'])
                img.load()
                original_width, original_height = img.width, img.height
                print(f"📸 Loaded image (fallback): {original_width}x{original_height}")
            
            # Smart adaptive sizing based on image orientation and screen size
            img = self._smart_resize_image(img, screen_width, screen_height)
            print(f"📸 Smart resized to: {img.width}x{img.height}")
            
            # Apply romantic enhancement effects
            img = self._add_romantic_image_effects(img)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(img)
            
            # Create main container directly on canvas for better control
            canvas_x = screen_width // 2
            canvas_y = int(screen_height * 0.55)
            
            # Display image directly on the main canvas
            self.romantic_image = self.canvas.create_image(
                canvas_x, canvas_y,
                image=photo,
                anchor='center'
            )
            
            # Keep reference to prevent garbage collection
            self.canvas.image = photo
            
            # Create animated border elements around the image
            img_left = canvas_x - img.width // 2
            img_right = canvas_x + img.width // 2
            img_top = canvas_y - img.height // 2
            img_bottom = canvas_y + img.height // 2
            
            # Store image bounds for border animation
            self.image_bounds = {
                'left': img_left,
                'right': img_right,
                'top': img_top,
                'bottom': img_bottom,
                'center_x': canvas_x,
                'center_y': canvas_y,
                'width': img.width,
                'height': img.height
            }
            
            # Create romantic border layers directly on canvas
            self._create_canvas_romantic_borders()
            
            # Add floating sparkles around image
            self._add_canvas_image_sparkles()
            
            # Start border animations
            self._animate_canvas_romantic_border()
            
            print("📸 Romantic image displayed with animated frame on canvas!")
            
        except Exception as e:
            print(f"📸 Could not display image: {e}")
            import traceback
            traceback.print_exc()
            
    def _smart_resize_image(self, img, screen_width, screen_height):
        """Smart adaptive image resizing for any size and orientation"""
        original_width, original_height = img.width, img.height
        aspect_ratio = original_width / original_height
        
        # Define maximum dimensions based on screen size and orientation
        if aspect_ratio > 1.5:
            # Very wide image (panoramic, landscape)
            max_width = int(screen_width * 0.45)  # Up to 45% of screen width
            max_height = int(screen_height * 0.25)  # Limit height for wide images
            print("📸 Detected: Wide/Panoramic image")
            
        elif aspect_ratio > 1.0:
            # Regular landscape image
            max_width = int(screen_width * 0.35)
            max_height = int(screen_height * 0.35)
            print("📸 Detected: Landscape image")
            
        elif aspect_ratio > 0.6:
            # Regular portrait image
            max_width = int(screen_width * 0.25)
            max_height = int(screen_height * 0.45)  # Allow more height for portraits
            print("📸 Detected: Portrait image")
            
        else:
            # Very tall image (like phone screenshots)
            max_width = int(screen_width * 0.2)   # Narrower width
            max_height = int(screen_height * 0.5)  # More height allowed
            print("📸 Detected: Very tall/narrow image")
        
        # Calculate the best fit size maintaining aspect ratio
        width_ratio = max_width / original_width
        height_ratio = max_height / original_height
        
        # Use the smaller ratio to ensure image fits within bounds
        resize_ratio = min(width_ratio, height_ratio)
        
        # Calculate new dimensions
        new_width = int(original_width * resize_ratio)
        new_height = int(original_height * resize_ratio)
        
        # Ensure minimum size for very small images
        min_size = 120
        if new_width < min_size or new_height < min_size:
            if new_width < new_height:
                # Width is smaller, scale based on width
                scale_factor = min_size / new_width
            else:
                # Height is smaller, scale based on height
                scale_factor = min_size / new_height
            
            new_width = int(new_width * scale_factor)
            new_height = int(new_height * scale_factor)
            print(f"📸 Applied minimum size scaling: {scale_factor:.2f}")
        
        # Ensure maximum size limits aren't exceeded
        max_absolute_width = int(screen_width * 0.6)  # Never exceed 60% of screen
        max_absolute_height = int(screen_height * 0.6)
        
        if new_width > max_absolute_width:
            scale_factor = max_absolute_width / new_width
            new_width = max_absolute_width
            new_height = int(new_height * scale_factor)
            print("📸 Applied maximum width limit")
            
        if new_height > max_absolute_height:
            scale_factor = max_absolute_height / new_height
            new_height = max_absolute_height
            new_width = int(new_width * scale_factor)
            print("📸 Applied maximum height limit")
        
        # Resize the image with high quality
        img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Log the transformation
        size_change = (new_width * new_height) / (original_width * original_height)
        print(f"📸 Size optimization: {size_change:.2f}x, AR: {aspect_ratio:.2f}")
        
        return img_resized
            
    def _add_romantic_image_effects(self, img):
        """Apply romantic enhancement effects to the image"""
        try:
            # Enhance brightness slightly
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.15)
            
            # Enhance contrast for better definition
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.2)
            
            # Add slight warmth by enhancing color
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.1)
            
            # Optional: Add soft blur border effect
            # Create a soft glow by blurring a copy and overlaying
            return img
            
        except Exception as e:
            print(f"Error applying image effects: {e}")
            return img
            
    def _create_canvas_romantic_borders(self):
        """Create multiple animated border layers around the image on main canvas"""
        if not hasattr(self, 'image_bounds'):
            return
            
        bounds = self.image_bounds
        self.border_elements = []
        
        # Adaptive padding based on image size
        image_area = bounds['width'] * bounds['height']
        base_padding = 15
        
        # Scale padding based on image size for better proportions
        if image_area < 50000:  # Small images
            padding = base_padding + 5
        elif image_area > 200000:  # Large images  
            padding = base_padding + 10
        else:
            padding = base_padding
        
        # Layer 1: Outer romantic glow
        outer_border = self.canvas.create_rectangle(
            bounds['left'] - padding,
            bounds['top'] - padding,
            bounds['right'] + padding,
            bounds['bottom'] + padding,
            outline='#ff6b9d',
            width=3,
            fill=''
        )
        self.border_elements.append(('outer', outer_border))
        
        # Layer 2: Middle sparkle border  
        middle_border = self.canvas.create_rectangle(
            bounds['left'] - padding + 5,
            bounds['top'] - padding + 5,
            bounds['right'] + padding - 5,
            bounds['bottom'] + padding - 5,
            outline='#fd79a8',
            width=2,
            fill=''
        )
        self.border_elements.append(('middle', middle_border))
        
        # Layer 3: Inner elegant border
        inner_border = self.canvas.create_rectangle(
            bounds['left'] - padding + 10,
            bounds['top'] - padding + 10,
            bounds['right'] + padding - 10,
            bounds['bottom'] + padding - 10,
            outline='#ffeaa7',
            width=2,
            fill=''
        )
        self.border_elements.append(('inner', inner_border))
        
        # Add decorative corner hearts with adaptive positioning
        heart_offset = max(25, min(40, bounds['width'] // 8))  # Scale with image width
        heart_size = max(16, min(24, bounds['width'] // 15))   # Scale heart size
        
        heart_positions = [
            (bounds['left'] - heart_offset, bounds['top'] - heart_offset),  # Top-left
            (bounds['right'] + heart_offset, bounds['top'] - heart_offset),  # Top-right
            (bounds['left'] - heart_offset, bounds['bottom'] + heart_offset),  # Bottom-left
            (bounds['right'] + heart_offset, bounds['bottom'] + heart_offset)  # Bottom-right
        ]
        
        for x, y in heart_positions:
            heart = self.canvas.create_text(
                x, y,
                text='💖',
                font=('Arial', heart_size),
                fill='#ff6b9d'
            )
            self.border_elements.append(('heart', heart))
            
    def _add_canvas_image_sparkles(self):
        """Add floating sparkles around the image on main canvas"""
        if not hasattr(self, 'image_bounds'):
            return
            
        bounds = self.image_bounds
        self.image_sparkles = []
        sparkle_symbols = ['✨', '⭐', '💫', '🌟']
        
        # Adaptive sparkle area and count based on image size
        image_perimeter = 2 * (bounds['width'] + bounds['height'])
        sparkle_area = max(60, min(120, image_perimeter // 8))  # Scale with image perimeter
        sparkle_count = max(8, min(16, image_perimeter // 50))  # More sparkles for larger images
        sparkle_size_range = (max(14, bounds['width'] // 20), max(20, bounds['width'] // 12))
        
        print(f"📸 Sparkle setup: area={sparkle_area}, count={sparkle_count}, size={sparkle_size_range}")
        
        for _ in range(sparkle_count):
            # Position sparkles around the image perimeter
            side = random.choice(['top', 'bottom', 'left', 'right'])
            
            if side == 'top':
                x = random.randint(bounds['left'] - sparkle_area, bounds['right'] + sparkle_area)
                y = random.randint(bounds['top'] - sparkle_area, bounds['top'] - 20)
            elif side == 'bottom':
                x = random.randint(bounds['left'] - sparkle_area, bounds['right'] + sparkle_area)
                y = random.randint(bounds['bottom'] + 20, bounds['bottom'] + sparkle_area)
            elif side == 'left':
                x = random.randint(bounds['left'] - sparkle_area, bounds['left'] - 20)
                y = random.randint(bounds['top'] - sparkle_area, bounds['bottom'] + sparkle_area)
            else:  # right
                x = random.randint(bounds['right'] + 20, bounds['right'] + sparkle_area)
                y = random.randint(bounds['top'] - sparkle_area, bounds['bottom'] + sparkle_area)
            
            symbol = random.choice(sparkle_symbols)
            
            sparkle = self.canvas.create_text(
                x, y,
                text=symbol,
                font=('Arial', random.randint(sparkle_size_range[0], sparkle_size_range[1])),
                fill=random.choice(['#ffeaa7', '#fdcb6e', '#ff6b9d', '#fd79a8'])
            )
            
            self.image_sparkles.append({
                'id': sparkle,
                'x': x,
                'y': y,
                'base_x': x,
                'base_y': y,
                'speed': random.uniform(0.5, 1.5),
                'direction': random.uniform(0, 360),
                'orbit_radius': random.uniform(10, 25)
            })
            
    def _animate_canvas_romantic_border(self):
        """Animate the romantic border effects on main canvas"""
        if not self.animation_running or not hasattr(self, 'border_elements'):
            return
            
        try:
            # Professional border colors - elegant and subtle
            border_colors = {
                'outer': ['#37474F', '#455A64', '#546E7A', '#455A64', '#37474F'],
                'middle': ['#BF9000', '#C9A000', '#D4A700', '#C9A000', '#BF9000'],
                'inner': ['#B71C1C', '#C62828', '#D32F2F', '#C62828', '#B71C1C']
            }
            
            color_index = getattr(self, '_border_color_index', 0)
            
            for border_type, element_id in self.border_elements:
                if border_type in border_colors:
                    colors = border_colors[border_type]
                    self.canvas.itemconfig(
                        element_id, 
                        outline=colors[color_index % len(colors)]
                    )
                elif border_type == 'heart':
                    # Professional heart colors - elegant romantic tones
                    heart_colors = ['#B71C1C', '#C62828', '#D32F2F', '#E53935', '#B71C1C']
                    self.canvas.itemconfig(
                        element_id,
                        fill=heart_colors[color_index % len(heart_colors)]
                    )
                    
            self._border_color_index = (color_index + 1) % 5
            
            # Animate sparkles
            self._animate_canvas_image_sparkles()
            
            # Continue animation - slower for professionalism
            self.canvas.after(1200, self._animate_canvas_romantic_border)
            
        except Exception as e:
            pass  # Ignore errors if elements are destroyed
            
    def _animate_canvas_image_sparkles(self):
        """Animate sparkles around the image on main canvas"""
        if not hasattr(self, 'image_sparkles'):
            return
            
        try:
            for sparkle in self.image_sparkles:
                # Move sparkles in gentle orbital motion around their base position
                sparkle['direction'] += 0.03
                
                # Calculate new position in small orbit around base position
                offset_x = math.sin(sparkle['direction']) * sparkle['orbit_radius']
                offset_y = math.cos(sparkle['direction']) * sparkle['orbit_radius']
                
                new_x = sparkle['base_x'] + offset_x
                new_y = sparkle['base_y'] + offset_y
                
                sparkle['x'] = new_x
                sparkle['y'] = new_y
                
                self.canvas.coords(sparkle['id'], sparkle['x'], sparkle['y'])
                
        except Exception as e:
            pass  # Ignore errors during animation
        
    def setup_stage_3(self):
        """Stage 3: Romantic message with line-by-line animation"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
            
        # Main container
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True)
        
        # Canvas for animations  
        self.canvas = tk.Canvas(main_frame, bg='#1a1a2e', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Reset animation items
        self.confetti_items = []
        self.animation_running = True
        
        # Create romantic confetti
        self._create_romantic_confetti(self.canvas, 40)
        
        # Message container
        message_frame = tk.Frame(main_frame, bg='#1a1a2e')
        message_frame.place(relx=0.5, rely=0.45, anchor='center')
        
        # Title
        title_label = tk.Label(
            message_frame,
            text="💕 From My Heart to Yours 💕",
            font=('Brush Script MT', 36, 'bold'),
            fg='#ff6b9d',
            bg='#1a1a2e'
        )
        title_label.pack(pady=(0, 30))
        
        # Enhanced message display area with beautiful styling
        message_container = tk.Frame(message_frame, bg='#0f1419', relief='raised', bd=2)
        message_container.pack(pady=20, padx=20)
        
        # Add a glowing border effect
        border_frame = tk.Frame(message_container, bg='#ff6b9d', bd=1)
        border_frame.pack(fill='both', expand=True, padx=2, pady=2)
        
        inner_frame = tk.Frame(border_frame, bg='#16213e', bd=0)
        inner_frame.pack(fill='both', expand=True, padx=1, pady=1)
        
        self.message_display = tk.Text(
            inner_frame,
            font=('Georgia', 16),
            fg='#f8f8f8',
            bg='#16213e',
            width=75,
            height=22,
            wrap=tk.WORD,
            relief='flat',
            bd=0,
            padx=25,
            pady=25,
            state='disabled',
            cursor='arrow',
            selectbackground='#ff6b9d',
            selectforeground='white',
            insertbackground='#ff6b9d'
        )
        self.message_display.pack(fill='both', expand=True)
        
        # Add scrollbar with custom styling
        scrollbar = tk.Scrollbar(inner_frame, bg='#16213e', troughcolor='#0f1419', 
                               activebackground='#ff6b9d')
        scrollbar.pack(side='right', fill='y')
        
        self.message_display.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.message_display.yview)
        
        # Control buttons frame
        control_frame = tk.Frame(main_frame, bg='#1a1a2e')
        control_frame.pack(side='bottom', pady=30)
        
        # Music control button
        self.music_playing = True
        self.music_btn_text = tk.StringVar(value="🔊 Pause Music")
        
        music_btn = tk.Button(
            control_frame,
            textvariable=self.music_btn_text,
            font=('Arial', 12, 'bold'),
            bg='#16213e',
            fg='#f8f8f8',
            activebackground='#ff6b9d',
            activeforeground='white',
            command=self.toggle_music,
            padx=20,
            pady=10,
            relief='flat',
            cursor='hand2',
            bd=0
        )
        music_btn.pack(side='left', padx=10)
        
        # Close button (initially hidden until message completes)
        self.close_btn = tk.Button(
            control_frame,
            text="Thank You My Love! ❤️",
            font=('Arial', 14, 'bold'),
            bg='#e84393',
            fg='white',
            activebackground='#fd79a8',
            activeforeground='white', 
            command=self.close_application,
            padx=30,
            pady=12,
            relief='flat',
            cursor='hand2',
            bd=0
        )
        # Don't pack the button yet - it will be shown after typewriter completes
        # self.close_btn.pack(side='left', padx=20)  # Commented out - will show later
        
        # Button hover effects (will be applied when button is shown)
        def on_enter_close(e):
            self.close_btn.configure(bg='#fd79a8', font=('Arial', 15, 'bold'))
        def on_leave_close(e):
            self.close_btn.configure(bg='#e84393', font=('Arial', 14, 'bold'))
            
        # Store hover functions for later use
        self.close_btn_hover_enter = on_enter_close
        self.close_btn_hover_leave = on_leave_close
        
        # Start romantic confetti animation
        self._animate_romantic_confetti(self.canvas)
        
        # Start border glow animation for message container
        self.border_frame = border_frame
        self._animate_message_border()
        
        # Start the line-by-line message animation
        self.animate_romantic_message()
        
    def animate_romantic_message(self):
        """Animate the romantic message with professional typewriter effects"""
        self.current_line = 0
        self.current_char = 0
        
        # Initialize professional typewriter state
        self._cursor_visible = True
        self._typing_speed_multiplier = 1.0
        
        # Clear display and prepare for professional animation
        self.message_display.config(state='normal')
        self.message_display.delete('1.0', tk.END)
        self.message_display.config(state='disabled')
        
        # Add opening dramatic pause
        self.canvas.after(1000, self._show_next_line_enhanced)
        
    def _show_next_line_enhanced(self):
        """Show the next line with typewriter effect and color animations"""
        if self.current_line >= len(self.message_lines):
            # Typewriter animation complete! Show the Thank You button
            self._show_thank_you_button()
            # Start color cycling animation for completed message
            self._cycle_message_colors()
            return
            
        line = self.message_lines[self.current_line]
        
        if line.strip():  # Non-empty line
            self._typewriter_line(line)
        else:  # Empty line for spacing
            self.message_display.config(state='normal')
            self.message_display.insert(tk.END, '\n')
            self.message_display.config(state='disabled')
            self.current_line += 1
            # Shorter delay for empty lines
            self.canvas.after(500, self._show_next_line_enhanced)
            
    def _typewriter_line(self, line):
        """Professional typewriter animation with cursor, sounds, and realistic timing"""
        if self.current_char >= len(line):
            # Remove cursor before completing line
            self._remove_typing_cursor()
            
            # Line complete - add final styling and effects
            self.message_display.config(state='normal')
            self.message_display.insert(tk.END, '\n')
            
            # Add professional styling to the completed line
            line_num = self.current_line + 1
            tag_name = f"line_{line_num}"
            
            # Vibrant beautiful colors - eye-catching and romantic
            if any(emoji in line for emoji in ['❤️', '💕', '💖', '💝', '💗']):
                # Heart lines get gorgeous romantic red
                color = '#FF1744'  # Gorgeous vibrant red
                font_style = ('Segoe UI', 20, 'bold')
                self._add_subtle_glow_effect(line_num, tag_name, '#FF4081')
            elif any(emoji in line for emoji in ['🎂', '🎉', '🎊', '🎁']):
                # Celebration lines get brilliant gold
                color = '#FF9800'  # Brilliant celebration gold
                font_style = ('Segoe UI', 19, 'bold')
                self._add_subtle_glow_effect(line_num, tag_name, '#FFD600')
            elif any(emoji in line for emoji in ['✨', '🌟', '💫', '⭐']):
                # Sparkle lines get magical purple
                color = '#E040FB'  # Magical sparkle purple
                font_style = ('Segoe UI', 18, 'italic')
                self._add_subtle_glow_effect(line_num, tag_name, '#BA68C8')
            else:
                # Regular lines with vibrant stunning colors
                vibrant_colors = [
                    '#00E676',  # Electric green
                    '#2196F3',  # Brilliant blue  
                    '#9C27B0',  # Royal purple
                    '#FF5722',  # Fiery orange
                    '#00BCD4',  # Turquoise cyan
                    '#FF9800',  # Sunset orange
                    '#3F51B5',  # Deep indigo
                    '#E91E63',  # Hot pink
                    '#4CAF50',  # Fresh lime
                    '#FF6F00',  # Amber orange
                    '#673AB7'   # Deep violet
                ]
                color = vibrant_colors[self.current_line % len(vibrant_colors)]
                font_style = ('Segoe UI', 17, 'normal')
            
            self.message_display.tag_add(tag_name, f"{line_num}.0", f"{line_num}.end")
            self.message_display.tag_config(tag_name, 
                                          foreground=color,
                                          justify='center',
                                          font=font_style)
                
            self.message_display.config(state='disabled')
            self.message_display.see(tk.END)
            
            # Completion effects
            self._line_completion_effect(line_num)
            
            # Reset for next line
            self.current_char = 0
            self.current_line += 1
            
            # Natural pause before next line (varies by content)
            if any(punct in line for punct in ['.', '!', '?']):
                delay = 2200  # Longer pause after sentences
            else:
                delay = 1800  # Standard pause
                
            self.canvas.after(delay, self._show_next_line_enhanced)
            return
            
        # Professional typing simulation
        char = line[self.current_char]
        
        # Remove previous cursor, add character, add new cursor
        self._remove_typing_cursor()
        
        self.message_display.config(state='normal')
        self.message_display.insert(tk.END, char)
        self.message_display.config(state='disabled')
        self.message_display.see(tk.END)
        
        # Add blinking cursor after character
        self._add_typing_cursor()
        
        # Simulate typing mistakes and corrections (occasionally)
        if random.random() < 0.02 and char.isalpha():  # 2% chance of "mistake"
            self.canvas.after(150, lambda: self._simulate_typing_mistake(line))
            return
        
        self.current_char += 1
        
        # Professional variable typing speed based on character type and context
        delay = self._calculate_typing_delay(char, line)
        
        self.canvas.after(delay, lambda: self._typewriter_line(line))
        
    def _calculate_typing_delay(self, char, line):
        """Calculate realistic typing delay based on character and context"""
        base_speed = random.randint(45, 85)  # Human-like variation
        
        # Character-specific delays
        if char in ['.', '!', '?']:
            return base_speed + random.randint(400, 600)  # Long pause after sentences
        elif char in [',', ';', ':']:
            return base_speed + random.randint(200, 350)  # Medium pause after punctuation
        elif char == ' ':
            return base_speed + random.randint(80, 120)   # Quick space
        elif char in ['❤️', '💕', '💖', '🎂', '✨']:
            return base_speed + random.randint(300, 500)  # Dramatic pause for emojis
        elif char.isupper():
            return base_speed + random.randint(20, 40)    # Slightly slower for capitals
        elif char.isdigit():
            return base_speed + random.randint(100, 150)  # Thoughtful pause for numbers
        else:
            return base_speed + random.randint(-10, 30)   # Normal variation
    
    def _add_typing_cursor(self):
        """Add blinking cursor at current position"""
        self.message_display.config(state='normal')
        cursor_pos = self.message_display.index(tk.INSERT)
        self.message_display.insert(tk.INSERT, '|')
        self.message_display.tag_add("cursor", cursor_pos, f"{cursor_pos}+1c")
        self.message_display.tag_config("cursor", foreground='#ff6b9d', font=('Courier', 16, 'bold'))
        self.message_display.config(state='disabled')
        
        # Start cursor blinking
        self._blink_cursor()
        
    def _remove_typing_cursor(self):
        """Remove the typing cursor"""
        try:
            self.message_display.config(state='normal')
            # Find and remove cursor character
            content = self.message_display.get('1.0', tk.END)
            if content.endswith('|\n'):
                self.message_display.delete(f"{tk.END}-2c", f"{tk.END}-1c")
            elif '|' in content:
                # Remove last occurrence of cursor
                lines = content.split('\n')
                for i in range(len(lines)-1, -1, -1):
                    if '|' in lines[i]:
                        lines[i] = lines[i].replace('|', '', 1)
                        break
                self.message_display.delete('1.0', tk.END)
                self.message_display.insert('1.0', '\n'.join(lines))
            self.message_display.config(state='disabled')
        except:
            pass  # Ignore errors during cleanup
            
    def _blink_cursor(self):
        """Create blinking cursor effect"""
        if not hasattr(self, '_cursor_visible'):
            self._cursor_visible = True
            
        try:
            if self.animation_running and self.message_display.tag_ranges("cursor"):
                if self._cursor_visible:
                    self.message_display.tag_config("cursor", foreground='#16213e')  # Hide
                else:
                    self.message_display.tag_config("cursor", foreground='#ff6b9d')  # Show
                    
                self._cursor_visible = not self._cursor_visible
                self.canvas.after(400, self._blink_cursor)  # Blink every 400ms
        except:
            pass
            
    def _simulate_typing_mistake(self, line):
        """Simulate occasional typing mistakes for realism"""
        # Add a wrong character
        wrong_chars = ['x', 'z', 'q', 'w']
        wrong_char = random.choice(wrong_chars)
        
        self._remove_typing_cursor()
        self.message_display.config(state='normal')
        self.message_display.insert(tk.END, wrong_char)
        self.message_display.config(state='disabled')
        self._add_typing_cursor()
        
        # Pause (realizing mistake)
        self.canvas.after(200, lambda: self._correct_mistake(line))
        
    def _correct_mistake(self, line):
        """Correct the typing mistake"""
        # Remove wrong character
        self._remove_typing_cursor()
        self.message_display.config(state='normal')
        self.message_display.delete(f"{tk.END}-2c", f"{tk.END}-1c")
        self.message_display.config(state='disabled')
        
        # Brief pause before continuing
        self.canvas.after(100, lambda: self._typewriter_line(line))
        
    def _add_subtle_glow_effect(self, line_num, tag_name, accent_color):
        """Add subtle, professional glow effect for special lines"""
        self.canvas.after(800, lambda: self._animate_professional_glow(tag_name, accent_color))
        
    def _animate_professional_glow(self, tag_name, accent_color):
        """Animate subtle glow effect - professional and elegant"""
        if not self.animation_running:
            return
            
        # Create elegant fade between base color and slightly lighter accent
        import colorsys
        
        # Convert hex to RGB then to HSV for subtle lightening
        hex_color = accent_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        r, g, b = [x/255.0 for x in rgb]
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        
        # Create vibrant beautiful variations - eye-catching glow
        # Original color and much brighter version
        base_color = accent_color
        
        # Brighter version (increase value by 30% and saturation by 20%)
        light_v = min(1.0, v + 0.30)
        light_s = min(1.0, s + 0.20)
        light_rgb = colorsys.hsv_to_rgb(h, light_s, light_v)
        light_color = '#{:02x}{:02x}{:02x}'.format(
            int(light_rgb[0] * 255),
            int(light_rgb[1] * 255),
            int(light_rgb[2] * 255)
        )
        
        # Even brighter sparkle version for extra glow
        sparkle_v = min(1.0, v + 0.45)
        sparkle_s = min(1.0, s + 0.30)
        sparkle_rgb = colorsys.hsv_to_rgb(h, sparkle_s, sparkle_v)
        sparkle_color = '#{:02x}{:02x}{:02x}'.format(
            int(sparkle_rgb[0] * 255),
            int(sparkle_rgb[1] * 255),
            int(sparkle_rgb[2] * 255)
        )
        
        # Beautiful breathing animation with three vibrant colors
        glow_colors = [base_color, light_color, sparkle_color, light_color, base_color]
        color_index = getattr(self, f'_glow_{tag_name}', 0)
        
        try:
            self.message_display.tag_config(tag_name, foreground=glow_colors[color_index])
            setattr(self, f'_glow_{tag_name}', (color_index + 1) % len(glow_colors))
            # Faster, more vibrant timing (1.25 second cycle)
            self.canvas.after(500, lambda: self._animate_professional_glow(tag_name, accent_color))
        except:
            pass
            
    def _line_completion_effect(self, line_num):
        """Add subtle effect when line is completed"""
        # Brief highlight effect
        tag_name = f"line_{line_num}"
        try:
            original_bg = self.message_display.tag_cget(tag_name, "background") or '#16213e'
            self.message_display.tag_config(tag_name, background='#2a2d3a')
            self.canvas.after(200, lambda: self.message_display.tag_config(tag_name, background=original_bg))
        except:
            pass
    
    def _show_thank_you_button(self):
        """Show the 'Thank You My Love' button with animation after typewriter completes"""
        print("💝 Message complete! Showing Thank You button...")
        
        # Show the button with a nice fade-in effect
        self.close_btn.pack(side='left', padx=20)
        
        # Apply hover effects
        self.close_btn.bind('<Enter>', self.close_btn_hover_enter)
        self.close_btn.bind('<Leave>', self.close_btn_hover_leave)
        
        # Animate button appearance with a pulse effect
        self._animate_button_entrance()
    
    def _animate_button_entrance(self):
        """Animate the button entrance with a gentle pulse effect"""
        def pulse_animation(scale=1.0, direction=1):
            if not hasattr(self, 'close_btn') or not self.close_btn.winfo_exists():
                return
                
            try:
                if direction > 0:
                    scale += 0.1
                    if scale >= 1.3:
                        direction = -1
                else:
                    scale -= 0.1
                    if scale <= 1.0:
                        scale = 1.0
                        return  # Animation complete
                
                # Apply scaling effect by changing font size
                current_font_size = int(14 * scale)
                self.close_btn.configure(font=('Arial', current_font_size, 'bold'))
                
                # Continue animation
                self.canvas.after(50, lambda: pulse_animation(scale, direction))
                
            except tk.TclError:
                # Button no longer exists
                pass
        
        # Start the pulse animation
        pulse_animation()
        
    def _cycle_message_colors(self):
        """Subtle professional color breathing for completed message"""
        if not self.animation_running:
            return
            
        # Professional subtle breathing effect - much more elegant
        professional_tones = [
            '#2E7D32',  # Deep green
            '#4CAF50',  # Lighter green  
            '#66BB6A',  # Bright green
            '#4CAF50',  # Back to lighter
            '#2E7D32'   # Back to deep
        ]
                         
        color_index = getattr(self, '_breathing_index', 0)
        
        # Only apply subtle effect - no harsh color changes
        try:
            self.message_display.config(state='normal')
            
            # Apply professional breathing effect
            self.message_display.tag_add("breathing", "1.0", tk.END)
            self.message_display.tag_config("breathing", 
                                          foreground=professional_tones[color_index],
                                          font=('Segoe UI', 16, 'bold'))
            
            self.message_display.config(state='disabled')
            
            # Advance color index
            self._breathing_index = (color_index + 1) % len(professional_tones)
            
            # Slower, more professional timing (1.5 second cycle)
            self.canvas.after(1500, self._cycle_message_colors)
        except:
            pass
        
    def _animate_message_border(self):
        """Animate the glowing border around the message container"""
        if not self.animation_running or not hasattr(self, 'border_frame'):
            return
            
        glow_colors = ['#ff6b9d', '#fd79a8', '#e84393', '#ff8fa3', '#ffb3ba', '#ff8fa3', '#e84393', '#fd79a8']
        color_index = getattr(self, '_border_color_index', 0)
        
        try:
            self.border_frame.config(bg=glow_colors[color_index])
            self._border_color_index = (color_index + 1) % len(glow_colors)
        except:
            pass  # Widget might be destroyed
            
        self.canvas.after(300, self._animate_message_border)
        
    def toggle_music(self):
        """Toggle music playback"""
        if self.music_playing:
            pygame.mixer.music.pause()
            self.music_btn_text.set("🔇 Play Music")
            self.music_playing = False
        else:
            pygame.mixer.music.unpause()
            self.music_btn_text.set("🔊 Pause Music")
            self.music_playing = True
            
    def close_application(self):
        """Close the application with fade out"""
        self.animation_running = False
        pygame.mixer.music.fadeout(2000)  # 2 second fade out
        self.root.after(2000, self.root.destroy)
    
    def _add_image_effects(self, img):
        """Add visual effects to image"""
        # Enhance brightness
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.1)
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.2)
        
        return img
    
    def _create_confetti(self, canvas, count):
        """Create confetti particles"""
        colors = ['#e94560', '#f8f8f8', '#ffd700', '#ff69b4', '#00d4ff', '#7fffd4']
        width = 900
        height = 800
        
        for _ in range(count):
            x = random.randint(0, width)
            y = random.randint(-height, 0)
            size = random.randint(5, 12)
            color = random.choice(colors)
            speed = random.uniform(2, 6)
            
            particle = canvas.create_oval(
                x, y, x + size, y + size,
                fill=color,
                outline=''
            )
            
            self.confetti_items.append({
                'id': particle,
                'x': x,
                'y': y,
                'speed': speed,
                'size': size
            })
    
    def _animate_confetti(self, canvas):
        """Animate confetti falling"""
        if not self.animation_running:
            return
        
        for item in self.confetti_items:
            # Move confetti down
            item['y'] += item['speed']
            
            # Reset to top when it falls off screen
            if item['y'] > 800:
                item['y'] = -10
                item['x'] = random.randint(0, 900)
            
            canvas.coords(
                item['id'],
                item['x'], item['y'],
                item['x'] + item['size'], item['y'] + item['size']
            )
        
        canvas.after(50, lambda: self._animate_confetti(canvas))
    
    def _pulse_animation(self, canvas, item):
        """Create pulsing effect for title"""
        if not self.animation_running:
            return
        
        current_scale = getattr(self, '_pulse_scale', 1.0)
        direction = getattr(self, '_pulse_direction', 1)
        
        current_scale += 0.02 * direction
        
        if current_scale >= 1.15:
            direction = -1
        elif current_scale <= 1.0:
            direction = 1
        
        self._pulse_scale = current_scale
        self._pulse_direction = direction
        
        # Apply scale effect by changing font size
        current_font = canvas.itemcget(item, 'font')
        base_size = 48
        new_size = int(base_size * current_scale)
        canvas.itemconfig(item, font=('Brush Script MT', new_size, 'bold'))
        
        canvas.after(50, lambda: self._pulse_animation(canvas, item))
    
    def _glow_animation(self, canvas, item):
        """Create glowing effect for borders"""
        if not self.animation_running:
            return
        
        colors = ['#e94560', '#ff6b81', '#ff8fa3', '#ff6b81', '#e94560']
        current_index = getattr(self, '_glow_index', 0)
        
        canvas.itemconfig(item, outline=colors[current_index])
        
        current_index = (current_index + 1) % len(colors)
        self._glow_index = current_index
        
        canvas.after(200, lambda: self._glow_animation(canvas, item))
    
    def _typewriter_effect(self, canvas, text_item, full_text, index=0):
        """Simulate typewriter effect"""
        if not self.animation_running or index > len(full_text):
            return
        
        canvas.itemconfig(text_item, text=full_text[:index])
        canvas.after(50, lambda: self._typewriter_effect(canvas, text_item, full_text, index + 1))
    
    def _create_floating_hearts(self, canvas):
        """Create floating hearts animation"""
        heart_symbol = '❤️'
        
        for i in range(10):
            x = random.randint(50, 850)
            y = random.randint(600, 800)
            
            heart = canvas.create_text(
                x, y,
                text=heart_symbol,
                font=('Arial', random.randint(16, 28)),
                fill='#ff69b4'
            )
            
            self.heart_items.append({
                'id': heart,
                'x': x,
                'y': y,
                'speed': random.uniform(1, 3),
                'drift': random.uniform(-1, 1)
            })
        
        self._animate_hearts(canvas)
    
    def _animate_hearts(self, canvas):
        """Animate floating hearts"""
        if not self.animation_running:
            return
        
        for heart in self.heart_items:
            # Float upward
            heart['y'] -= heart['speed']
            heart['x'] += heart['drift']
            
            # Reset when it floats off screen
            if heart['y'] < -50:
                heart['y'] = 850
                heart['x'] = random.randint(50, 850)
            
            canvas.coords(heart['id'], heart['x'], heart['y'])
        
        canvas.after(50, lambda: self._animate_hearts(canvas))
        
    def _create_sparkles(self, canvas, count):
        """Create sparkle effects for stage 1"""
        sparkle_symbols = ['✨', '⭐', '🌟', '💫', '⚡']
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        for _ in range(count):
            x = random.randint(0, screen_width)
            y = random.randint(0, screen_height)
            symbol = random.choice(sparkle_symbols)
            size = random.randint(12, 24)
            
            sparkle = canvas.create_text(
                x, y,
                text=symbol,
                font=('Arial', size),
                fill=random.choice(['#ffeaa7', '#fdcb6e', '#e17055', '#ff7675'])
            )
            
            self.sparkle_items.append({
                'id': sparkle,
                'x': x,
                'y': y,
                'alpha': random.uniform(0.3, 1.0),
                'fade_direction': random.choice([-1, 1])
            })
            
    def _animate_sparkles(self, canvas):
        """Gentle sparkle animation - professional and subtle"""
        if not self.animation_running:
            return
            
        for sparkle in self.sparkle_items:
            # Very subtle movement - more elegant
            sparkle['x'] += random.uniform(-0.2, 0.2)
            sparkle['y'] += random.uniform(-0.2, 0.2)
            
            canvas.coords(sparkle['id'], sparkle['x'], sparkle['y'])
            
        # Slower animation - more professional (500ms instead of 100ms)
        canvas.after(500, lambda: self._animate_sparkles(canvas))
        
    def _bounce_animation(self, canvas, item):
        """Create bouncing animation for text"""
        if not self.animation_running:
            return
            
        bounce_offset = getattr(self, '_bounce_offset', 0)
        bounce_direction = getattr(self, '_bounce_direction', 1)
        
        bounce_offset += 2 * bounce_direction
        
        if bounce_offset >= 20:
            bounce_direction = -1
        elif bounce_offset <= 0:
            bounce_direction = 1
            
        self._bounce_offset = bounce_offset
        self._bounce_direction = bounce_direction
        
        # Get current position and apply bounce
        coords = canvas.coords(item)
        if len(coords) >= 2:
            base_y = getattr(self, '_base_y', coords[1])
            if not hasattr(self, '_base_y'):
                self._base_y = coords[1]
            canvas.coords(item, coords[0], base_y + bounce_offset)
            
        canvas.after(50, lambda: self._bounce_animation(canvas, item))
        
    def _create_floating_hearts_stage2(self, canvas):
        """Create floating hearts for stage 2"""
        heart_symbols = ['💖', '💕', '💝', '❤️', '💗', '💘']
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        for _ in range(15):
            x = random.randint(0, screen_width)
            y = random.randint(screen_height, screen_height + 200)
            symbol = random.choice(heart_symbols)
            size = random.randint(16, 32)
            
            heart = canvas.create_text(
                x, y,
                text=symbol,
                font=('Arial', size),
                fill=random.choice(['#ff7675', '#fd79a8', '#e84393', '#ff6b9d'])
            )
            
            self.heart_items.append({
                'id': heart,
                'x': x,
                'y': y,
                'speed': random.uniform(1, 3),
                'drift': random.uniform(-1, 1),
                'rotation': 0
            })
            
    def _animate_floating_hearts_stage2(self, canvas):
        """Animate floating hearts for stage 2"""
        if not self.animation_running:
            return
            
        for heart in self.heart_items:
            # Float upward with gentle swaying
            heart['y'] -= heart['speed']
            heart['x'] += math.sin(heart['rotation']) * 0.5
            heart['rotation'] += 0.1
            
            # Reset when it floats off screen
            if heart['y'] < -50:
                heart['y'] = self.root.winfo_screenheight() + 50
                heart['x'] = random.randint(0, self.root.winfo_screenwidth())
                
            canvas.coords(heart['id'], heart['x'], heart['y'])
            
        canvas.after(50, lambda: self._animate_floating_hearts_stage2(canvas))
        
    def _glow_text_animation(self, canvas, item):
        """Create glowing text effect"""
        if not self.animation_running:
            return
            
        colors = ['#ff7675', '#fd79a8', '#e84393', '#ff6b9d', '#ff7675']
        color_index = getattr(self, '_glow_color_index', 0)
        
        canvas.itemconfig(item, fill=colors[color_index])
        
        color_index = (color_index + 1) % len(colors)
        self._glow_color_index = color_index
        
        canvas.after(300, lambda: self._glow_text_animation(canvas, item))
        
    def _create_romantic_confetti(self, canvas, count):
        """Create romantic confetti for stage 3"""
        romantic_symbols = ['💕', '💖', '💗', '💝', '🌹', '✨', '💫', '🦋']
        colors = ['#ff6b9d', '#fd79a8', '#e84393', '#ffeaa7', '#fdcb6e']
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        for _ in range(count):
            x = random.randint(0, screen_width)
            y = random.randint(-screen_height, 0)
            symbol = random.choice(romantic_symbols)
            size = random.randint(12, 20)
            speed = random.uniform(1, 4)
            
            confetti = canvas.create_text(
                x, y,
                text=symbol,
                font=('Arial', size),
                fill=random.choice(colors)
            )
            
            self.confetti_items.append({
                'id': confetti,
                'x': x,
                'y': y,
                'speed': speed,
                'drift': random.uniform(-1, 1),
                'rotation': random.uniform(0, 360)
            })
            
    def _animate_romantic_confetti(self, canvas):
        """Animate romantic confetti for stage 3"""
        if not self.animation_running:
            return
            
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        for item in self.confetti_items:
            # Move confetti down with gentle swaying
            item['y'] += item['speed']
            item['x'] += math.sin(item['rotation']) * 0.3
            item['rotation'] += 0.05
            
            # Reset to top when it falls off screen
            if item['y'] > screen_height:
                item['y'] = -20
                item['x'] = random.randint(0, screen_width)
                
            canvas.coords(item['id'], item['x'], item['y'])
            
        canvas.after(50, lambda: self._animate_romantic_confetti(canvas))
    
    def trigger_surprise(self):
        """Execute the birthday surprise with proper lock screen handling"""
        print("🎉 Triggering birthday surprise!")
        
        # Mark as triggered for today first
        now = datetime.now()
        self.config['triggered_date'] = now.strftime('%Y-%m-%d')
        self.save_config()
        
        # Handle lock screen gracefully
        if self.is_screen_locked():
            print("🔒 Screen is locked - birthday surprise will appear when unlocked...")
            # Play gentle notification sound
            self.play_attention_sound()
            # Start background monitoring for unlock
            self.wait_for_unlock()
        else:
            print("🎂 Screen is ready - starting birthday surprise now...")
            self.play_song()
            self.show_message()
    
    def log_status(self):
        """Print current status"""
        now = datetime.now()
        if self.last_checked_date != now.strftime('%Y-%m-%d'):
            print(f"\n{'='*50}")
            print(f"📅 Date: {now.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🎂 Waiting for: {self.config['birthday_month']}/{self.config['birthday_day']}")
            if self.config['birthday_hour'] is not None:
                print(f"⏰ Trigger time: {self.config['birthday_hour']:02d}:{self.config['birthday_minute']:02d}")
            else:
                print("⏰ Trigger time: Anytime on birthday")
            print(f"{'='*50}")
            self.last_checked_date = now.strftime('%Y-%m-%d')
    
    def run(self):
        """Main loop - continuous checking"""
        # First run setup
        self.create_startup_shortcut()
        
        print("🎂 Birthday Surprise App Started!")
        print(f"⏱️  Check interval: Every {self.config['check_interval']} seconds")
        print(f"🎵 Song file: {self.config['song_path']}")
        print(f"🖼️  Image file: {self.config['image_path']}")
        
        while True:
            try:
                self.log_status()
                
                if self.check_birthday():
                    print("🎊 IT'S HER BIRTHDAY! Starting surprise...")
                    self.trigger_surprise()
                
                # Wait before next check
                time.sleep(self.config['check_interval'])
                
            except KeyboardInterrupt:
                print("\n👋 App stopped by user")
                break
            except Exception as e:
                print(f"❌ Error in main loop: {e}")
                time.sleep(self.config['check_interval'])

if __name__ == "__main__":
    app = BirthdaySurprise()
    app.run()
