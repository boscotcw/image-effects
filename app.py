import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


def choose_file(
    root: tk.Tk,
    selected_file: tk.StringVar,
    preview_label: tk.Label,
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
        preview_label.configure(image=photo, text="")
        return photo
    return None


def show_layout_examples(root: tk.Tk) -> None:
    """Open a second window demonstrating pack, grid, and Toplevel."""
    window = tk.Toplevel(root)
    window.title("Layout examples")
    window.geometry("440x320")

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


def main_window() -> None:
    """Create the main application window."""
    root = tk.Tk()
    root.title("Simple image effects")
    root.geometry("800x600")

    selected_file = tk.StringVar(value="No file selected.")
    preview_image: ImageTk.PhotoImage | None = None

    tk.Label(root, text="Simple image effect editor", font=("TkDefaultFont", 16)).pack(
        padx=16, pady=(16, 16)
    )

    mainframe = tk.Frame(root, padx=12, pady=12, relief=tk.GROOVE, borderwidth=0)
    mainframe.pack(fill="both", expand=True, padx=12, pady=12)
    mainframe.rowconfigure(0, weight=3)
    mainframe.rowconfigure(1, weight=1)
    mainframe.columnconfigure(0, weight=2)
    mainframe.columnconfigure(1, weight=3)

    actions = tk.Frame(mainframe, padx=12, pady=12, width=440, relief=tk.GROOVE)
    actions.grid(row=0, column=0, sticky="nsew", padx=12, pady=8)
    actions.columnconfigure(0, weight=1)
    actions.columnconfigure(1, weight=1)

    preview = tk.Frame(mainframe, padx=12, pady=12, width=440, relief=tk.GROOVE)
    preview.grid(row=0, column=1, sticky="nsew", padx=12, pady=8)
    preview_label = tk.Label(preview, text="Choose an image to preview")
    preview_label.pack(fill="both", expand=True)

    def choose_and_preview() -> None:
        nonlocal preview_image
        photo = choose_file(root, selected_file, preview_label)
        if photo is not None:
            preview_image = photo

    tk.Button(actions, text="Choose an image...", command=choose_and_preview).grid(
        row=0, column=0, padx=4, pady=4
    )
    tk.Button(
        actions,
        text="Open layout examples",
        command=lambda: show_layout_examples(root),
    ).grid(
        row=0, column=1, padx=4, pady=4
    )
    tk.Button(
        actions,
        text="Open place example",
        command=lambda: show_place_example(root),
    ).grid(
        row=1, column=0, columnspan=2, padx=4, pady=4
    )

    tk.Label(mainframe, textvariable=selected_file, wraplength=440).grid(
        row=1, column=0, columnspan=2, sticky="nsew", padx=16, pady=8
    )

    # Tkinter runs callbacks (button commands, etc.) through this event loop.
    root.mainloop()


if __name__ == "__main__":
    main_window()