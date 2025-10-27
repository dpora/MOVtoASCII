#!/usr/bin/env python3
"""
Test script for real-time ASCII conversion
"""

from ascii_interface import ASCIIConverter
from PIL import Image
import time

def test_callback(event_type, data):
    """Test callback function to see real-time progress"""
    if event_type == "start":
        print(f"🚀 Starting: {data}")
    elif event_type == "info":
        print(f"ℹ️  Info: {data}")
    elif event_type == "char":
        if data['char_count'] % 10 == 0:  # Print every 10th character
            print(f"📝 Progress: {data['char_count']}/{data['total_chars']} ({data['progress']:.1%}) - Char: '{data['char']}'")
    elif event_type == "row":
        print(f"📏 Row {data['row_number']+1}/{data['total_rows']} complete ({data['progress']:.1%})")
    elif event_type == "complete":
        print(f"✅ Complete! Final result (first 100 chars):")
        print(repr(data[:100]))
    elif event_type == "error":
        print(f"❌ Error: {data}")

def main():
    print("Testing real-time ASCII conversion...")
    
    converter = ASCIIConverter()
    
    # Test with existing image
    try:
        image = Image.open('Bongos.png')
        print(f"Loaded image: {image.size}")
        
        # Test with small size first
        print("\\n=== Testing with 20 columns (small) ===")
        result = converter.convert_image_to_ascii_realtime(
            image, 
            cols=20, 
            moreLevels=False, 
            progress_callback=test_callback,
            delay=0.05  # 50ms delay for visibility
        )
        
        if result:
            print(f"\\n🎉 Success! Generated {len(result)} characters of ASCII art")
            print("First few lines:")
            print(result.split('\\n')[:5])
        else:
            print("❌ No result returned")
            
    except FileNotFoundError:
        print("❌ Bongos.png not found in current directory")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()