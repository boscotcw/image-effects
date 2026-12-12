# Image Effects

A small experimental image editor for exploring visual effects and bringing ideas to life. Load an image, add configurable colored noise, preview the result, and save modified stills to assemble into an animated-noise GIF.

## What it can do

- Preview JPG, JPEG, and PNG images, scaling the preview as the app window changes size.
- Add noise between two selectable colors, with adjustable opacity and grain size.
- Choose between square grains and smoother rounded blobs.
- Use a continuous range of noise colors or limit noise to the two selected endpoint colors.
- Save the current modified image as a timestamped PNG beside the original, without a Save As dialog. These stills can be assembled into the finished animation.

## Example

App screenshot:

![Image Effects app screenshot](media/app-screenshot.png)

My original desired end product is an animated noise effect. The sample gif is manually assembled from six versions of the image saved with different random noise settings. The app prepares the still images; GIF assembly happens separately.

 Source image  |  Desired end product 
:-------------------------:|:-------------------------:
![Riverside source image](media/riverside.jpg)  |  ![Animated noise effect example](media/riverside.gif)


## Built with

- Python
- Tkinter for the desktop interface
- Pillow for image loading, processing, previewing, and saving

## Run it

Install Pillow if needed, then launch the app:

```powershell
python -m pip install Pillow
python app.py
```

Tkinter is included with most standard Python installations.

## Why I made this

I love sharing music I enjoy and discover with other people. I use cool-looking images to make my stories more aesthetically pleasing and, hopefully, catch people's attention so they don't skip past them.

I wanted to add animated noise to images I had already prepared, turning them into something more than a static image. This app lets me add configurable noise and save several differently processed versions, which I can assemble into the animated GIF shown above. Learning a little Tkinter along the way is a nice bonus.

## Inspiration

One of my favourite song [Home - Patterns ft. wisteriairoha](https://www.youtube.com/watch?v=MSPIamUH6Hs), by [Patterns](https://www.youtube.com/@PrettyPatterns) featuring [wisteriairoha](https://www.youtube.com/@wisteriairoha), inspired the image and the idea for this project. 
