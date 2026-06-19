import customtkinter as ctk
import tkinter as tk
import math

class FloatingWidget(ctk.CTk):
    def __init__(self, recorder_ref=None, width=100, height=30):
        super().__init__()
        
        self.recorder_ref = recorder_ref
        self.w = width
        self.h = height

        # Window configuration
        self.title("Talk Everywhere")
        
        # Center Bottom positioning
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x_pos = (screen_width - self.w) // 2
        y_pos = screen_height - self.h - 80 # 80px from bottom
        
        self.geometry(f"{self.w}x{self.h}+{x_pos}+{y_pos}")
        self.overrideredirect(True)
        self.attributes('-topmost', True)
        self.attributes('-transparentcolor', '#000001') # Windows transparency hack
        self.config(bg='#000001')

        # Main Canvas for drawing (Pill shape + Waveform)
        self.canvas = tk.Canvas(self, width=self.w, height=self.h, bg='#000001', highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        # Determine colors
        self.bg_color = "#1e1e1e"
        self.wave_color = "#ff4d4d" # Red when recording
        self.flat_color = "#444444" # Grey when idle
        
        # Draw background pill
        self.draw_pill_background()
        
        # State
        self.is_recording = False
        self.animation_id = None
        
        # Drag functionality
        self.canvas.bind("<Button-1>", self.start_move)
        self.canvas.bind("<B1-Motion>", self.do_move)
        # Click to toggle (if user wants to click)
        self.canvas.bind("<ButtonRelease-1>", self.on_click)
        
        # Mic Icon / Status Text
        # self.status_text = self.canvas.create_text(self.w/2, self.h/2, text="READY", fill="white", font=("Arial", int(self.h/3), "bold"))
        self.wave_lines = []
        self.create_wave_lines()

        self.x = 0
        self.y = 0
        self.is_dragging = False

    def draw_pill_background(self):
        # Draw a rounded rectangle manually on canvas
        # Dynamic calculation
        radius = self.h / 2
        
        # Inset slightly to ensure border is visible within canvas
        pad = 2
        
        # 1. Base Fill (Merged shapes)
        self.canvas.create_oval(pad, pad, radius*2, self.h-pad, fill=self.bg_color, outline="")
        self.canvas.create_oval(self.w-radius*2-pad, pad, self.w-pad, self.h-pad, fill=self.bg_color, outline="")
        self.canvas.create_rectangle(radius, pad, self.w-radius, self.h-pad, fill=self.bg_color, outline="")
        
        # 2. White Border (Arcs + Lines)
        border_col = "white"
        w = 2
        
        # Left Arc
        self.canvas.create_arc(pad, pad, radius*2, self.h-pad, start=90, extent=180, style=tk.ARC, outline=border_col, width=w)
        # Right Arc
        self.canvas.create_arc(self.w-radius*2-pad, pad, self.w-pad, self.h-pad, start=-90, extent=180, style=tk.ARC, outline=border_col, width=w)
        # Top Line
        self.canvas.create_line(radius, pad, self.w-radius, pad, fill=border_col, width=w)
        # Bottom Line
        self.canvas.create_line(radius, self.h-pad, self.w-radius, self.h-pad, fill=border_col, width=w)

    def create_wave_lines(self):
        # Create a series of vertical lines in the center
        center_x = self.w / 2
        center_y = self.h / 2
        
        # Adjust density/size based on width/height
        # gap was 6 for 200px width. Ratio: 6/200 = 0.03
        gap = max(4, int(self.w * 0.03)) 
        
        # num_lines was 20. Limit to fit within "pill" straight section
        # straight section width approx self.w - self.h
        available_width = self.w - self.h - 10 # buffer
        num_lines = int(available_width / gap)
        if num_lines % 2 == 0: num_lines -= 1 # odd number for center
        
        total_width = (num_lines - 1) * gap
        start_x = center_x - (total_width / 2)
        
        for i in range(num_lines):
            x = start_x + (i * gap)
            # Create line (initially flat)
            line = self.canvas.create_line(x, center_y-2, x, center_y+2, fill=self.flat_color, width=max(2, gap//2), capstyle=tk.ROUND)
            self.wave_lines.append(line)

    def start_move(self, event):
        self.x = event.x
        self.y = event.y
        self.is_dragging = False

    def do_move(self, event):
        self.is_dragging = True
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.winfo_x() + deltax
        y = self.winfo_y() + deltay
        self.geometry(f"+{x}+{y}")

    def on_click(self, event):
        if not self.is_dragging:
            self.toggle_recording()

    def toggle_recording(self):
        pass

    def set_recording_state(self, is_recording):
        self.is_recording = is_recording
        if is_recording:
            # self.canvas.itemconfig(self.status_text, state="hidden") # Text removed
            self.animate_wave()
        else:
            self.is_recording = False
            # self.canvas.itemconfig(self.status_text, state="normal", text="READY") # Text removed
            self.reset_wave()
            if self.animation_id:
                self.after_cancel(self.animation_id)
                self.animation_id = None

    def animate_wave(self):
        if not self.is_recording:
            return
            
        # Get amplitude
        amp = 0.0
        if self.recorder_ref:
            amp = self.recorder_ref.get_amplitude()
            
        # Scale amp
        level = min(amp * 50, 1.0) 
        
        import random
        center_y = self.h / 2
        
        num_lines = len(self.wave_lines)
        
        for i, line in enumerate(self.wave_lines):
            # Middle lines get higher
            dist_from_center = abs(i - num_lines/2)
            # Max height relative to widget height (keep inside padding)
            max_allowed_height = self.h - 10
            
            # Bell curve factor
            factor = (1 - (dist_from_center / num_lines)) * 1.5
            
            # Target height
            h = 4 + (max_allowed_height * 0.8 * level * factor) + (random.uniform(0, 5) * level)
            h = min(h, max_allowed_height) # clamp
            
            self.canvas.coords(line, 
                               self.canvas.coords(line)[0], 
                               center_y - h/2, 
                               self.canvas.coords(line)[2], 
                               center_y + h/2)
            self.canvas.itemconfig(line, fill=self.wave_color)
            
        self.animation_id = self.after(30, self.animate_wave)

    def reset_wave(self):
        center_y = self.h / 2
        for line in self.wave_lines:
            self.canvas.coords(line, 
                               self.canvas.coords(line)[0], 
                               center_y - 2, 
                               self.canvas.coords(line)[2], 
                               center_y + 2)
            self.canvas.itemconfig(line, fill=self.flat_color)

if __name__ == "__main__":
    app = FloatingWidget(width=100, height=30)
    app.mainloop()
