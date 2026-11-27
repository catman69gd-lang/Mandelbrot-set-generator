"""
Mandelbrot Set Generator
------------------------
Click "Create new" to render a Mandelbrot image from a random zoom
location with a random color palette.

Requirements:  pip install numpy      (tkinter ships with Python)
Run with:      python mandelbrot_app.py
"""

import random
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np

WIDTH, HEIGHT = 800, 600
MAX_ITER = 300

# Interesting spots along the boundary of the set: (real, imag)
HOTSPOTS = [
    (-0.7436447860, 0.1318252536),
    (-0.7453, 0.1127),
    (-1.25066, 0.02012),
    (-0.1011, 0.9563),
    (0.001643721971153, 0.822467633298876),
    (-1.7499, 0.0),
    (-0.16, 1.0405),
    (-0.77568377, 0.13646737),
    (-0.5, 0.0),
]


def compute_mandelbrot(cx, cy, view_width, max_iter=MAX_ITER):
    """Return a float array of smoothed escape values (0 = inside the set)."""
    view_height = view_width * HEIGHT / WIDTH
    xs = np.linspace(cx - view_width / 2, cx + view_width / 2, WIDTH)
    ys = np.linspace(cy - view_height / 2, cy + view_height / 2, HEIGHT)
    c = xs[None, :] + 1j * ys[:, None]

    z = np.zeros_like(c)
    out = np.zeros(c.shape, dtype=np.float64)
    alive = np.ones(c.shape, dtype=bool)

    for i in range(max_iter):
        z[alive] = z[alive] ** 2 + c[alive]
        abs2 = z.real ** 2 + z.imag ** 2
        escaped = alive & (abs2 > 256.0)
        if escaped.any():
            # Smooth (continuous) iteration count to avoid color banding
            log_zn = np.log(abs2[escaped]) / 2.0
            out[escaped] = i + 1 - np.log2(log_zn)
            alive &= ~escaped
        if not alive.any():
            break

    out[alive] = 0.0  # points inside the set stay black
    return out


def colorize(values, phase, freq):
    """Turn escape values into an RGB uint8 image using a cosine palette."""
    t = values * 0.05
    rgb = np.empty(values.shape + (3,), dtype=np.float64)
    for ch in range(3):
        rgb[..., ch] = 0.5 + 0.5 * np.cos(2 * np.pi * (freq[ch] * t + phase[ch]))
    rgb[values == 0] = 0.0
    return (rgb * 255).astype(np.uint8)


class MandelbrotApp:
    def __init__(self, root):
        self.root = root
        root.title("Mandelbrot Set Generator")
        root.resizable(False, False)

        self.photo = None

        self.label = tk.Label(root, width=WIDTH, height=HEIGHT, bg="black")
        self.label.pack()

        bar = tk.Frame(root, padx=8, pady=8)
        bar.pack(fill="x")

        self.create_btn = tk.Button(
            bar, text="Create new", font=("Arial", 12, "bold"),
            command=self.create_new, padx=12, pady=4,
        )
        self.create_btn.pack(side="left")

        self.save_btn = tk.Button(bar, text="Save image", command=self.save_image, padx=8, pady=4)
        self.save_btn.pack(side="left", padx=8)

        self.status = tk.StringVar(value="Ready")
        tk.Label(bar, textvariable=self.status, anchor="w").pack(side="left", padx=8)

        # Show the classic full view first
        self.render(-0.5, 0.0, 3.5, phase=(0.0, 0.1, 0.2), freq=(1.0, 1.0, 1.0))

    def create_new(self):
        """Pick a random location, zoom level, and palette, then render."""
        cx, cy = random.choice(HOTSPOTS)
        zoom_width = 10 ** random.uniform(-4.0, -0.3)
        # small jitter so repeated clicks on the same hotspot differ
        cx += random.uniform(-0.5, 0.5) * zoom_width
        cy += random.uniform(-0.5, 0.5) * zoom_width
        phase = tuple(random.random() for _ in range(3))
        freq = tuple(random.uniform(0.6, 2.0) for _ in range(3))
        self.render(cx, cy, zoom_width, phase, freq)

    def render(self, cx, cy, view_width, phase, freq):
        self.create_btn.config(state="disabled")
        self.status.set("Rendering...")
        self.root.update_idletasks()

        values = compute_mandelbrot(cx, cy, view_width)
        img = colorize(values, phase, freq)

        ppm = b"P6 %d %d 255\n" % (WIDTH, HEIGHT) + img.tobytes()
        self.photo = tk.PhotoImage(data=ppm, format="PPM")
        self.label.config(image=self.photo, width=WIDTH, height=HEIGHT)

        self.status.set(f"Center: {cx:.10f} {cy:+.10f}i   Width: {view_width:.3e}")
        self.create_btn.config(state="normal")

    def save_image(self):
        if self.photo is None:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG image", "*.png")]
        )
        if path:
            try:
                self.photo.write(path, format="png")
                self.status.set(f"Saved to {path}")
            except tk.TclError as e:
                messagebox.showerror("Save failed", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    MandelbrotApp(root)
    root.mainloop()
