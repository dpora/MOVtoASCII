#!/usr/bin/env python3
"""
Simple Ultra-Fast ASCII Converter
Pure NumPy optimization without external dependencies
"""

import numpy as np
from PIL import Image
import time
from multiprocessing import Pool, cpu_count
from ASCII import gscale1, gscale2

class SimpleSpeedConverter:
    """Simple but extremely fast ASCII converter"""
    
    def __init__(self):
        # Pre-compile lookup tables for instant character mapping
        self.fast_lookup_70 = np.array(list(gscale1))
        self.fast_lookup_10 = np.array(list(gscale2))
        
    def ultra_fast_convert(self, image, cols, more_levels=False):
        """Ultra-fast conversion using pure NumPy vectorization"""
        start_time = time.time()
        
        # Convert to numpy array super fast
        if image.mode != 'L':
            img_array = np.array(image.convert('L'))
        else:
            img_array = np.array(image)
        
        H, W = img_array.shape
        
        # Calculate dimensions
        w = W / cols
        h = w / 0.43
        rows = int(H / h)
        
        print(f"⚡ Fast processing: {W}x{H} -> {cols}x{rows} = {cols*rows} chars")
        
        # Method 1: Direct numpy resize and mapping
        from PIL import Image as PILImage
        resized_img = PILImage.fromarray(img_array).resize((cols, rows), PILImage.LANCZOS)
        resized_array = np.array(resized_img)
        
        # Ultra-fast character mapping
        if more_levels:
            # Map to 0-69 range
            indices = (resized_array * 69 // 255).clip(0, 69)
            char_array = self.fast_lookup_70[indices]
        else:
            # Map to 0-9 range  
            indices = (resized_array * 9 // 255).clip(0, 9)
            char_array = self.fast_lookup_10[indices]
        
        # Join into string super fast
        result = '\n'.join([''.join(row) for row in char_array])
        
        end_time = time.time()
        duration = end_time - start_time
        speed = len(result) / duration / 1000  # K chars/second
        
        print(f"🚀 Completed in {duration:.4f} seconds")
        print(f"💨 Speed: {speed:.0f}K characters/second")
        
        return result
    
    def memory_optimized_convert(self, image, cols, more_levels=False):
        """Memory-optimized version for large images"""
        start_time = time.time()
        
        print(f"🧠 Memory-optimized conversion...")
        
        # Process in smaller chunks to save memory
        if image.mode != 'L':
            image = image.convert('L')
        
        # Use PIL's built-in resize which is highly optimized
        W, H = image.size
        h_ratio = 0.43
        rows = int(H / (W / cols / h_ratio))
        
        # Resize using PIL's optimized algorithms
        resized = image.resize((cols, rows), Image.LANCZOS)
        
        # Convert to numpy for fast processing
        img_data = np.asarray(resized, dtype=np.uint8)
        
        # Vectorized character mapping
        if more_levels:
            indices = np.clip(img_data * 69 // 255, 0, 69)
            ascii_chars = self.fast_lookup_70[indices]
        else:
            indices = np.clip(img_data * 9 // 255, 0, 9)
            ascii_chars = self.fast_lookup_10[indices]
        
        # Fast string joining
        result = '\n'.join([''.join(row) for row in ascii_chars])
        
        duration = time.time() - start_time
        print(f"🚀 Memory-optimized completed in {duration:.4f} seconds")
        print(f"💨 Speed: {len(result)/duration/1000:.0f}K chars/second")
        
        return result
    
    def instant_convert(self, image, cols, more_levels=False):
        """Absolutely fastest method - trade quality for extreme speed"""
        start_time = time.time()
        
        print(f"⚡ INSTANT mode - maximum speed!")
        
        # Super aggressive downsampling
        if image.mode != 'L':
            image = image.convert('L')
        
        # Calculate target size
        W, H = image.size
        rows = max(1, int(H * cols / W / 0.43))
        
        # Use NEAREST neighbor for fastest resize (no interpolation)
        tiny = image.resize((cols, rows), Image.NEAREST)
        
        # Direct numpy conversion
        data = np.asarray(tiny)
        
        # Lightning-fast lookup
        if more_levels:
            chars = self.fast_lookup_70[(data >> 2)]  # Divide by 4 for speed
        else:
            chars = self.fast_lookup_10[(data >> 5)]  # Divide by 32 for speed
        
        # Super-fast join
        result = '\n'.join(''.join(row) for row in chars)
        
        duration = time.time() - start_time
        print(f"⚡ INSTANT completed in {duration:.6f} seconds!")
        print(f"🚀 LUDICROUS SPEED: {len(result)/duration/1000:.0f}K chars/second")
        
        return result
    
    def compare_speeds(self, image, cols=60):
        """Compare all speed optimization methods"""
        print("🏁 Speed Comparison Test")
        print("=" * 40)
        
        methods = [
            ("Ultra Fast", self.ultra_fast_convert),
            ("Memory Optimized", self.memory_optimized_convert), 
            ("INSTANT MODE", self.instant_convert)
        ]
        
        results = {}
        
        for name, method in methods:
            print(f"\n🚀 Testing: {name}")
            print("-" * 20)
            
            start = time.time()
            result = method(image, cols, more_levels=False)
            duration = time.time() - start
            
            speed = len(result) / duration / 1000
            results[name] = {'time': duration, 'speed': speed, 'chars': len(result)}
            
            # Show a preview
            lines = result.split('\n')[:3]
            for line in lines:
                print(line[:40] + ('...' if len(line) > 40 else ''))
        
        # Summary
        print(f"\n🏆 SPEED COMPARISON RESULTS:")
        print("=" * 50)
        print(f"{'Method':<20} {'Time':<12} {'Speed':<20} {'Characters'}")
        print("-" * 50)
        
        sorted_results = sorted(results.items(), key=lambda x: x[1]['speed'], reverse=True)
        
        for name, data in sorted_results:
            print(f"{name:<20} {data['time']:.6f}s   {data['speed']:.0f}K chars/sec   {data['chars']:,}")
        
        return results


def speed_test():
    """Main speed test function"""
    print("⚡ EXTREME SPEED ASCII CONVERTER TEST")
    print("=" * 45)
    
    converter = SimpleSpeedConverter()
    
    try:
        image = Image.open('Bongos.png')
        print(f"📸 Image loaded: {image.size[0]}x{image.size[1]}")
        
        # Run speed comparison
        results = converter.compare_speeds(image, cols=80)
        
        # Save fastest result
        print(f"\n💾 Generating final result with INSTANT mode...")
        final_result = converter.instant_convert(image, cols=50, more_levels=False)
        
        with open('lightning_fast_ascii.txt', 'w') as f:
            f.write(final_result)
        print(f"💾 Saved to: lightning_fast_ascii.txt")
        
        # Tips for maximum speed
        print(f"\n💡 SPEED OPTIMIZATION TIPS:")
        print("• Use smaller column counts (20-60) for faster processing")
        print("• INSTANT mode sacrifices some quality for maximum speed")
        print("• Memory-optimized mode is best for very large images")
        print("• Ultra-fast mode gives best quality/speed balance")
        
    except FileNotFoundError:
        print("❌ Please ensure Bongos.png exists in the current directory")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    speed_test()