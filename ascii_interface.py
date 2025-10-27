#!/usr/bin/env python3
"""
ASCII Art Converter Interface
A user-friendly interface for the MOVtoASCII program
Supports both GUI and command-line interfaces
"""

import sys
import os
import argparse
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, scrolledtext
from PIL import Image, ImageFont, ImageDraw, ImageTk
import cv2
import numpy as np

# Import the original functions from ASCII.py
from ASCII import covertImageToAscii, ASCIItoIMAGE, getAverageL
import time


class ASCIIConverter:
    """Wrapper class for ASCII conversion functionality"""
    
    def __init__(self):
        self.supported_image_formats = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff')
        self.supported_video_formats = ('.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv')
        self.conversion_cancelled = False
        
        # Pre-compile lookup tables for turbo mode
        from ASCII import gscale1, gscale2
        self.turbo_lookup_70 = np.array(list(gscale1))
        self.turbo_lookup_10 = np.array(list(gscale2))
    
    def turbo_convert(self, image, cols, more_levels=False):
        """Ultra-fast turbo conversion using vectorized operations"""
        start_time = time.time()
        
        # Ensure grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Calculate target dimensions
        W, H = image.size
        rows = max(1, int(H * cols / W / 0.43))
        
        # Super-fast resize using PIL's optimized LANCZOS
        resized = image.resize((cols, rows), Image.LANCZOS)
        
        # Convert to numpy for vectorized processing
        img_data = np.asarray(resized, dtype=np.uint8)
        
        # Lightning-fast character mapping
        if more_levels:
            indices = np.clip(img_data * 69 // 255, 0, 69)
            ascii_chars = self.turbo_lookup_70[indices]
        else:
            indices = np.clip(img_data * 9 // 255, 0, 9)
            ascii_chars = self.turbo_lookup_10[indices]
        
        # Fast string assembly
        result = '\n'.join([''.join(row) for row in ascii_chars])
        
        duration = time.time() - start_time
        print(f"🚀 Turbo conversion: {duration:.4f}s, {len(result)/duration/1000:.0f}K chars/sec")
        
        return result
    
    def cancel_conversion(self):
        """Cancel ongoing conversion"""
        self.conversion_cancelled = True
    
    def convert_image_to_ascii_realtime(self, im, cols, moreLevels, progress_callback=None, delay=0.01):
        """
        Real-time version of covertImageToAscii that calls back for each character
        Based on the original function from ASCII.py but with progress callbacks
        """
        from ASCII import gscale1, gscale2
        
        self.conversion_cancelled = False
        
        # open image and convert to grayscale
        image = im.convert('L')

        # store dimensions
        W, H = image.size[0], image.size[1]
        if progress_callback:
            progress_callback("start", f"input image dims: {W} x {H}")

        # compute width of tile
        w = W/cols

        # compute tile height based on aspect ratio and scale
        h = w/0.43

        # compute number of rows
        rows = int(H/h)
        
        if progress_callback:
            progress_callback("info", f"cols: {cols}, rows: {rows}")
            progress_callback("info", f"tile dims: {int(w)} x {int(h)}")

        # check if image size is too small
        if cols > W or rows > H:
            if progress_callback:
                progress_callback("error", "Image too small for specified cols!")
            return None

        # ascii image is a list of character strings
        aimg = ""
        total_chars = rows * cols
        char_count = 0
        
        # generate list of dimensions
        for j in range(rows):
            if self.conversion_cancelled:
                if progress_callback:
                    progress_callback("cancelled", "Conversion cancelled by user")
                return None
                
            y1 = int(j*h)
            y2 = int((j+1)*h)

            # correct last tile
            if j == rows-1:
                y2 = H

            row_text = ""
            for i in range(cols):
                if self.conversion_cancelled:
                    if progress_callback:
                        progress_callback("cancelled", "Conversion cancelled by user")
                    return None

                # crop image to tile
                x1 = int(i*w)
                x2 = int((i+1)*w)

                # correct last tile
                if i == cols-1:
                    x2 = W

                # crop image to extract tile
                img = image.crop((x1, y1, x2, y2))

                # get average luminance using original function
                avg = int(getAverageL(img))

                # look up ascii char using original logic
                if moreLevels:
                    gsval = gscale1[int((avg*69)/255)]
                else:
                    gsval = gscale2[int((avg*9)/255)]

                # append ascii char to string
                row_text += gsval
                char_count += 1
                
                # Call progress callback for each character
                if progress_callback:
                    progress_callback("char", {
                        'char': gsval,
                        'position': (j, i),
                        'row_text': row_text,
                        'full_text': aimg + row_text,
                        'progress': char_count / total_chars,
                        'char_count': char_count,
                        'total_chars': total_chars
                    })
                
                # Add delay for visualization
                if delay > 0:
                    time.sleep(delay)
            
            aimg += row_text + '\n'
            
            # Call progress callback for each completed row
            if progress_callback:
                progress_callback("row", {
                    'row_number': j,
                    'total_rows': rows,
                    'full_text': aimg,
                    'progress': char_count / total_chars
                })
        
        if progress_callback:
            progress_callback("complete", aimg)
        
        return aimg
    
    def is_image_file(self, filepath):
        """Check if file is a supported image format"""
        return filepath.lower().endswith(self.supported_image_formats)
    
    def is_video_file(self, filepath):
        """Check if file is a supported video format"""
        return filepath.lower().endswith(self.supported_video_formats)
    
    def convert_image_to_ascii(self, image_path, cols=80, more_levels=False, output_file=None):
        """Convert a single image to ASCII"""
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image file not found: {image_path}")
            
            # Load image
            image = Image.open(image_path)
            print(f"Loading image: {image_path}")
            
            # Convert image to ASCII text using original function
            aimg = covertImageToAscii(image, cols, more_levels)
            
            # Save to file if requested
            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(aimg)
                print(f"ASCII art saved to: {output_file}")
            
            return aimg, image
            
        except Exception as e:
            print(f"Error converting image: {e}")
            raise e
    
    def create_ascii_image(self, ascii_text, original_image, output_file=None):
        """Convert ASCII text back to image format using original ASCIItoIMAGE function"""
        try:
            # Use the original ASCIItoIMAGE function from ASCII.py
            ascii_img = ASCIItoIMAGE(ascii_text, original_image)
            
            if output_file:
                ascii_img.save(output_file)
                print(f"ASCII image saved to: {output_file}")
            
            return ascii_img
            
        except Exception as e:
            print(f"Error creating ASCII image: {e}")
            raise e
    
    def convert_video_to_ascii(self, video_path, cols=80, more_levels=False, output_dir=None, frame_limit=None):
        """Convert video frames to ASCII"""
        try:
            if not os.path.exists(video_path):
                raise FileNotFoundError(f"Video file not found: {video_path}")
            
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise ValueError(f"Could not open video file: {video_path}")
            
            frame_count = 0
            ascii_frames = []
            
            print(f"Processing video: {video_path}")
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Limit frames if specified
                if frame_limit and frame_count >= frame_limit:
                    break
                
                # Convert OpenCV frame to PIL Image
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(rgb_frame)
                
                # Convert to ASCII
                ascii_text = covertImageToAscii(pil_image, cols, more_levels)
                ascii_frames.append(ascii_text)
                
                # Save frame if output directory specified
                if output_dir:
                    os.makedirs(output_dir, exist_ok=True)
                    frame_file = os.path.join(output_dir, f"frame_{frame_count:06d}.txt")
                    with open(frame_file, 'w', encoding='utf-8') as f:
                        f.write(ascii_text)
                
                frame_count += 1
                if frame_count % 10 == 0:
                    print(f"Processed {frame_count} frames...")
            
            cap.release()
            print(f"Video conversion complete. Processed {frame_count} frames.")
            
            return ascii_frames
            
        except Exception as e:
            print(f"Error converting video: {e}")
            raise e


class ASCIIConverterGUI:
    """GUI interface for ASCII conversion"""
    
    def __init__(self, root):
        self.root = root
        self.converter = ASCIIConverter()
        self.current_ascii = None
        self.current_image = None
        self.is_processing = False
        self.processing_paused = False
        self.realtime_enabled = True
        self.animation_speed = 0.01  # seconds delay between characters
        self.setup_ui()
    
    def setup_ui(self):
        self.root.title("ASCII Art Converter")
        self.root.geometry("900x700")
        
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # File selection section
        file_section = ttk.LabelFrame(main_frame, text="File Selection", padding=10)
        file_section.pack(fill=tk.X, pady=(0, 10))
        
        file_frame = ttk.Frame(file_section)
        file_frame.pack(fill=tk.X)
        
        ttk.Label(file_frame, text="Input File:").pack(side=tk.LEFT)
        
        self.file_var = tk.StringVar()
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_var, width=60)
        self.file_entry.pack(side=tk.LEFT, padx=(10, 5), fill=tk.X, expand=True)
        
        ttk.Button(file_frame, text="Browse", command=self.browse_file).pack(side=tk.RIGHT)
        
        # Parameters section
        params_section = ttk.LabelFrame(main_frame, text="Conversion Parameters", padding=10)
        params_section.pack(fill=tk.X, pady=(0, 10))
        
        params_frame = ttk.Frame(params_section)
        params_frame.pack(fill=tk.X)
        
        # Columns setting
        col_frame = ttk.Frame(params_frame)
        col_frame.pack(side=tk.LEFT, padx=(0, 20))
        ttk.Label(col_frame, text="Width (columns):").pack()
        self.cols_var = tk.IntVar(value=80)
        cols_spinbox = ttk.Spinbox(col_frame, from_=10, to=300, textvariable=self.cols_var, width=10)
        cols_spinbox.pack()
        
        # Detail level
        detail_frame = ttk.Frame(params_frame)
        detail_frame.pack(side=tk.LEFT, padx=(0, 20))
        self.detail_var = tk.BooleanVar()
        ttk.Checkbutton(detail_frame, text="High Detail\\n(70 gray levels)", 
                       variable=self.detail_var).pack()
        
        # Real-time animation controls
        realtime_frame = ttk.Frame(params_frame)
        realtime_frame.pack(side=tk.LEFT)
        self.realtime_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(realtime_frame, text="Real-time\\nAnimation", 
                       variable=self.realtime_var).pack()
        
        # Animation speed
        speed_frame = ttk.Frame(params_frame)
        speed_frame.pack(side=tk.LEFT, padx=(20, 0))
        ttk.Label(speed_frame, text="Speed:").pack()
        self.speed_var = tk.StringVar(value="Normal")
        speed_combo = ttk.Combobox(speed_frame, textvariable=self.speed_var, 
                                  values=["Slow", "Normal", "Fast", "Instant"], 
                                  width=8, state="readonly")
        speed_combo.pack()
        speed_combo.bind('<<ComboboxSelected>>', self.on_speed_change)
        
        # Output options section
        output_section = ttk.LabelFrame(main_frame, text="Output Options", padding=10)
        output_section.pack(fill=tk.X, pady=(0, 10))
        
        output_frame = ttk.Frame(output_section)
        output_frame.pack(fill=tk.X)
        
        self.save_text_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(output_frame, text="Save as text file", 
                       variable=self.save_text_var).pack(side=tk.LEFT, padx=(0, 20))
        
        self.save_image_var = tk.BooleanVar()
        ttk.Checkbutton(output_frame, text="Save as image file", 
                       variable=self.save_image_var).pack(side=tk.LEFT)
        
        # Control buttons
        control_section = ttk.Frame(main_frame)
        control_section.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(control_section, text="Convert Image", 
                  command=self.convert_image).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(control_section, text="Convert Video", 
                  command=self.convert_video).pack(side=tk.LEFT, padx=(0, 10))
        
        # Real-time control buttons
        self.pause_button = ttk.Button(control_section, text="Pause", 
                                      command=self.toggle_pause, state="disabled")
        self.pause_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.cancel_button = ttk.Button(control_section, text="Cancel", 
                                       command=self.cancel_conversion, state="disabled")
        self.cancel_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(control_section, text="Clear Preview", 
                  command=self.clear_preview).pack(side=tk.LEFT)
        
        # Progress bar and info
        progress_frame = ttk.Frame(control_section)
        progress_frame.pack(side=tk.RIGHT)
        
        self.progress_var = tk.StringVar(value="Ready")
        ttk.Label(progress_frame, textvariable=self.progress_var).pack()
        
        self.progress_bar = ttk.Progressbar(progress_frame, length=200, mode='determinate')
        self.progress_bar.pack(pady=(2, 0))
        
        # Preview section
        preview_section = ttk.LabelFrame(main_frame, text="ASCII Preview", padding=10)
        preview_section.pack(fill=tk.BOTH, expand=True)
        
        # Create text widget with scrollbars
        text_frame = ttk.Frame(preview_section)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        self.preview_text = scrolledtext.ScrolledText(
            text_frame, 
            font=("Courier New", 6), 
            wrap=tk.NONE,
            bg="black",
            fg="white"
        )
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        self.status_var = tk.StringVar(value="Ready to convert files")
        ttk.Label(status_frame, textvariable=self.status_var).pack(side=tk.LEFT)
    
    def browse_file(self):
        """Open file dialog to select input file"""
        filetypes = [
            ("All supported", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.mp4;*.avi;*.mov;*.mkv"),
            ("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.tiff"),
            ("Video files", "*.mp4;*.avi;*.mov;*.mkv;*.wmv;*.flv"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select image or video file",
            filetypes=filetypes
        )
        
        if filename:
            self.file_var.set(filename)
            self.status_var.set(f"Selected: {os.path.basename(filename)}")
    
    def on_speed_change(self, event=None):
        """Update animation speed based on selection"""
        speed_map = {
            "Slow": 0.05,
            "Normal": 0.01,
            "Fast": 0.005,
            "Instant": 0
        }
        self.animation_speed = speed_map.get(self.speed_var.get(), 0.01)
    
    def toggle_pause(self):
        """Toggle pause/resume for real-time processing"""
        self.processing_paused = not self.processing_paused
        if self.processing_paused:
            self.pause_button.config(text="Resume")
            self.progress_var.set("Paused")
        else:
            self.pause_button.config(text="Pause")
            self.progress_var.set("Processing...")
    
    def cancel_conversion(self):
        """Cancel the current conversion"""
        if self.is_processing:
            self.converter.cancel_conversion()
            self.is_processing = False
            self.pause_button.config(state="disabled")
            self.cancel_button.config(state="disabled")
            self.progress_var.set("Cancelled")
            self.progress_bar['value'] = 0
    
    def realtime_progress_callback(self, event_type, data):
        """Callback for real-time ASCII conversion progress"""
        if event_type == "start":
            self.progress_bar['value'] = 0
            self.progress_var.set("Starting conversion...")
            self.preview_text.delete(1.0, tk.END)
            
        elif event_type == "info":
            self.progress_var.set(data)
            
        elif event_type == "char":
            # Wait if paused
            while self.processing_paused and not self.converter.conversion_cancelled:
                time.sleep(0.1)
            
            # Update progress bar
            self.progress_bar['value'] = data['progress'] * 100
            
            # Update preview with current text
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, data['full_text'])
            
            # Scroll to bottom to show latest content
            self.preview_text.see(tk.END)
            
            # Update status
            self.progress_var.set(f"Processing... {data['char_count']}/{data['total_chars']} chars")
            
        elif event_type == "row":
            # Update after each row is completed
            self.progress_bar['value'] = data['progress'] * 100
            self.progress_var.set(f"Row {data['row_number']+1}/{data['total_rows']}")
            
        elif event_type == "complete":
            self.progress_bar['value'] = 100
            self.progress_var.set("Conversion complete!")
            self.is_processing = False
            self.pause_button.config(state="disabled")
            self.cancel_button.config(state="disabled")
            
        elif event_type == "cancelled":
            self.progress_var.set("Cancelled")
            self.is_processing = False
            self.pause_button.config(state="disabled")
            self.cancel_button.config(state="disabled")
            
        elif event_type == "error":
            self.progress_var.set(f"Error: {data}")
            self.is_processing = False
            self.pause_button.config(state="disabled")
            self.cancel_button.config(state="disabled")
        
        # Force GUI update
        self.root.update()

    def convert_image(self):
        """Convert image to ASCII art with real-time visualization"""
        if not self.file_var.get():
            messagebox.showerror("Error", "Please select a file first!")
            return
        
        if not self.converter.is_image_file(self.file_var.get()):
            messagebox.showerror("Error", "Please select an image file!")
            return
        
        if self.is_processing:
            messagebox.showwarning("Warning", "Conversion already in progress!")
            return
        
        def convert_thread():
            try:
                self.is_processing = True
                self.processing_paused = False
                self.pause_button.config(state="normal", text="Pause")
                self.cancel_button.config(state="normal")
                
                # Load image
                image = Image.open(self.file_var.get())
                
                # Determine output files
                base_name = os.path.splitext(self.file_var.get())[0]
                text_file = base_name + "_ascii.txt" if self.save_text_var.get() else None
                
                # Choose conversion method based on real-time setting
                if self.realtime_var.get():
                    # Real-time conversion with animation
                    ascii_text = self.converter.convert_image_to_ascii_realtime(
                        image,
                        self.cols_var.get(),
                        self.detail_var.get(),
                        progress_callback=self.realtime_progress_callback,
                        delay=self.animation_speed
                    )
                else:
                    # Instant conversion using original function
                    self.root.after(0, lambda: self.progress_var.set("Converting (instant mode)..."))
                    ascii_text = covertImageToAscii(image, self.cols_var.get(), self.detail_var.get())
                    self.root.after(0, lambda: self.update_preview(ascii_text))
                    self.root.after(0, lambda: self.progress_var.set("Conversion complete!"))
                
                if ascii_text and not self.converter.conversion_cancelled:
                    # Store for later use
                    self.current_ascii = ascii_text
                    self.current_image = image
                    
                    # Save to file if requested
                    if text_file:
                        with open(text_file, 'w', encoding='utf-8') as f:
                            f.write(ascii_text)
                        print(f"ASCII art saved to: {text_file}")
                    
                    # Save as image if requested
                    if self.save_image_var.get():
                        image_file = base_name + "_ascii.png"
                        ascii_img = self.converter.create_ascii_image(ascii_text, image, image_file)
                    
                    if not self.realtime_var.get():
                        self.root.after(0, lambda: self.status_var.set("Image converted successfully"))
                
                if not self.realtime_var.get():
                    self.is_processing = False
                    self.pause_button.config(state="disabled")
                    self.cancel_button.config(state="disabled")
                
            except Exception as e:
                error_msg = f"Conversion failed: {str(e)}"
                self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
                self.root.after(0, lambda: self.progress_var.set("Error"))
                self.is_processing = False
                self.pause_button.config(state="disabled")
                self.cancel_button.config(state="disabled")
        
        # Run conversion in separate thread
        threading.Thread(target=convert_thread, daemon=True).start()
    
    def convert_video(self):
        """Convert video to ASCII frames"""
        if not self.file_var.get():
            messagebox.showerror("Error", "Please select a video file first!")
            return
        
        if not self.converter.is_video_file(self.file_var.get()):
            messagebox.showerror("Error", "Please select a video file!")
            return
        
        # Ask for output directory
        output_dir = filedialog.askdirectory(title="Select output directory for ASCII frames")
        if not output_dir:
            return
        
        # Ask for frame limit
        frame_limit = tk.simpledialog.askinteger(
            "Frame Limit", 
            "Maximum frames to process (0 for all):", 
            minvalue=0, 
            maxvalue=10000,
            initialvalue=100
        )
        if frame_limit == 0:
            frame_limit = None
        
        def convert_thread():
            try:
                self.root.after(0, lambda: self.progress_var.set("Processing video..."))
                
                frames = self.converter.convert_video_to_ascii(
                    self.file_var.get(),
                    self.cols_var.get(),
                    self.detail_var.get(),
                    output_dir,
                    frame_limit
                )
                
                if frames:
                    # Show first frame in preview
                    self.root.after(0, lambda: self.update_preview(frames[0]))
                    
                    success_msg = f"Converted {len(frames)} frames to {output_dir}"
                    self.root.after(0, lambda: messagebox.showinfo("Success", success_msg))
                    self.root.after(0, lambda: self.progress_var.set("Video converted!"))
                    self.root.after(0, lambda: self.status_var.set(f"Processed {len(frames)} frames"))
                
            except Exception as e:
                error_msg = f"Video conversion failed: {str(e)}"
                self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
                self.root.after(0, lambda: self.progress_var.set("Error"))
        
        # Run conversion in separate thread
        threading.Thread(target=convert_thread, daemon=True).start()
    
    def update_preview(self, ascii_text):
        """Update the preview text widget"""
        self.preview_text.delete(1.0, tk.END)
        
        # Show first 100 lines to avoid UI lag
        lines = ascii_text.split('\\n')
        if len(lines) > 100:
            preview_lines = lines[:100]
            preview_text = '\\n'.join(preview_lines) + '\\n\\n... (preview truncated, full text saved to file)'
        else:
            preview_text = ascii_text
        
        self.preview_text.insert(1.0, preview_text)
    
    def clear_preview(self):
        """Clear the preview area"""
        self.preview_text.delete(1.0, tk.END)
        self.current_ascii = None
        self.current_image = None
        self.progress_var.set("Ready")
        self.status_var.set("Preview cleared")


def main_cli():
    """Command line interface"""
    parser = argparse.ArgumentParser(
        description="Convert images and videos to ASCII art",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s image.jpg                          # Convert with default settings
  %(prog)s image.jpg -c 120 -l               # High detail, 120 columns wide
  %(prog)s video.mp4 -v -d output_frames/    # Convert video to frames
  %(prog)s image.png -o my_ascii.txt -i      # Custom output, save as image too
        """
    )
    
    parser.add_argument('input', help='Input image or video file')
    parser.add_argument('-c', '--cols', type=int, default=80,
                      help='Number of columns (width) for ASCII output (default: 80)')
    parser.add_argument('-l', '--levels', action='store_true',
                      help='Use high detail mode (70 gray levels instead of 10)')
    parser.add_argument('-o', '--output', 
                      help='Output text file (default: input_ascii.txt)')
    parser.add_argument('-i', '--image', action='store_true',
                      help='Also save ASCII as image file')
    parser.add_argument('-v', '--video', action='store_true',
                      help='Process input as video file')
    parser.add_argument('-d', '--dir', 
                      help='Output directory for video frames (default: same as input)')
    parser.add_argument('--frames', type=int, 
                      help='Maximum number of frames to process (video only)')
    
    args = parser.parse_args()
    
    # Validate input file
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' not found!")
        return 1
    
    converter = ASCIIConverter()
    
    try:
        if args.video or converter.is_video_file(args.input):
            # Video processing
            output_dir = args.dir or os.path.dirname(args.input) or '.'
            print(f"Converting video to ASCII frames...")
            
            frames = converter.convert_video_to_ascii(
                args.input, 
                args.cols, 
                args.levels, 
                output_dir,
                args.frames
            )
            
            if frames:
                print(f"Successfully converted {len(frames)} frames to {output_dir}")
            
        else:
            # Image processing
            output_file = args.output or os.path.splitext(args.input)[0] + "_ascii.txt"
            
            print(f"Converting image to ASCII...")
            ascii_text, image = converter.convert_image_to_ascii(
                args.input, 
                args.cols, 
                args.levels, 
                output_file
            )
            
            if ascii_text and args.image:
                image_file = os.path.splitext(output_file)[0] + ".png"
                converter.create_ascii_image(ascii_text, image, image_file)
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1


def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        # Command line mode
        sys.exit(main_cli())
    else:
        # GUI mode
        try:
            import tkinter.simpledialog
            root = tk.Tk()
            app = ASCIIConverterGUI(root)
            root.mainloop()
        except ImportError:
            print("GUI not available. Use command line arguments instead.")
            print("Run 'python ascii_interface.py --help' for usage information.")
            sys.exit(1)


if __name__ == "__main__":
    main()