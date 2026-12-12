from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageTk

from effects import add_noise


DEFAULT_WINDOW_SIZE = (800, 600)
MIN_WINDOW_SIZE = (600, 400)


@dataclass
class NoiseParameters:
    min_color: tuple[int, int, int] = (0, 0, 0)
    max_color: tuple[int, int, int] = (255, 255, 255)
    opacity: float = 0.1
    grain_size: int = 1
    binary_noise: bool = False
    rounded_blobs: bool = False


def rgb_to_hex(color: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*color)


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    value = color.removeprefix("#")
    if len(value) != 6:
        raise ValueError("RGB colors must contain six hexadecimal digits.")
    return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))


def save_timestamped_image(image: Image.Image, source_path: Path) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{source_path.stem}_edited_{timestamp}"
    output_path = source_path.with_name(f"{filename}.png")
    suffix = 1
    while output_path.exists():
        output_path = source_path.with_name(f"{filename}_{suffix}.png")
        suffix += 1
    image.save(output_path, format="PNG")
    return output_path


class ImageEffectsApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.selected_file = tk.StringVar(value="No file selected.")
        self.status_message = tk.StringVar(value="Choose an image to begin.")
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
        tk.Label(self.mainframe, textvariable=self.status_message, wraplength=700).grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=16, pady=8
        )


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
        self.save_button = tk.Button(
            self.actions,
            text="Save modified image",
            command=self._save_modified_image,
            state=tk.DISABLED,
        )
        self.save_button.grid(
            row=2, column=0, columnspan=2, padx=4, pady=4, sticky="ew"
        )


    def run(self) -> None:
        self.root.mainloop()

    def _choose_image(self) -> None:
        image = choose_image_file(self.root, self.selected_file)
        if image is not None:
            self.original_image = image
            self._display_preview(image)
            self.status_message.set(f"Loaded {Path(self.selected_file.get()).name}")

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
        self.save_button.configure(state=tk.NORMAL)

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
        min_color: tuple[int, int, int],
        max_color: tuple[int, int, int],
        opacity: float,
        grain_size: int,
        binary_noise: bool,
        rounded_blobs: bool,
    ) -> None:
        if self.original_image is None:
            raise ValueError("Load an image before applying noise.")
        result = add_noise(
            self.original_image,
            min_color=min_color,
            max_color=max_color,
            opacity=opacity,
            grain_size=grain_size,
            binary_noise=binary_noise,
            rounded_blobs=rounded_blobs,
        )
        self._display_preview(result)
        self.status_message.set("Modified preview ready to save.")

    def _save_modified_image(self) -> None:
        if self.current_preview is None:
            return
        source_path = Path(self.selected_file.get())
        try:
            output_path = save_timestamped_image(self.current_preview, source_path)
        except OSError as error:
            messagebox.showerror(
                "Could not save image",
                f"The modified image could not be saved:\n{error}",
                parent=self.root,
            )
            return
        self.status_message.set(f"Saved to {output_path}")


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
    apply_effect: Callable[
        [tuple[int, int, int], tuple[int, int, int], float, int, bool, bool],
        None,
    ],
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
    window.geometry("440x420")

    # pack stacks this window's sections vertically.
    tk.Label(
        window,
        text="Add colored noise between the selected RGB colors.",
        wraplength=400,
    ).pack(padx=12, pady=12)

    # Use pack to put this frame in the window...
    form = tk.Frame(window, padx=12, pady=12, relief=tk.GROOVE, borderwidth=1)
    form.pack(fill="x", padx=12, pady=8)

    # ...then use grid to align the widgets inside that frame.
    min_color_value = tk.StringVar(master=window, value=rgb_to_hex(parameters.min_color))
    max_color_value = tk.StringVar(master=window, value=rgb_to_hex(parameters.max_color))

    def choose_color(
        color_value: tk.StringVar,
        swatch: tk.Label,
        title: str,
    ) -> None:
        _, selected_color = colorchooser.askcolor(
            color=color_value.get(),
            parent=window,
            title=title,
        )
        if selected_color is not None:
            color_value.set(selected_color.upper())
            swatch.configure(background=selected_color)

    tk.Label(form, text="Minimum noise color:").grid(
        row=0, column=0, sticky="w", padx=4, pady=4
    )
    min_color_swatch = tk.Label(
        form,
        width=5,
        relief=tk.SUNKEN,
        background=min_color_value.get(),
    )
    min_color_swatch.grid(row=0, column=1, padx=4, pady=4)
    tk.Label(form, textvariable=min_color_value).grid(
        row=0, column=2, sticky="w", padx=4, pady=4
    )
    tk.Button(
        form,
        text="Choose...",
        command=lambda: choose_color(
            min_color_value, min_color_swatch, "Choose minimum noise color"
        ),
    ).grid(row=0, column=3, padx=4, pady=4)

    tk.Label(form, text="Maximum noise color:").grid(
        row=1, column=0, sticky="w", padx=4, pady=4
    )
    max_color_swatch = tk.Label(
        form,
        width=5,
        relief=tk.SUNKEN,
        background=max_color_value.get(),
    )
    max_color_swatch.grid(row=1, column=1, padx=4, pady=4)
    tk.Label(form, textvariable=max_color_value).grid(
        row=1, column=2, sticky="w", padx=4, pady=4
    )
    tk.Button(
        form,
        text="Choose...",
        command=lambda: choose_color(
            max_color_value, max_color_swatch, "Choose maximum noise color"
        ),
    ).grid(row=1, column=3, padx=4, pady=4)

    tk.Label(form, text="Opacity (0.0-1.0):").grid(row=2, column=0, sticky="w", padx=4, pady=4)
    opacity_entry = tk.Entry(form)
    opacity_entry.insert(0, str(parameters.opacity))
    opacity_entry.grid(row=2, column=1, columnspan=3, sticky="ew", padx=4, pady=4)
    tk.Label(form, text="Grain size in pixels (default 1):").grid(
        row=3, column=0, sticky="w", padx=4, pady=4
    )
    grain_size_entry = tk.Entry(form)
    grain_size_entry.insert(0, str(parameters.grain_size))
    grain_size_entry.grid(row=3, column=1, columnspan=3, sticky="ew", padx=4, pady=4)
    binary_noise = tk.BooleanVar(master=window, value=parameters.binary_noise)
    tk.Checkbutton(
        form,
        text="Use only min/max brightness values",
        variable=binary_noise,
    ).grid(row=4, column=0, columnspan=4, sticky="w", padx=4, pady=4)
    rounded_blobs = tk.BooleanVar(master=window, value=parameters.rounded_blobs)
    tk.Checkbutton(
        form,
        text="Use rounded blobs (grain size > 1)",
        variable=rounded_blobs,
    ).grid(row=5, column=0, columnspan=4, sticky="w", padx=4, pady=4)
    form.columnconfigure(2, weight=1)

    result = tk.StringVar(value=" ")

    def apply_noise_from_form() -> None:
        opacity_text = opacity_entry.get().strip() or str(parameters.opacity)
        grain_size_text = grain_size_entry.get().strip() or str(parameters.grain_size)
        try:
            min_color = hex_to_rgb(min_color_value.get())
            max_color = hex_to_rgb(max_color_value.get())
            opacity = float(opacity_text)
            grain_size = int(grain_size_text)
        except ValueError:
            messagebox.showerror(
                "Invalid input",
                "Choose valid RGB colors, enter a numeric opacity, and use an integer grain size.",
                parent=window,
            )
            return

        try:
            apply_effect(
                min_color,
                max_color,
                opacity,
                grain_size,
                binary_noise.get(),
                rounded_blobs.get(),
            )
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=window)
            return

        parameters.min_color = min_color
        parameters.max_color = max_color
        parameters.opacity = opacity
        parameters.grain_size = grain_size
        parameters.binary_noise = binary_noise.get()
        parameters.rounded_blobs = rounded_blobs.get()
        result.set(
            f"Applied noise: {min_color} to {max_color}, "
            f"opacity {opacity}, grain size {grain_size}, "
            f"binary noise {'on' if parameters.binary_noise else 'off'}, "
            f"rounded blobs {'on' if parameters.rounded_blobs else 'off'}."
        )

    tk.Button(form, text="Add Noise", command=apply_noise_from_form).grid(
        row=6, column=0, columnspan=4, sticky="ew", padx=4, pady=8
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
