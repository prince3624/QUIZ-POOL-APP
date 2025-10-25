import tkinter as tk
import time

def draw_gradient_background(root, start_color="#1e3c72", end_color="#2a5298"):
    """
    উইন্ডোতে একটি গ্র্যাডিয়েন্ট ব্যাকগ্রাউন্ড আঁকে।
    (আগের মতোই)
    """
    canvas = tk.Canvas(root, highlightthickness=0)
    canvas.place(x=0, y=0, relwidth=1, relheight=1)

    root.update_idletasks()
    
    r1, g1, b1 = root.winfo_rgb(start_color)
    r2, g2, b2 = root.winfo_rgb(end_color)

    r1, g1, b1 = r1/256, g1/256, b1/256
    r2, g2, b2 = r2/256, g2/256, b2/256

    height = root.winfo_height()
    width = root.winfo_width()

    for i in range(height):
        r = int(r1 + (r2 - r1) * (i / height))
        g = int(g1 + (g2 - g1) * (i / height))
        b = int(b1 + (b2 - b1) * (i / height))
        color = f'#{r:02x}{g:02x}{b:02x}'
        canvas.create_line(0, i, width, i, fill=color)

    return canvas
    
def create_scrollable_area(parent_frame, bg_color=None, padx=20, pady=10):
    """
    একটি স্ক্রোলযোগ্য ফ্রেম তৈরি করে।
    (আগের মতোই)
    """
    if bg_color is None:
        bg_color = "#f5f7fa"

    scroll_container = tk.Frame(parent_frame, bg=bg_color)
    scroll_container.pack(fill="both", expand=True, padx=padx, pady=pady)

    canvas = tk.Canvas(scroll_container, bg=bg_color, highlightthickness=0)
    scrollbar = tk.Scrollbar(
        scroll_container, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg=bg_color)

    canvas_window_id = canvas.create_window(
        (0, 0), window=scrollable_frame, anchor="nw")

    def _on_scrollable_frame_configure(e):
        canvas.configure(scrollregion=canvas.bbox("all"))
    
    scrollable_frame.bind("<Configure>", _on_scrollable_frame_configure)

    def _on_canvas_configure(event):
        canvas.itemconfigure(canvas_window_id, width=event.width)
        canvas.configure(scrollregion=canvas.bbox("all"))

    canvas.bind("<Configure>", _on_canvas_configure)

    canvas.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    return scrollable_frame