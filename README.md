# tkinter-Paint-Application
**Name:** Nash Niño Paul N. Iguiz
**Section:** BS-INFOTECH SE-3A


A desktop Paint Application built with Python, Tkinter and Pillow. The original structure
(numbered sections, peach palette, helper `make_button`, Pillow image behind the canvas) is kept.

**How to run:** `python -m pip install pillow`, then `python paint_application.py`

## REQUIREMENTS COMPLETED

- **Bigger brush range**
- **Undo button**
- **Filled shapes**
- **Extra shape tool (Triangle)**
- **Confirm before clearing**
- **Quick colors (six one-click colors)**

---

### 1. Bigger brush range
So, what I did here, ma'am, was change the brush size slider. Originally, the maximum brush size was only 30.

Snippet of the original code:
```python
size_slider = tk.Scale(toolbar, from_=1, to=30, orient="horizontal", ...
```
To change the range, I just changed the value `to=30` to `to=100`:
```python
size_slider = tk.Scale(toolbar, from_=1, to=100, orient="horizontal", ...
```
So the saved image matches the canvas, I also made the Pillow freehand lines use round ends
(`draw_round_line`) like the canvas brush, because thick strokes looked jagged in the saved file.
The Pillow image is 900 x 550, the same size as the canvas.

### 2. Undo button
Before every action, `save_undo_state()` stores a copy of the Pillow image in `undo_stack`.
`undo()` restores the last copy and calls `refresh_canvas()`. This works for strokes, shapes,
Clear and Open. A click that changes nothing does not add an undo step. Shortcut: Ctrl + Z.

### 3. Filled shapes
Added a **Fill Shapes** checkbox (`fill_shape`). When ticked, the preview uses `fill=current_color`
and the Pillow shape is drawn with `fill=current_color`. It works for rectangle, oval and triangle.

### 4. Extra shape tool: Triangle
Added a **Triangle** button. `triangle_points()` computes 3 points from the dragged box.
The preview uses `canvas.create_polygon` and the final shape is drawn on the Pillow image so it is saved.

### 5. Confirm before clearing
`clear_canvas()` now asks `messagebox.askyesno("Clear canvas", ...)`. Yes clears, No does nothing.

### 6. Quick colors
A row of six buttons (black, red, blue, green, yellow, purple). Each calls `set_color(color)`,
which changes the drawing color immediately.

---

## ERRORS FIXED
| Error | Fix |
| --- | --- |
| Dragging a rectangle or oval up/left crashed Pillow (`x1 must be >= x0`) | `shape_box()` sorts the coordinates |
| Saved shape outlines were thicker/thinner than the preview | `pillow_box()` offsets the box by half the brush size |
| Saved brush strokes had gaps/jagged joints at large sizes | `draw_round_line()` adds round ends |
| A single click with the brush drew nothing | A dot is drawn on mouse press |
| Choosing a color switched any shape tool back to Brush | Only the Eraser switches back to Brush |
| Toolbar would not fit the window after adding buttons | Toolbar split into two rows, window height 780 |

## SCREENSHOT
Add your screenshot of the whole UI here: `![UI](Screenshot.png)`
