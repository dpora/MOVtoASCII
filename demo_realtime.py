#!/usr/bin/env python3
"""
Real-time ASCII Art Converter Demo
Shows the conversion happening character by character
"""

import sys
from ascii_interface import ASCIIConverter
from PIL import Image
import time
import os

def demo_callback(event_type, data):
    """Demo callback that shows real-time conversion progress"""
    if event_type == "start":
        print(f"\\n🎬 Starting conversion: {data}")
        print("=" * 50)
        
    elif event_type == "info":
        print(f"📊 {data}")
        
    elif event_type == "char":
        # Show the character being added in real time
        if data['char_count'] == 1:
            print("\\n🎨 Building ASCII art character by character:")
            print("-" * 40)
        
        # Print current row as it's being built
        if data['char_count'] % data['position'][1] == 1 or data['position'][1] == 0:
            print(f"\\nRow {data['position'][0] + 1}: ", end="", flush=True)
        
        print(data['char'], end="", flush=True)
        
    elif event_type == "row":
        print(f" ✓ ({data['progress']:.1%})")
        
    elif event_type == "complete":
        print(f"\\n\\n🎉 Conversion Complete!")
        print("=" * 50)
        print("Final ASCII Art:")
        print("-" * 40)
        # Show the complete result
        lines = data.split('\\n')[:15]  # Show first 15 lines
        for line in lines:
            print(line)
        if len(lines) >= 15:
            print("... (truncated)")
            
    elif event_type == "error":
        print(f"\\n❌ Error: {data}")

def main():
    print("🎨 Real-Time ASCII Art Converter Demo")
    print("=====================================")
    
    if len(sys.argv) > 1:
        image_file = sys.argv[1]
    else:
        image_file = "Bongos.png"
        
    if not os.path.exists(image_file):
        print(f"❌ Image file '{image_file}' not found!")
        print("Usage: python demo_realtime.py [image_file]")
        return
    
    converter = ASCIIConverter()
    
    try:
        print(f"📸 Loading image: {image_file}")
        image = Image.open(image_file)
        print(f"📏 Image size: {image.size[0]}x{image.size[1]} pixels")
        
        # Ask user for settings
        cols = input("\\n🔢 Enter width in characters (default 30): ").strip()
        cols = int(cols) if cols.isdigit() else 30
        
        speed = input("🏃 Choose speed (1=slow, 2=normal, 3=fast, 4=instant): ").strip()
        speed_map = {'1': 0.1, '2': 0.03, '3': 0.01, '4': 0}
        delay = speed_map.get(speed, 0.03)
        
        detail = input("🎯 High detail mode? (y/n, default n): ").strip().lower()
        more_levels = detail == 'y'
        
        print(f"\\n🚀 Converting with {cols} columns, {'high' if more_levels else 'normal'} detail...")
        print("💡 Tip: Watch each character appear in real-time!")
        
        # Start the real-time conversion
        result = converter.convert_image_to_ascii_realtime(
            image,
            cols=cols,
            moreLevels=more_levels,
            progress_callback=demo_callback,
            delay=delay
        )
        
        if result:
            # Save result
            output_file = f"{os.path.splitext(image_file)[0]}_demo_ascii.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(result)
            print(f"\\n💾 Saved to: {output_file}")
            
        print("\\n🎊 Demo complete! Try the GUI with: python ascii_interface.py")
        
    except KeyboardInterrupt:
        print("\\n\\n⏹️  Demo stopped by user")
    except Exception as e:
        print(f"\\n❌ Error: {e}")

if __name__ == "__main__":
    main()