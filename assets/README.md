# WidgetShell Assets

This directory contains assets for WidgetShell.

## Required Files

### AppIcon.icns
The application icon for the macOS Dock and Finder.

**How to create:**
1. Create a 1024x1024 PNG image of your icon
2. Use the `iconutil` command to convert:
   ```bash
   # Create iconset directory
   mkdir -p AppIcon.iconset
   # Generate all required sizes
   sips -z 16 16 your_icon.png --out AppIcon.iconset/icon_16x16.png
   sips -z 32 32 your_icon.png --out AppIcon.iconset/icon_16x16@2x.png
   sips -z 32 32 your_icon.png --out AppIcon.iconset/icon_32x32.png
   sips -z 64 64 your_icon.png --out AppIcon.iconset/icon_32x32@2x.png
   sips -z 128 128 your_icon.png --out AppIcon.iconset/icon_128x128.png
   sips -z 256 256 your_icon.png --out AppIcon.iconset/icon_128x128@2x.png
   sips -z 256 256 your_icon.png --out AppIcon.iconset/icon_256x256.png
   sips -z 512 512 your_icon.png --out AppIcon.iconset/icon_256x256@2x.png
   sips -z 512 512 your_icon.png --out AppIcon.iconset/icon_512x512.png
   sips -z 1024 1024 your_icon.png --out AppIcon.iconset/icon_512x512@2x.png
   # Convert to icns
   iconutil -c icns AppIcon.iconset
   ```

### menubar_icon.pdf
A template vector icon for the menu bar (status bar icon).

**Requirements:**
- Size: 18x18 points at 72 DPI (or 36x36 at 144 DPI for Retina)
- Format: PDF or PNG with transparency
- Style: Simple, monochrome, template image (adapts to dark/light mode)

**How to create:**
1. Design a simple icon in Figma, Sketch, or Illustrator
2. Export as PDF or 2x PNG
3. Name it `menubar_icon.pdf` or `menubar_icon.png`

## Placeholder Icons

For development, you can use the placeholder files below. Replace them with proper icons before distribution.

### Creating Placeholder Icons

```bash
# Create a simple placeholder PNG
python3 -c "
from PIL import Image
img = Image.new('RGBA', (1024, 1024), (10, 132, 255, 255))
img.save('AppIcon.png')
"

# Or use the system icon
cp /System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/GenericApplicationIcon.icns AppIcon.icns
```

## Icon Design Guidelines

### App Icon
- Use the SF Symbols style (rounded corners, simple shapes)
- Include a subtle gradient or shadow for depth
- Test at all sizes (16x16 to 1024x1024)

### Menu Bar Icon
- Keep it simple and recognizable at 18x18
- Use a single color (system will handle dark/light)
- Avoid fine details that won't render well small
- Common motifs: bolt, grid, widget, gauge