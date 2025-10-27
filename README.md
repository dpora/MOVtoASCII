# MOV to ASCII Converter

Convert images and videos to ASCII art with both GUI and command-line interfaces.

## Features

- Convert images to ASCII art
- Convert videos to ASCII frame sequences
- GUI interface with preview
- Command-line interface for batch processing
- Adjustable width and detail levels
- Save as text files or images
- Support for multiple formats

## Files

- `ASCII.py` - Original ASCII conversion functions
- `ascii_interface.py` - Main interface program
- `run_gui.bat` - Windows batch file to easily run the program
- Font files: `courier-mon.ttf`, `courier.ttf` (for text-to-image conversion)

## Quick Start

### GUI Mode (Recommended)
1. Double-click `run_gui.bat` or run:
   ```
   python ascii_interface.py
   ```
2. Click "Browse" to select an image or video file
3. Adjust parameters (width, detail level)
4. Choose output options (text file, image file)
5. Click "Convert Image" or "Convert Video"

### Command Line Mode
```bash
# Convert image with default settings
python ascii_interface.py image.jpg

# Convert with custom width and high detail
python ascii_interface.py image.jpg -c 120 -l

# Convert and save as both text and image
python ascii_interface.py image.jpg -i

# Convert video (first 50 frames)
python ascii_interface.py video.mp4 -v --frames 50 -d output_folder/

# Show all options
python ascii_interface.py --help
```

## Parameters

- **Width (columns)**: Number of characters wide (default: 80)
- **Detail Level**: 
  - Normal: 10 gray levels (faster)
  - High Detail: 70 gray levels (more detailed)

## Supported Formats

### Images
- PNG, JPG, JPEG, BMP, GIF, TIFF

### Videos  
- MP4, AVI, MOV, MKV, WMV, FLV

## Requirements

```bash
pip install pillow numpy opencv-python
```

## Output

- **Text files**: `.txt` files containing ASCII art
- **Image files**: `.png` files showing ASCII art as images
- **Video frames**: Individual text files for each frame

## Tips

- Start with smaller width values (40-80) for preview
- Use high detail mode for better quality (slower processing)
- For videos, limit frames to avoid long processing times
- Monospace fonts work best for viewing ASCII art

## Examples

### Simple image conversion:
```bash
python ascii_interface.py photo.jpg
```
Output: `photo_ascii.txt`

### High quality image with image output:
```bash
python ascii_interface.py photo.jpg -c 120 -l -i
```
Output: `photo_ascii.txt` and `photo_ascii.png`

### Video conversion:
```bash
python ascii_interface.py video.mp4 -v -d frames/ --frames 100
```
Output: 100 text files in `frames/` directory

## Troubleshooting

1. **Import errors**: Install required packages with pip
2. **Font not found**: Font files should be in the same directory
3. **Video not opening**: Check if file format is supported
4. **GUI not working**: Try command-line mode instead

## Original Functions

The program uses the original ASCII conversion functions from `ASCII.py`:
- `covertImageToAscii()` - Converts PIL Image to ASCII text
- `ASCIItoIMAGE()` - Converts ASCII text back to image
- `getAverageL()` - Gets average luminance of image region