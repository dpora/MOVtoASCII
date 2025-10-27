# Python code to convert an image to ASCII image.
import sys, random, argparse
import numpy as np
import math
import cv2
import os

from PIL import Image, ImageFont, ImageDraw

# gray scale level values from: 
# https://paulbourke.net/dataformats/asciiart/

# 70 levels of gray
gscale1 = r"$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\|()1{}[]?-_+~<>i!lI;:,\"^`'. "

# 10 levels of gray
gscale2 = '@%#*+=-:. '

def getAverageL(image):

    """
    Given PIL Image, return average value of grayscale value
    """
    # get image as numpy array
    im = np.array(image)

    # get shape
    w,h = im.shape

    # get average
    return np.average(im.reshape(w*h))

def covertImageToAscii(im, cols, moreLevels):
    """
    Given Image and dims (rows, cols) returns an m*n list of Images 
    """
    # declare globals
    global gscale1, gscale2

    # open image and convert to grayscale
    image = im.convert('L')

    # store dimensions
    W, H = image.size[0], image.size[1]
    print("input image dims: %d x %d" % (W, H))

    # compute width of tile
    w = W/cols

    # compute tile height based on aspect ratio and scale
    h = w/0.43

    # compute number of rows
    rows = int(H/h)
    
    print("cols: %d, rows: %d" % (cols, rows))
    print("tile dims: %d x %d" % (w, h))

    # check if image size is too small
    if cols > W or rows > H:
        print("Image too small for specified cols!")
        exit(0)

    # ascii image is a list of character strings
    aimg = ""
    # generate list of dimensions
    for j in range(rows):
        y1 = int(j*h)
        y2 = int((j+1)*h)

        # correct last tile
        if j == rows-1:
            y2 = H

        for i in range(cols):

            # crop image to tile
            x1 = int(i*w)
            x2 = int((i+1)*w)

            # correct last tile
            if i == cols-1:
                x2 = W

            # crop image to extract tile
            img = image.crop((x1, y1, x2, y2))

            # get average luminance
            avg = int(getAverageL(img))

            # look up ascii char
            if moreLevels:
                gsval = gscale1[int((avg*69)/255)]
            else:
                gsval = gscale2[int((avg*9)/255)]

            # append ascii char to string
            aimg += gsval
        aimg += '\n'
    # return txt image
    return aimg

def ASCIItoIMAGE(aimg, image):
    # Try to find font file in current directory first, then use fallback
    font_path = None
    font_candidates = [
        "courier-mon.ttf",
        "courier.ttf", 
        os.path.join(os.path.dirname(__file__), "courier-mon.ttf"),
        os.path.join(os.path.dirname(__file__), "courier.ttf")
    ]
    
    for font_file in font_candidates:
        if os.path.exists(font_file):
            font_path = font_file
            break
    
    # Create font with fallback
    try:
        if font_path:
            f = ImageFont.truetype(font_path, 8)
        else:
            f = ImageFont.load_default()
    except:
        f = ImageFont.load_default()

    # create new image
    i = Image.new("RGB", image.size, color='white')

    # get a drawing context
    d = ImageDraw.Draw(i)

    # draw multiline text
    d.multiline_text((0, 0), aimg, font=f, fill='black')

    return i


# main() function
def main():

    imgFile = r"c:\Users\136dp\source\repos\ASCII-Conversion\Bongos.png"

    # set output file
    outFile = 'out.txt'

    # set cols
    cols = 160
    print('generating ASCII art...')

    # load image
    image = Image.open(imgFile)

    # convert image to ascii txt
    aimg = covertImageToAscii(image, cols, False)

    ASCIItoIMAGE(aimg,image)

    # open file
    f = open(outFile, 'w')


    f.write(aimg)

    # cleanup
    f.close()
    print("ASCII art written to %s" % outFile)

# call main
if __name__ == '__main__':
    main()



    # main() function
def main():

        cam = cv2.VideoCapture(r"c:\Users\136dp\source\repos\ASCII-Conversion\terry.mov")

        currentframe = 0



        while(True):
                
                # reading from frame
                ret,frame = cam.read()

                if ret:

                        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        # Create a Pillow Image from the NumPy array
                        image = Image.fromarray(rgb_frame)
                        # set cols
                        cols = 160
                        print('generating ASCII art...')

                        # convert image to ascii txt
                        aimg = covertImageToAscii(image, cols, False)

                        fin = ASCIItoIMAGE(aimg,image)

                        currentframe += 1
                else:
                        break

        # Release all space and windows once done
        cam.release()
        cv2.destroyAllWindows()