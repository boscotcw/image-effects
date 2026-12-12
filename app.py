import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
DEFAULT_WINDOW_SIZE = (800, 600)
MIN_WINDOW_SIZE = (600, 400)

class ImageEffectsApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.selected_file = tk.StringVar(value="No file selected.")
        self.preview_image: ImageTk.PhotoImage | None = None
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


    def _build_actions(self):
        self.actions = tk.Frame(self.mainframe, padx=12, pady=12, width=440, relief=tk.GROOVE)
        self.actions.grid(row=0, column=0, sticky="new", padx=12, pady=8)
        self.actions.columnconfigure(0, weight=1)
        self.actions.columnconfigure(1, weight=1)
        self.actions.rowconfigure(0, weight=1)
        def choose_and_preview() -> None:
            photo = choose_image_file(self.root, self.selected_file, self.preview_label)
            if photo is not None:
                self.preview_image = photo

        tk.Button(self.actions, text="Choose an image...", command=choose_and_preview).grid(
            row=0, column=0, padx=4, pady=4, sticky="ew",
        )
        tk.Button(
            self.actions,
            text="Open layout examples",
            command=lambda: show_layout_examples(self.root),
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


def choose_image_file(
    root: tk.Tk,
    selected_file: tk.StringVar,
    preview_label: tk.Label | None,
) -> ImageTk.PhotoImage | None:
    """Choose an image and display a scaled preview."""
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
                image.thumbnail((500, 400))
                photo = ImageTk.PhotoImage(image.copy())
        except OSError as error:
            messagebox.showerror(
                "Could not open image",
                f"The selected file could not be displayed:\n{error}",
                parent=root,
            )
            return None

        selected_file.set(file_path)
        if preview_label is not None:
            preview_label.configure(image=photo, text="")
        return photo
    return None


def show_layout_examples(root: tk.Tk) -> None:
    """Open a second window demonstrating pack, grid, and Toplevel."""
    window = tk.Toplevel(root)
    window.title("Layout examples")
    window.geometry(f"{DEFAULT_WINDOW_SIZE[0] // 2}x{DEFAULT_WINDOW_SIZE[1] // 2}")

    # pack stacks this window's sections vertically.
    tk.Label(
        window,
        text="This is a Toplevel: a second window belonging to the same app.",
        wraplength=400,
    ).pack(padx=12, pady=12)

    # Use pack to put this frame in the window...
    form = tk.Frame(window, padx=12, pady=12, relief=tk.GROOVE, borderwidth=1)
    form.pack(fill="x", padx=12, pady=8)

    # ...then use grid to align the widgets inside that frame.
    tk.Label(form, text="Name:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
    name_entry = tk.Entry(form)
    name_entry.grid(row=0, column=1, sticky="ew", padx=4, pady=4)
    tk.Label(form, text="Favorite color:").grid(
        row=1, column=0, sticky="w", padx=4, pady=4
    )
    color_entry = tk.Entry(form)
    color_entry.grid(row=1, column=1, sticky="ew", padx=4, pady=4)
    form.columnconfigure(1, weight=1)

    result = tk.StringVar(value="Type in both fields, then press Show.")

    def show_greeting() -> None:
        name = name_entry.get().strip() or "there"
        color = color_entry.get().strip() or "a color"
        result.set(f"Hello, {name}! You like {color}.")

    tk.Button(form, text="Show", command=show_greeting).grid(
        row=2, column=0, columnspan=2, sticky="ew", padx=4, pady=8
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
