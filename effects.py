import random

from PIL import Image, ImageOps


def add_noise(
    image: Image.Image,
    min_color: tuple[int, int, int] = (0, 0, 0),
    max_color: tuple[int, int, int] = (255, 255, 255),
    opacity: float = 0.1,
    grain_size: int = 1,
    binary_noise: bool = False,
    rounded_blobs: bool = False,
) -> Image.Image:
    """Blend a noise layer sampled between two RGB colors."""
    for name, color in (("Minimum", min_color), ("Maximum", max_color)):
        if (
            not isinstance(color, tuple)
            or len(color) != 3
            or any(
                isinstance(channel, bool)
                or not isinstance(channel, int)
                or not 0 <= channel <= 255
                for channel in color
            )
        ):
            raise ValueError(f"{name} color must be an RGB tuple of integers from 0 to 255.")
    if not 0.0 <= opacity <= 1.0:
        raise ValueError("Opacity must be between 0.0 and 1.0.")
    if isinstance(grain_size, bool) or not isinstance(grain_size, int) or grain_size < 1:
        raise ValueError("Grain size must be a positive integer.")
    if not isinstance(binary_noise, bool):
        raise ValueError("Binary noise must be enabled or disabled.")
    if not isinstance(rounded_blobs, bool):
        raise ValueError("Rounded blobs must be enabled or disabled.")

    original = image.convert("RGBA")
    noise_grid_size = (
        (image.width + grain_size - 1) // grain_size,
        (image.height + grain_size - 1) // grain_size,
    )
    noise_values = bytes(
        random.choice((0, 255))
        if binary_noise
        else random.randint(0, 255)
        for _ in range(noise_grid_size[0] * noise_grid_size[1])
    )
    noise_grid = Image.frombytes("L", noise_grid_size, noise_values)
    resampling = (
        Image.Resampling.BILINEAR if rounded_blobs else Image.Resampling.NEAREST
    )
    noise_grid = noise_grid.resize(
        (noise_grid_size[0] * grain_size, noise_grid_size[1] * grain_size),
        resample=resampling,
    ).crop((0, 0, image.width, image.height))
    if binary_noise and rounded_blobs:
        noise_grid = noise_grid.point(lambda value: 255 if value >= 128 else 0)
    noise = ImageOps.colorize(noise_grid, black=min_color, white=max_color)
    result = Image.blend(original.convert("RGB"), noise, opacity)
    result.putalpha(original.getchannel("A"))
    return result
