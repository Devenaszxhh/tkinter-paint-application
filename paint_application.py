import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageChops, ImageDraw, ImageTk

# 1. PEACH COLOR PALETTE AND FONT (change these to make the design your own)
PEACH_BG = "#8860F7"       # window background
PEACH_PANEL = "#8860F7"    # toolbar background
PEACH_BUTTON = "#FFBE98"   # button color
PEACH_HOVER = "#AE4A10"    # button color while it is pressed
TEXT_COLOR = "#5C3D2E"     # text color
FONT_MAIN = ("Arial", 10, "bold")

# 2. MAIN WINDOW AND CANVAS SETTINGS
CANVAS_WIDTH = 900
CANVAS_HEIGHT = 550
MAX_UNDO = 50              # how many drawing actions can be undone

root = tk.Tk()
root.title("My Paint Application")
root.geometry("1000x780")
root.configure(bg=PEACH_BG)

# A frame around the canvas works as a peach border.
canvas_frame = tk.Frame(root, bg=PEACH_BUTTON, padx=4, pady=4)
canvas_frame.pack(padx=20, pady=15)

canvas = tk.Canvas(canvas_frame, width=CANVAS_WIDTH, height=CANVAS_HEIGHT,
                   bg="white", cursor="cross", highlightthickness=0)
canvas.pack()

# Pillow image stores the drawing so it can be saved.
image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
draw = ImageDraw.Draw(image)
canvas_image = None

# 3. DRAWING SETTINGS
current_color = "black"
brush_size = 5
tool = "brush"
start_x = start_y = None
last_x = last_y = None
preview_shape = None
undo_stack = []            # earlier copies of the image, used by Undo
fill_shape = tk.BooleanVar(value=False)   # True = rectangles/ovals/triangles are filled


# 4. HELPER FUNCTIONS (keep the Tkinter canvas and the Pillow image identical)
def shape_box(x0, y0, x1, y1):
    """Return the box in left/top/right/bottom order (Pillow needs this)."""
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

def pillow_box(x0, y0, x1, y1):
    """Pillow draws outlines INSIDE the box, Tkinter draws them centered on it.
    Growing the Pillow box by half the brush size makes both look the same."""
    left, top, right, bottom = shape_box(x0, y0, x1, y1)
    half = brush_size / 2
    return left - half, top - half, right + half, bottom + half

def triangle_points(x0, y0, x1, y1):
    """Three corner points of a triangle that fits inside the dragged box."""
    left, top, right, bottom = shape_box(x0, y0, x1, y1)
    return [((left + right) / 2, top), (right, bottom), (left, bottom)]

def draw_round_line(x0, y0, x1, y1, color):
    """Pillow line with round ends, like the round brush on the Tkinter canvas."""
    draw.line((x0, y0, x1, y1), fill=color, width=brush_size)
    r = brush_size / 2
    for x, y in ((x0, y0), (x1, y1)):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)

def save_undo_state():
    """Remember the current image so Undo can bring it back."""
    undo_stack.append(image.copy())
    if len(undo_stack) > MAX_UNDO:
        undo_stack.pop(0)


# 5. TOOL FUNCTIONS
def choose_color():
    """Open the color chooser and update the drawing color."""
    selected = colorchooser.askcolor(title="Choose a color")
    if selected[1] is not None:
        set_color(selected[1])

def set_color(color):
    """Change the drawing color (used by the color picker and quick colors)."""
    global current_color, tool
    current_color = color
    if tool == "eraser":       # picking a color while erasing goes back to the brush
        tool = "brush"
    color_button.config(bg=current_color)

def set_tool(selected_tool):
    """Change the active drawing tool."""
    global tool
    tool = selected_tool

def change_brush_size(value):
    """Update the brush size using the slider."""
    global brush_size
    brush_size = int(float(value))


# 6. FREEHAND DRAWING
def start_drawing(event):
    """Remember the mouse position when drawing starts."""
    global last_x, last_y, start_x, start_y, preview_shape
    save_undo_state()                      # so this whole action can be undone
    preview_shape = None
    last_x, last_y = event.x, event.y
    start_x, start_y = event.x, event.y
    if tool in ("brush", "eraser"):        # a single click leaves a dot
        color = "white" if tool == "eraser" else current_color
        r = brush_size / 2
        canvas.create_oval(event.x - r, event.y - r, event.x + r, event.y + r,
                           fill=color, outline=color)
        draw.ellipse((event.x - r, event.y - r, event.x + r, event.y + r),
                     fill=color)

def draw_motion(event):
    """Draw while the left mouse button is held."""
    global last_x, last_y
    if start_x is None:
        return
    color = "white" if tool == "eraser" else current_color
    if tool in ("brush", "eraser"):
        # Draw on the visible Tkinter canvas.
        canvas.create_line(last_x, last_y, event.x, event.y,
                           fill=color, width=brush_size,
                           capstyle=tk.ROUND, smooth=True)
        # Draw on the Pillow image for saving (round ends, same as the canvas).
        draw_round_line(last_x, last_y, event.x, event.y, color)
        last_x, last_y = event.x, event.y
    else:
        preview_shape_drawing(event)


# 7. SHAPE DRAWING
def preview_shape_drawing(event):
    """Show a temporary shape while the mouse is dragged."""
    global preview_shape
    if preview_shape is not None:
        canvas.delete(preview_shape)
    fill = current_color if fill_shape.get() else ""
    if tool == "line":
        preview_shape = canvas.create_line(
            start_x, start_y, event.x, event.y,
            fill=current_color, width=brush_size)
    elif tool == "rectangle":
        preview_shape = canvas.create_rectangle(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill, width=brush_size)
    elif tool == "oval":
        preview_shape = canvas.create_oval(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill, width=brush_size)
    elif tool == "triangle":
        preview_shape = canvas.create_polygon(
            triangle_points(start_x, start_y, event.x, event.y),
            outline=current_color, fill=fill, width=brush_size)

def finish_drawing(event):
    """Store the selected shape in the Pillow image."""
    global preview_shape, start_x, start_y
    if start_x is None:
        return
    fill = current_color if fill_shape.get() else None
    if tool == "line":
        draw.line((start_x, start_y, event.x, event.y),
                  fill=current_color, width=brush_size)
    elif tool == "rectangle":
        draw.rectangle(pillow_box(start_x, start_y, event.x, event.y),
                       outline=current_color, fill=fill, width=brush_size)
    elif tool == "oval":
        draw.ellipse(pillow_box(start_x, start_y, event.x, event.y),
                     outline=current_color, fill=fill, width=brush_size)
    elif tool == "triangle":
        points = triangle_points(start_x, start_y, event.x, event.y)
        if fill:
            draw.polygon(points, fill=fill, outline=current_color)
        draw.line(points + [points[0]], fill=current_color,
                  width=brush_size, joint="curve")
    if tool in ("line", "rectangle", "oval", "triangle"):
        preview_shape = None
        refresh_canvas()
    # If nothing changed (a click without drawing), do not keep an empty undo step.
    if undo_stack and ImageChops.difference(undo_stack[-1], image).getbbox() is None:
        undo_stack.pop()
    start_x = start_y = None


# 8. CANVAS MANAGEMENT
def refresh_canvas():
    """Display the current Pillow image on the Tkinter canvas."""
    global canvas_image
    canvas.delete("all")
    canvas_image = ImageTk.PhotoImage(image)
    canvas.create_image(0, 0, anchor="nw", image=canvas_image)

def undo():
    """Remove the most recent drawing action (stroke, shape, clear or open)."""
    global image, draw, preview_shape
    if not undo_stack:
        return
    image = undo_stack.pop()
    draw = ImageDraw.Draw(image)
    preview_shape = None
    refresh_canvas()

def clear_canvas():
    """Replace the current drawing with a blank white image."""
    global image, draw, preview_shape
    if not messagebox.askyesno("Clear canvas",
                               "Are you sure you want to clear the canvas?"):
        return
    save_undo_state()
    image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
    draw = ImageDraw.Draw(image)
    preview_shape = None
    refresh_canvas()


# 9. OPEN AND SAVE IMAGE
def open_image():
    """Open an image and display it on the canvas."""
    global image, draw
    file_path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
    if file_path:
        try:
            opened_image = Image.open(file_path).convert("RGB")
            opened_image = opened_image.resize((CANVAS_WIDTH, CANVAS_HEIGHT))
            save_undo_state()
            image = opened_image
            draw = ImageDraw.Draw(image)
            refresh_canvas()
        except Exception as error:
            messagebox.showerror("Error", f"Could not open image:\n{error}")

def save_image():
    """Save the current drawing as an image file."""
    file_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG Image", "*.png"),
                   ("JPEG Image", "*.jpg"),
                   ("Bitmap Image", "*.bmp")])
    if file_path:
        try:
            image.save(file_path)
            messagebox.showinfo("Saved", "Your drawing has been saved!")
        except Exception as error:
            messagebox.showerror("Error", f"Could not save image:\n{error}")


# 10. TOOLBAR
def make_button(parent, text, command):
    """Create one peach button so we do not repeat the styling."""
    return tk.Button(parent, text=text, command=command,
                     bg=PEACH_BUTTON, fg=TEXT_COLOR,
                     activebackground=PEACH_HOVER, activeforeground=TEXT_COLOR,
                     font=FONT_MAIN, relief="flat", padx=10, pady=4,
                     cursor="hand2")

# Row 1: tools and brush size
toolbar = tk.Frame(root, bg=PEACH_PANEL, padx=10, pady=8)
toolbar.pack(pady=5)

color_button = make_button(toolbar, "Choose Color", choose_color)
color_button.pack(side="left", padx=4)

make_button(toolbar, "Brush",
            lambda: set_tool("brush")).pack(side="left", padx=4)
make_button(toolbar, "Eraser",
            lambda: set_tool("eraser")).pack(side="left", padx=4)
make_button(toolbar, "Line",
            lambda: set_tool("line")).pack(side="left", padx=4)
make_button(toolbar, "Rectangle",
            lambda: set_tool("rectangle")).pack(side="left", padx=4)
make_button(toolbar, "Oval",
            lambda: set_tool("oval")).pack(side="left", padx=4)
make_button(toolbar, "Triangle",
            lambda: set_tool("triangle")).pack(side="left", padx=4)

tk.Label(toolbar, text="Brush Size:", bg=PEACH_PANEL,
         fg=TEXT_COLOR, font=FONT_MAIN).pack(side="left", padx=(10, 3))

size_slider = tk.Scale(toolbar, from_=1, to=100, orient="horizontal",
                       command=change_brush_size, length=150,
                       bg=PEACH_PANEL, fg=TEXT_COLOR,
                       troughcolor=PEACH_BUTTON, highlightthickness=0)
size_slider.set(5)
size_slider.pack(side="left", padx=3)

# Row 2: quick colors, fill option, undo, clear, open, save
toolbar2 = tk.Frame(root, bg=PEACH_PANEL, padx=10, pady=8)
toolbar2.pack(pady=5)

tk.Label(toolbar2, text="Quick Colors:", bg=PEACH_PANEL,
         fg=TEXT_COLOR, font=FONT_MAIN).pack(side="left", padx=(0, 4))

for quick_color in ("black", "red", "blue", "green", "yellow", "purple"):
    tk.Button(toolbar2, bg=quick_color, activebackground=quick_color,
              width=3, relief="raised", cursor="hand2",
              command=lambda c=quick_color: set_color(c)
              ).pack(side="left", padx=2)

tk.Checkbutton(toolbar2, text="Fill Shapes", variable=fill_shape,
               bg=PEACH_PANEL, fg=TEXT_COLOR, font=FONT_MAIN,
               activebackground=PEACH_PANEL, activeforeground=TEXT_COLOR,
               selectcolor=PEACH_BUTTON).pack(side="left", padx=(14, 4))

make_button(toolbar2, "Undo", undo).pack(side="left", padx=4)
make_button(toolbar2, "Clear", clear_canvas).pack(side="left", padx=4)
make_button(toolbar2, "Open", open_image).pack(side="left", padx=4)
make_button(toolbar2, "Save", save_image).pack(side="left", padx=4)


# 11. CONNECT MOUSE EVENTS
canvas.bind("<Button-1>", start_drawing)
canvas.bind("<B1-Motion>", draw_motion)
canvas.bind("<ButtonRelease-1>", finish_drawing)
root.bind("<Control-z>", lambda event: undo())    # keyboard shortcut for Undo

# 12. RUN THE APPLICATION
root.mainloop()