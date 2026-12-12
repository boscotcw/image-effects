import random

from PIL import Image


def add_noise(
    image: Image.Image,
    min_brightness: int = 0,
    max_brightness: int = 255,
    opacity: float = 0.1,
) -> Image.Image:
    """Blend a random grayscale noise layer over an image."""
    if not 0 <= min_brightness <= 255:
        raise ValueError("Minimum brightness must be between 0 and 255.")
    if not 0 <= max_brightness <= 255:
        raise ValueError("Maximum brightness must be between 0 and 255.")
    if min_brightness > max_brightness:
        raise ValueError("Minimum brightness cannot exceed maximum brightness.")
    if not 0.0 <= opacity <= 1.0:
        raise ValueError("Opacity must be between 0.0 and 1.0.")

    original = image.convert("RGBA")
    noise_values = bytes(
        random.randint(min_brightness, max_brightness)
        for _ in range(image.width * image.height)
    )
    noise = Image.frombytes("L", image.size, noise_values).convert("RGB")
    result = Image.blend(original.convert("RGB"), noise, opacity)
    result.putalpha(original.getchannel("A"))
    return result
