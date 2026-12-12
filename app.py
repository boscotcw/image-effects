from collections.abc import Callable
from dataclasses import dataclass

import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

from effects import add_noise


DEFAULT_WINDOW_SIZE = (800, 600)
MIN_WINDOW_SIZE = (600, 400)


@dataclass
class NoiseParameters:
    min_brightness: int = 0
    max_brightness: int = 255
    opacity: float = 0.1


class ImageEffectsApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.selected_file = tk.StringVar(value="No file selected.")
        self.original_image: Image.Image | None = None
        self.current_preview: Image.Image | None = None
        self.preview_image: ImageTk.PhotoImage | None = None
        self._preview_resize_job: str | None = None
        self.noise_parameters = NoiseParameters()
        self._build_ui()


    def _build_ui(self):
        self.root.title("Simple image effects")
        self.root.geometry(f"{DEFAULT_WINDOW_SIZE[0]}x{DEFAULT_WINDOW_SIZE[1]}")
        self.root.minsize(MIN_WINDOW_SIZE[0], MIN_WINDOW_SIZE[1])
        tk.Label(self.root, text="Simple image effect editor", font=("TkDefaultFont", 16)).pack(
            padx=16, pady=(16, 16)
        )
        self._build_mainframe()


    def _build_mainframe(self):
        self.mainframe = tk.Frame(self.root, padx=12, pady=12, relief=tk.GROOVE, borderwidth=1)
        self.mainframe.pack(fill="both", expand=True, padx=12, pady=12)
        self.mainframe.rowconfigure(0, weight=3)
        self.mainframe.rowconfigure(1)
        self.mainframe.columnconfigure(0, weight=2)
        self.mainframe.columnconfigure(1, weight=3)
        self._build_preview()
        self._build_actions()
        # tk.Label(self.mainframe, textvariable=self.selected_file, wraplength=440).grid(
        #     row=1, column=0, columnspan=2, sticky="ew", padx=16, pady=8
        # )


    def _build_preview(self):
        self.preview = tk.Frame(self.mainframe, padx=12, pady=12, width=440, relief=tk.GROOVE)
        self.preview.grid(row=0, column=1, sticky="nsew", padx=12, pady=8)
        self.preview_label = tk.Label(self.preview, text="Choose an image to preview")
        self.preview_label.pack(fill="both", expand=True)
        self.preview_label.bind("<Configure>", self._schedule_preview_resize)


    def _build_actions(self):
        self.actions = tk.Frame(self.mainframe, padx=12, pady=12, width=440, relief=tk.GROOVE)
        self.actions.grid(row=0, column=0, sticky="new", padx=12, pady=8)
        self.actions.columnconfigure(0, weight=1)
        self.actions.columnconfigure(1, weight=1)
        self.actions.rowconfigure(0, weight=1)

        tk.Button(self.actions, text="Choose an image...", command=self._choose_image).grid(
            row=0, column=0, padx=4, pady=4, sticky="ew",
        )
        tk.Button(
            self.actions,
            text="Add noise (example effect)",
            command=self._open_noise_window,
        ).grid(
            row=0, column=1, padx=4, pady=4, sticky="ew"
        )
        tk.Button(
            self.actions,
            text="Open place example",
            command=lambda: show_place_example(self.root),
        ).grid(
            row=1, column=0, columnspan=2, padx=4, pady=4, sticky="ew"
        )


    def run(self) -> None:
        self.root.mainloop()

    def _choose_image(self) -> None:
        image = choose_image_file(self.root, self.selected_file)
        if image is not None:
            self.original_image = image
            self._display_preview(image)

    def _display_preview(self, image: Image.Image) -> None:
        self.current_preview = image.copy()
        self._render_preview()

    def _schedule_preview_resize(self, event: tk.Event) -> None:
        RESIZE_DELAY_MS = 50
        if event.width <= 1 or event.height <= 1:
            return
        if self._preview_resize_job is not None:
            self.root.after_cancel(self._preview_resize_job)
        self._preview_resize_job = self.root.after(RESIZE_DELAY_MS, self._render_preview)

    def _render_preview(self) -> None:
        self._preview_resize_job = None
        if self.current_preview is None:
            return

        width = self.preview_label.winfo_width()
        height = self.preview_label.winfo_height()
        if width <= 1 or height <= 1:
            return

        scale = min(
            width / self.current_preview.width,
            height / self.current_preview.height,
        )
        size = (
            max(1, round(self.current_preview.width * scale)),
            max(1, round(self.current_preview.height * scale)),
        )
        preview = self.current_preview.resize(size, Image.Resampling.LANCZOS)
        self.preview_image = ImageTk.PhotoImage(preview)
        self.preview_label.configure(image=self.preview_image, text="")

    def _open_noise_window(self) -> None:
        if self.original_image is None:
            messagebox.showerror(
                "No image loaded",
                "Please load an image before trying to add noise.",
                parent=self.root,
            )
            return
        show_preview_add_noise(
            self.root,
            self._apply_noise,
            self.noise_parameters,
        )

    def _apply_noise(
        self,
        min_brightness: int,
        max_brightness: int,
        opacity: float,
    ) -> None:
        if self.original_image is None:
            raise ValueError("Load an image before applying noise.")
        result = add_noise(
            self.original_image,
            min_brightness=min_brightness,
            max_brightness=max_brightness,
            opacity=opacity,
        )
        self._display_preview(result)


def choose_image_file(
    root: tk.Tk,
    selected_file: tk.StringVar,
) -> Image.Image | None:
    """Choose an image and return it for preview or processing."""
    file_path = filedialog.askopenfilename(
        parent=root,
        title="Select a file",
        filetypes=(
            ("Image files", "*.jpg *.jpeg *.png"),
            ("All files", "*.*"),
        ),
    )
    if file_path:
        try:
            with Image.open(file_path) as image:
                original_image = image.convert("RGBA")
        except OSError as error:
            messagebox.showerror(
                "Could not open image",
                f"The selected file could not be displayed:\n{error}",
                parent=root,
            )
            return None

        selected_file.set(file_path)
        return original_image
    return None


def show_preview_add_noise(
    root: tk.Tk,
    apply_effect: Callable[[int, int, float], None],
    parameters: NoiseParameters,
) -> None:
    """Open a window for configuring and applying the noise effect."""
    # Check if there is already a window open for this effect, and if so, bring it to the front.
    WINDOW_TITLE = "Add noise (example effect)"
    for window in root.winfo_children():
        if isinstance(window, tk.Toplevel) and window.title() == WINDOW_TITLE:
            window.lift()
            return
    window = tk.Toplevel(root)
    window.title(WINDOW_TITLE)
    window.geometry(f"{DEFAULT_WINDOW_SIZE[0] // 2}x{DEFAULT_WINDOW_SIZE[1] // 2}")

    # pack stacks this window's sections vertically.
    tk.Label(
        window,
        text="Add black and white noise (example effect) to the preview image.",
        wraplength=400,
    ).pack(padx=12, pady=12)

    # Use pack to put this frame in the window...
    form = tk.Frame(window, padx=12, pady=12, relief=tk.GROOVE, borderwidth=1)
    form.pack(fill="x", padx=12, pady=8)

    # ...then use grid to align the widgets inside that frame.
    tk.Label(form, text="Min brightness (default 0):").grid(row=0, column=0, sticky="w", padx=4, pady=4)
    min_brightness_entry = tk.Entry(form)
    min_brightness_entry.insert(0, str(parameters.min_brightness))
    min_brightness_entry.grid(row=0, column=1, sticky="ew", padx=4, pady=4)
    tk.Label(form, text="Max brightness (default 255):").grid(row=1, column=0, sticky="w", padx=4, pady=4)
    max_brightness_entry = tk.Entry(form)
    max_brightness_entry.insert(0, str(parameters.max_brightness))
    max_brightness_entry.grid(row=1, column=1, sticky="ew", padx=4, pady=4)
    tk.Label(form, text="Opacity (0.0-1.0):").grid(row=2, column=0, sticky="w", padx=4, pady=4)
    opacity_entry = tk.Entry(form)
    opacity_entry.insert(0, str(parameters.opacity))
    opacity_entry.grid(row=2, column=1, sticky="ew", padx=4, pady=4)
    form.columnconfigure(1, weight=1)

    result = tk.StringVar(value=" ")

    def apply_noise_from_form() -> None:
        min_text = min_brightness_entry.get().strip() or str(parameters.min_brightness)
        max_text = max_brightness_entry.get().strip() or str(parameters.max_brightness)
        opacity_text = opacity_entry.get().strip() or str(parameters.opacity)
        try:
            min_brightness = int(min_text)
            max_brightness = int(max_text)
            opacity = float(opacity_text)
        except ValueError:
            messagebox.showerror(
                "Invalid input",
                "Brightness values must be integers and opacity must be a number.",
                parent=window,
            )
            return

        try:
            apply_effect(min_brightness, max_brightness, opacity)
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=window)
            return

        parameters.min_brightness = min_brightness
        parameters.max_brightness = max_brightness
        parameters.opacity = opacity
        result.set(
            f"Applied noise: min {min_brightness}, max {max_brightness}, "
            f"opacity {opacity}."
        )

    tk.Button(form, text="Add Noise", command=apply_noise_from_form).grid(
        row=3, column=0, columnspan=2, sticky="ew", padx=4, pady=8
    )
    tk.Label(window, textvariable=result, wraplength=400).pack(padx=12, pady=8)
    tk.Button(window, text="Close this window", command=window.destroy).pack(pady=8)


def show_place_example(root: tk.Tk) -> None:
    """Show place for a small, fixed-position example."""
    window = tk.Toplevel(root)
    window.title("place example")
    window.geometry("360x180")

    tk.Label(
        window,
        text="place positions widgets at fixed x/y coordinates.",
    ).place(x=20, y=20)
    tk.Button(window, text="Close", command=window.destroy).place(x=20, y=70)
    tk.Label(
        window,
        text="Useful for overlays; usually not ideal for a resizable form.",
        wraplength=180,
        justify="left",
    ).place(x=120, y=65)



if __name__ == "__main__":
    app = ImageEffectsApp()
    app.run()
