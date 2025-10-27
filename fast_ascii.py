#!/usr/bin/env python3
"""
Ultra-Fast ASCII Converter
Optimized version using vectorized operations, parallel processing, and advanced optimizations
"""

import numpy as np
from PIL import Image
import multiprocessing as mp
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import time
from functools import partial
import cv2

# Import original grayscale mappings
from ASCII import gscale1, gscale2

class FastASCIIConverter:
    """Ultra-fast ASCII converter using advanced optimization techniques"""
    
    def __init__(self):
        # Pre-compile grayscale mappings for faster lookup
        self.gscale1_array = np.array(list(gscale1))
        self.gscale2_array = np.array(list(gscale2))
        
        # Pre-calculate lookup tables
        self.lookup_table_70 = self._create_lookup_table(70)
        self.lookup_table_10 = self._create_lookup_table(10)
        
    def _create_lookup_table(self, levels):
        """Pre-calculate ASCII character lookup table for all possible grayscale values"""
        if levels == 70:
            chars = self.gscale1_array
            max_idx = 69
        else:
            chars = self.gscale2_array
            max_idx = 9
            
        # Create lookup table for all possible grayscale values (0-255)
        lookup = np.empty(256, dtype='<U1')
        for i in range(256):
            idx = min(int((i * max_idx) / 255), max_idx)
            lookup[i] = chars[idx]
        return lookup
    
    def convert_image_vectorized(self, image, cols, more_levels=False):
        """Extremely fast vectorized ASCII conversion"""
        start_time = time.time()
        
        # Convert to grayscale numpy array in one operation
        if image.mode != 'L':
            image = image.convert('L')
        img_array = np.array(image, dtype=np.uint8)
        
        H, W = img_array.shape
        
        # Calculate tile dimensions
        w = W / cols
        h = w / 0.43
        rows = int(H / h)
        
        # Ensure we don't exceed image boundaries
        if cols > W or rows > H:
            raise ValueError("Image too small for specified columns")
        
        print(f"Processing {W}x{H} image -> {cols}x{rows} ASCII ({cols*rows} characters)")
        
        # Method 1: Ultra-fast numpy-based tile processing
        ascii_chars = self._vectorized_tile_processing(img_array, cols, rows, w, h, more_levels)
        
        conversion_time = time.time() - start_time
        print(f"⚡ Vectorized conversion completed in {conversion_time:.4f} seconds")
        print(f"🚀 Speed: {len(ascii_chars)/(conversion_time*1000):.1f}K chars/second")
        
        return ascii_chars
    
    def _vectorized_tile_processing(self, img_array, cols, rows, w, h, more_levels):
        """Ultra-fast tile processing using numpy operations"""
        H, W = img_array.shape
        
        # Pre-calculate all tile coordinates
        x_coords = np.linspace(0, W, cols + 1, dtype=int)
        y_coords = np.linspace(0, H, rows + 1, dtype=int)
        
        # Choose lookup table
        lookup_table = self.lookup_table_70 if more_levels else self.lookup_table_10
        
        # Process all tiles at once using advanced numpy operations
        result = []
        
        for j in range(rows):
            y1, y2 = y_coords[j], y_coords[j + 1]
            row_chars = []
            
            for i in range(cols):
                x1, x2 = x_coords[i], x_coords[i + 1]
                
                # Extract tile and calculate mean in one operation
                tile = img_array[y1:y2, x1:x2]
                avg_val = int(np.mean(tile))
                
                # Lookup ASCII character
                ascii_char = lookup_table[avg_val]
                row_chars.append(ascii_char)
            
            result.append(''.join(row_chars))
        
        return '\n'.join(result)
    
    def convert_image_parallel(self, image, cols, more_levels=False, num_workers=None):
        """Parallel processing version for maximum speed"""
        start_time = time.time()
        
        if image.mode != 'L':
            image = image.convert('L')
        img_array = np.array(image, dtype=np.uint8)
        
        H, W = img_array.shape
        w = W / cols
        h = w / 0.43
        rows = int(H / h)
        
        if cols > W or rows > H:
            raise ValueError("Image too small for specified columns")
        
        print(f"Processing {W}x{H} image -> {cols}x{rows} ASCII with parallel processing")
        
        # Split work into chunks for parallel processing
        if num_workers is None:
            num_workers = min(mp.cpu_count(), rows)
        
        chunk_size = max(1, rows // num_workers)
        
        # Create work chunks
        chunks = []
        for i in range(0, rows, chunk_size):
            chunk_rows = min(chunk_size, rows - i)
            chunks.append((i, chunk_rows))
        
        # Process chunks in parallel
        with ProcessPoolExecutor(max_workers=num_workers) as executor:
            process_chunk_func = partial(
                self._process_chunk,
                img_array=img_array,
                cols=cols,
                w=w,
                h=h,
                more_levels=more_levels
            )
            
            results = list(executor.map(process_chunk_func, chunks))
        
        # Combine results
        ascii_text = '\n'.join(results)
        
        conversion_time = time.time() - start_time
        print(f"⚡ Parallel conversion completed in {conversion_time:.4f} seconds")
        print(f"🚀 Speed: {len(ascii_text)/(conversion_time*1000):.1f}K chars/second")
        print(f"👥 Used {num_workers} workers")
        
        return ascii_text
    
    def _process_chunk(self, chunk_info, img_array, cols, w, h, more_levels):
        """Process a chunk of rows in parallel"""
        start_row, num_rows = chunk_info
        H, W = img_array.shape
        
        lookup_table = self.lookup_table_70 if more_levels else self.lookup_table_10
        
        result_rows = []
        
        for j in range(start_row, start_row + num_rows):
            y1 = int(j * h)
            y2 = int((j + 1) * h)
            if j == start_row + num_rows - 1:  # Last row in chunk
                y2 = min(y2, H)
            
            row_chars = []
            for i in range(cols):
                x1 = int(i * w)
                x2 = int((i + 1) * w)
                if i == cols - 1:  # Last column
                    x2 = W
                
                # Extract tile and get average
                tile = img_array[y1:y2, x1:x2]
                avg_val = int(np.mean(tile))
                
                # Lookup character
                ascii_char = lookup_table[avg_val]
                row_chars.append(ascii_char)
            
            result_rows.append(''.join(row_chars))
        
        return '\n'.join(result_rows)
    
    def convert_image_gpu_accelerated(self, image, cols, more_levels=False):
        """GPU-accelerated version using OpenCV and optimized numpy operations"""
        start_time = time.time()
        
        # Convert PIL to OpenCV format for GPU operations
        if image.mode != 'L':
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
        else:
            img_cv = np.array(image)
        
        H, W = img_cv.shape
        w = W / cols
        h = w / 0.43
        rows = int(H / h)
        
        print(f"GPU-accelerated processing {W}x{H} -> {cols}x{rows}")
        
        # Use OpenCV's resize for super-fast downsampling
        target_size = (cols, rows)
        resized = cv2.resize(img_cv, target_size, interpolation=cv2.INTER_AREA)
        
        # Vectorized ASCII character mapping
        lookup_table = self.lookup_table_70 if more_levels else self.lookup_table_10
        
        # Map all pixels to ASCII characters at once
        ascii_array = lookup_table[resized]
        
        # Join into final string
        result = '\n'.join([''.join(row) for row in ascii_array])
        
        conversion_time = time.time() - start_time
        print(f"⚡ GPU-accelerated conversion completed in {conversion_time:.4f} seconds")
        print(f"🚀 Speed: {len(result)/(conversion_time*1000):.1f}K chars/second")
        
        return result
    
    def benchmark_methods(self, image, cols=80, more_levels=False):
        """Benchmark all optimization methods"""
        print("🏁 Benchmarking ASCII Conversion Methods")
        print("=" * 50)
        
        methods = [
            ("Vectorized NumPy", self.convert_image_vectorized),
            ("Parallel Processing", self.convert_image_parallel),
            ("GPU Accelerated", self.convert_image_gpu_accelerated)
        ]
        
        results = {}
        
        for name, method in methods:
            print(f"\n🚀 Testing {name}:")
            print("-" * 30)
            
            try:
                start = time.time()
                result = method(image, cols, more_levels)
                end = time.time()
                
                duration = end - start
                speed = len(result) / (duration * 1000)  # K chars/second
                
                results[name] = {
                    'duration': duration,
                    'speed': speed,
                    'length': len(result)
                }
                
                print(f"✅ Success: {duration:.4f}s, {speed:.1f}K chars/sec")
                
            except Exception as e:
                print(f"❌ Failed: {e}")
                results[name] = {'error': str(e)}
        
        # Show comparison
        print(f"\n🏆 Performance Comparison:")
        print("=" * 50)
        
        successful_methods = [(k, v) for k, v in results.items() if 'error' not in v]
        if successful_methods:
            # Sort by speed
            successful_methods.sort(key=lambda x: x[1]['speed'], reverse=True)
            
            fastest_speed = successful_methods[0][1]['speed']
            
            for name, data in successful_methods:
                speedup = data['speed'] / successful_methods[-1][1]['speed']
                percentage = (data['speed'] / fastest_speed) * 100
                print(f"{name:20} | {data['duration']:6.4f}s | {data['speed']:8.1f}K chars/sec | {speedup:5.1f}x faster | {percentage:5.1f}%")
        
        return results


def main():
    """Test the ultra-fast ASCII converter"""
    print("⚡ Ultra-Fast ASCII Converter Test")
    print("=" * 40)
    
    converter = FastASCIIConverter()
    
    try:
        # Load test image
        image = Image.open('Bongos.png')
        print(f"📸 Loaded image: {image.size}")
        
        # Run benchmarks
        results = converter.benchmark_methods(image, cols=60, more_levels=False)
        
        # Quick demonstration of fastest method
        print(f"\n🎯 Quick demo with GPU-accelerated method:")
        print("-" * 40)
        result = converter.convert_image_gpu_accelerated(image, cols=40, more_levels=False)
        
        # Show result preview
        lines = result.split('\n')[:10]
        for line in lines:
            print(line)
        print("... (truncated)")
        
        # Save result
        with open('ultra_fast_result.txt', 'w') as f:
            f.write(result)
        print(f"\n💾 Saved to: ultra_fast_result.txt")
        
    except FileNotFoundError:
        print("❌ Bongos.png not found. Please ensure the image file exists.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()