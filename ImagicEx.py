import tkinter
import ctypes
import PIL
import PIL.ImageTk
import tkinter.filedialog
import cv2
import numpy as np
from tkinter import filedialog, messagebox
from datetime import datetime
import os
import sys

from tkinter.filedialog import asksaveasfilename
from tkinter import messagebox

ctypes.windll.shcore.SetProcessDpiAwareness(1)


class MainWindow(tkinter.Tk):
    def __init__(self):
        tkinter.Tk.__init__(self)
        # following line is not fullfilled across various system
        # infact you may have to change the code according to yours operating system
        
        width,height=ctypes.windll.user32.GetSystemMetrics(0),ctypes.windll.user32.GetSystemMetrics(1)
        self.desktopWidth=width
        self.desktopHeight=height
        self.iconbitmap("icons/icon.ico")
        self.title("IMagic")
        self.geometry(str(self.desktopWidth)+"x"+str(self.desktopHeight)+"+0+0")
        self.state("zoomed")
        self.resizable(0,0)

        self.panActive = False
        self._imageID = None  # Store the image ID on the canvas
        self._lastPanX = 0
        self._lastPanY = 0


        # Menu part start here
        self.menuBar=tkinter.Menu(self)
        self.config(menu=self.menuBar)
   
        # File Menu
        self.fileMenu=tkinter.Menu(self.menuBar,tearoff=0)
        self.fileMenu.add_command(label="New")
        self.fileMenu.add_command(label="Open",command=self._openImage)
        self.fileMenu.add_command(label="Close")
        self.fileMenu.add_command(label="Save",command=self._saveImage)
        self.fileMenu.add_command(label="Save as",command=self._saveImageAs)
        self.fileMenu.add_separator()
        self.fileMenu.add_command(label="Exit",command=self._exit)
        self.menuBar.add_cascade(label="file",menu=self.fileMenu)

        # Edit Menu
        self.editMenu=tkinter.Menu(self.menuBar,tearoff=0)
        self.editMenu.add_command(label="Cut")
        self.editMenu.add_command(label="Copy")
        self.editMenu.add_command(label="Paste")
        self.menuBar.add_cascade(label="Edit",menu=self.editMenu)

        # View Menu
        self.viewMenu=tkinter.Menu(self.menuBar,tearoff=0)
        self.viewMenu.add_command(label="Zoom in")
        self.viewMenu.add_command(label="Zoom out")
        self.menuBar.add_cascade(label="View",menu=self.viewMenu)

        # The View -> Magnification Menu
        self.magnificationMenu=tkinter.Menu(self.menuBar,tearoff=0)
        self.magnificationMenu.add_command(label="50%")
        self.magnificationMenu.add_command(label="100%")
        self.magnificationMenu.add_command(label="150%")
        self.magnificationMenu.add_command(label="200%")
        self.viewMenu.add_cascade(label="Magnification",menu=self.magnificationMenu)

        # Transform Menu
        self.transformMenu=tkinter.Menu(self.menuBar,tearoff=0)
        self.transformMenu.add_command(label="Crop",command=self._cropImage) 
        self.transformMenu.add_command(label="Flip Horizontal", command=self._flipHorizontal)
        self.transformMenu.add_command(label="Flip Vertical", command=self._flipVertical)
        self.menuBar.add_cascade(label="Transform",menu=self.transformMenu)

        # transform rotate menu
        self.rotateMenu=tkinter.Menu(self.menuBar,tearoff=0)
        self.rotateMenu.add_command(label="Rotate 90\u00B0 Right", command=self._rotate90Right)
        self.rotateMenu.add_command(label="Rotate 90\u00B0 Left", command=self._rotate90Left)
        self.rotateMenu.add_command(label="Rotate 180\u00B0", command=self._rotate180)
        self.transformMenu.add_cascade(label="Rotate",menu=self.rotateMenu)

        # transform black&white menu
        self.BlackAndWMenu=tkinter.Menu(self.menuBar,tearoff=0)
        self.BlackAndWMenu.add_command(label="Black & White", command=self._convertToBlackAndWhite)
        self.BlackAndWMenu.add_command(label="Gray Shade", command=self._applyGrayShade)
        self.transformMenu.add_cascade(label="Black & White",menu=self.BlackAndWMenu)

        # Filter Menu
        self.filterMenu=tkinter.Menu(self.menuBar,tearoff=0)
        self.filterMenu.add_command(label="Mean")
        self.filterMenu.add_command(label="Median")
        self.filterMenu.add_command(label="Fourier Transform")
        self.filterMenu.add_command(label="Gaussian Smoothing")
        self.filterMenu.add_command(label="Unsharp")
        self.filterMenu.add_command(label="Laplacian")
        self.menuBar.add_cascade(label="Filter",menu=self.filterMenu)

        # ToolBar, you can find out what 'bd' stand for
        self.toolBar=tkinter.Frame(self,relief=tkinter.RAISED,bd=1)
        self.toolBar.pack(side=tkinter.TOP,fill=tkinter.X)

        # ToolBar Buttons
        self.imagePick=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/pick.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imagePick)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=2,pady=2)

        self.imageNew=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/new.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageNew)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=(15,2),pady=2)

        self.imageOpen=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/open.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageOpen,command=self._openImage)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=2,pady=2)

        self.imageSave=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/save.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageSave, command=self._saveImage)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=2,pady=2)

        self.imageCut=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/cut.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageCut)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=(15,2),pady=2)

        self.imageCopy=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/copy.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageCopy)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=2,pady=2)

        self.imagePaste=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/paste.jpg"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imagePaste)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=2,pady=2)

        self.imageBrightness=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/brightness.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageBrightness,command=self._openBrightnessDialog)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=(15,2),pady=2)

        self.imageContrast=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/contrast.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageContrast,command=self._openContrastDialog)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=2,pady=2)

        self.imageResize=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/resize.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageResize,command=self._openResizeDialog)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=(15,2),pady=2)

        self.imageCrop=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/crop.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageCrop,command=self._cropImage)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=2,pady=2)

        self.imageGrayscale=PIL.ImageTk.PhotoImage(PIL.Image.open("icons/grayscale.png"))
        self.toolBarPickButton=tkinter.Button(self.toolBar,image=self.imageGrayscale,command=self._convertToGrayscale)
        self.toolBarPickButton.pack(side=tkinter.LEFT,padx=(15,2),pady=2)

        self.imagePan = PIL.ImageTk.PhotoImage(PIL.Image.open("icons/pan.png"))
        self.panActive = False  # Track pan tool state
        self.toolBarPanButton = tkinter.Button(self.toolBar, image=self.imagePan, command=self._activatePanTool)
        self.toolBarPanButton.pack(side=tkinter.LEFT, padx=(15, 2), pady=2)

        self.imageContainerFrame=tkinter.Frame(self,bd=1)
        self.imageContainerFrame.pack(side=tkinter.LEFT,fill=tkinter.BOTH,expand=True)
        
        self.imageCanvas=tkinter.Canvas(self.imageContainerFrame)
        self.imageCanvas.pack(side=tkinter.TOP,fill=tkinter.BOTH,expand=True)
    
        self.imageFileName=None
        self.currentImage=None

    def _exit(self):
        self.quit()
        self.destroy()
        exit()

    """def _openImage(self):
        imgfn=tkinter.filedialog.askopenfilename(initialdir="/",title="Select Image File",filetypes=(("jpg file","*.jpg"),("png file","*.png")) )
        # if imgfn doesn`t contain a file name because close button or cancal button was clicked, then this function should end.

        self.imageFileName=imgfn
        self.currentImage=PIL.ImageTk.PhotoImage(PIL.Image.open(self.imageFileName))
        self.imageCanvas.create_image(0,0,image=self.currentImage,anchor="nw")"""

    def _openImage(self):
        imgfn = tkinter.filedialog.askopenfilename(
            initialdir="/",
            title="Select Image File",
            filetypes=(("jpg file", "*.jpg"), ("png file", "*.png"))
        )

        if not imgfn:
            return  # User clicked cancel

        self.imageFileName = imgfn

        # Open image
        img = PIL.Image.open(self.imageFileName)
        self._displayImage(img)
        

    # for rotating

    def _rotate90Right(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return

        imageData = PIL.Image.open(self.imageFileName).rotate(-90,expand=True)
        self._displayImage(imageData)

        
    def _rotate90Left(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return
        imageData = PIL.Image.open(self.imageFileName).rotate(90, expand=True)
        self._displayImage(imageData)

    def _rotate180(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return
        imageData = PIL.Image.open(self.imageFileName).rotate(180, expand=True)
        self._displayImage(imageData)

    def _flipHorizontal(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return
        imageData = PIL.Image.open(self.imageFileName).transpose(PIL.Image.FLIP_LEFT_RIGHT)
        self._displayImage(imageData)

    def _flipVertical(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return
        imageData = PIL.Image.open(self.imageFileName).transpose(PIL.Image.FLIP_TOP_BOTTOM)
        self._displayImage(imageData)

    # sir here the selected image are overflow if they have a bigger in size. So we added a new separete function for apply all tools.
    def _displayImage(self, img):
        # Resize to fit canvas
        self.imageCanvas.update_idletasks()
        canvas_width = self.imageCanvas.winfo_width()
        canvas_height = self.imageCanvas.winfo_height()
        img.thumbnail((canvas_width, canvas_height))

        self.currentImage = PIL.ImageTk.PhotoImage(img)
        self.imageCanvas.delete("all")
        self._imageID = self.imageCanvas.create_image(0, 0, image=self.currentImage, anchor="nw")


    # Crop section
    def _cropImage(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return

        cropWindow = tkinter.Toplevel(self)
        cropWindow.title("Crop Image")
        cropWindow.geometry("300x200")

        # Input fields
        labels = ["Width", "Height", "X", "Y"]
        entries = {}

        for idx, text in enumerate(labels):
            label = tkinter.Label(cropWindow, text=text)
            label.grid(row=idx, column=0, padx=10, pady=5, sticky="e")

            entry = tkinter.Entry(cropWindow)
            entry.grid(row=idx, column=1, padx=10, pady=5)
            entries[text] = entry

        def applyCrop():
            try:
                w = int(entries["Width"].get())
                h = int(entries["Height"].get())
                x = int(entries["X"].get())
                y = int(entries["Y"].get())
   
                # Load image
                img = PIL.Image.open(self.imageFileName)
                imgWidth, imgHeight = img.size

                # Clamp coordinates 
                if x + w > imgWidth:
                    w = imgWidth - x
                if y + h > imgHeight:
                    h = imgHeight - y

                # Crop box: (left, upper, right, lower)
                box = (x, y, x + w, y + h)
                cropped_img = img.crop(box)

                self._displayImage(cropped_img)
                cropWindow.destroy()

            except Exception as e:
                 tkinter.messagebox.showerror("Invalid Input", str(e))

        tkinter.Button(cropWindow, text="Crop", command=applyCrop).grid(row=4, column=0, columnspan=2, pady=10)

    
    # GrayScale Functionality
    def _convertToGrayscale(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return
       
        imageData = cv2.imread(self.imageFileName)
        
        for r in range(imageData.shape[0]):
            for c in range(imageData.shape[1]):
                rgb = imageData[r][c]
                blue = int(rgb[2]) * 0.3  # OpenCV uses BGR
                green = int(rgb[1]) * 0.59
                red = int(rgb[0]) * 0.11
                total = int(blue + green + red)
                imageData[r][c] = (total, total, total)
        
        # Convert to PIL Image
        imageData = cv2.cvtColor(imageData, cv2.COLOR_BGR2RGB)
        pilImage = PIL.Image.fromarray(imageData)

        # Display on canvas
        self._displayImage(pilImage)
        #self._displayImage(self.editedImage)

        

    # Contrast Functionality
    def _openContrastDialog(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return

        # Create dialog
        dialog = tkinter.Toplevel(self.master)
        dialog.title("Adjust Contrast")
        dialog.geometry("300x150")

        label = tkinter.Label(dialog, text="Adjust Contrast Level (-100 to 100):")
        label.pack(pady=10)

        contrastSlider = tkinter.Scale(dialog, from_=-100, to=100, orient=tkinter.HORIZONTAL, length=250)
        contrastSlider.set(0)  # default
        contrastSlider.pack()

        def apply_contrast():
            contrast = contrastSlider.get()
            self._applyContrast(contrast)
            dialog.destroy()

        applyBtn = tkinter.Button(dialog, text="Apply", command=apply_contrast)
        applyBtn.pack(pady=10)

    def _applyContrast(self, contrastLevel):
        # Read image in BGR format
        imageData = cv2.imread(self.imageFileName)
        
        f=(259*(contrastLevel+255))/(255*(259-contrastLevel))
        for r in range(imageData.shape[0]):
            for c in range(imageData.shape[1]):
                blue,green,red=imageData[r][c]
                
                red = int(red)
                green = int(green)
                blue = int(blue)
         
                newRed=int(f*(red-128))+128
                newGreen=int(f*(green-128))+128
                newBlue=int(f*(blue-128))+128
                if newRed > 255: newRed=255
                if newRed < 0: newRed=0
                if newGreen > 255: newGreen=255
                if newGreen < 0: newGreen=0
                if newBlue > 255: newBlue=255
                if newBlue < 0: newBlue=0
                imageData[r][c]=(newBlue,newGreen,newRed)
              
                

        # Convert BGR to RGB
        imageData = cv2.cvtColor(imageData, cv2.COLOR_BGR2RGB)
        pilImage = PIL.Image.fromarray(imageData)

        # Show on canvas
        self._displayImage(pilImage)

    
    # for Brightness level
    def _openBrightnessDialog(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return

        # Create dialog
        dialog = tkinter.Toplevel(self.master)
        dialog.title("Adjust Brightness")
        dialog.geometry("300x150")

        label = tkinter.Label(dialog, text="Adjust Brightness Level (-100 to 100):")
        label.pack(pady=10)

        brightnessSlider = tkinter.Scale(dialog, from_=-100, to=100, orient=tkinter.HORIZONTAL, length=250)
        brightnessSlider.set(0)  # Normal
        brightnessSlider.pack()

        def apply_brightness():
            level = brightnessSlider.get()
            self._applyBrightness(level)
            dialog.destroy()

        applyBtn = tkinter.Button(dialog, text="Apply", command=apply_brightness)
        applyBtn.pack(pady=10)
    
    # brightness logic
    def _applyBrightness(self,brightness):
        
        imageData = cv2.imread(self.imageFileName)

        for r in range(imageData.shape[0]):
            for c in range(imageData.shape[1]):
                blue, green, red = imageData[r][c]
                
                # Apply brightness
                red = int(red) + brightness
                green = int(green) + brightness
                blue = int(blue) + brightness

                if red > 255: red=255
                if red < 0:   red=0
                if green > 255: green=255
                if green < 0:   green=0
                if blue > 255: blue=255
                if blue < 0:   blue=0 
                imageData[r][c] = (blue, green, red)

        # Convert to RGB and show on canvas
        imageData = cv2.cvtColor(imageData, cv2.COLOR_BGR2RGB)
        pilImage = PIL.Image.fromarray(imageData)
        self._displayImage(pilImage)

    # Resize image 
    def _openResizeDialog(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return

        # Dialog box
        resizeWindow = tkinter.Toplevel(self)
        resizeWindow.title("Resize Image")
        resizeWindow.geometry("300x200")

        # Width Entry
        tkinter.Label(resizeWindow, text="New Width:").grid(row=0, column=0, padx=10, pady=5)
        widthEntry = tkinter.Entry(resizeWindow)
        widthEntry.grid(row=0, column=1)

        # Height Entry
        tkinter.Label(resizeWindow, text="New Height:").grid(row=1, column=0, padx=10, pady=5)
        heightEntry = tkinter.Entry(resizeWindow)
        heightEntry.grid(row=1, column=1)

        # Preserve aspect ratio checkbox
        keepAspect = tkinter.BooleanVar(value=True)
        tkinter.Checkbutton(resizeWindow, text="Preserve Aspect Ratio", variable=keepAspect).grid(row=2, column=0, columnspan=2, pady=5)

        def applyResize():
            try:
                width_input = widthEntry.get()
                height_input = heightEntry.get()

                img = PIL.Image.open(self.imageFileName)
                orig_width, orig_height = img.size

                if not width_input and not height_input:
                    raise ValueError("Please enter at least width or height.")

                if keepAspect.get():
                    if width_input and not height_input:
                        new_width = int(width_input)
                        new_height = int((orig_height / orig_width) * new_width)
                    elif height_input and not width_input:
                        new_height = int(height_input)
                        new_width = int((orig_width / orig_height) * new_height)
                    elif width_input and height_input:
                        # Ignore aspect ratio in this case only if both are provided
                        new_width = int(width_input)
                        new_height = int(height_input)
                    else:
                        raise ValueError("Please provide width or height.")
                else:
                    # No aspect ratio preservation
                    new_width = int(width_input) if width_input else orig_width
                    new_height = int(height_input) if height_input else orig_height

                resized_img = img.resize((new_width, new_height), PIL.Image.LANCZOS)
                self._displayImage(resized_img)
                resizeWindow.destroy()

            except Exception as e:
                tkinter.messagebox.showerror("Invalid Input", str(e))

        # Resize Button
        tkinter.Button(resizeWindow, text="Resize", command=applyResize).grid(row=3, column=0, columnspan=2, pady=10)
   
    # Black&White
    def _convertToBlackAndWhite(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return

        try:
            img = PIL.Image.open(self.imageFileName).convert("L")  # Convert to grayscale
            threshold = 128

            # Convert to pure black and white using threshold
            bw = img.point(lambda x: 255 if x > threshold else 0, mode='1')

            self._displayImage(bw)

        except Exception as e:
            tkinter.messagebox.showerror("Error", str(e))

    def _applyGrayShade(self):
        if not self.imageFileName:
            tkinter.messagebox.showerror("Error", "No image loaded.")
            return

        try:
            img = PIL.Image.open(self.imageFileName).convert("L")  # Convert to grayscale
            self._displayImage(img)

        except Exception as e:
            tkinter.messagebox.showerror("Error", str(e))

    # for pan control
    def _activatePanTool(self):
        self.panActive = True
        self.imageCanvas.bind("<ButtonPress-1>", self._startPan)
        self.imageCanvas.bind("<B1-Motion>", self._doPan)

    def _startPan(self, event):
        if not self.panActive or not self._imageID:
            return
        self._lastPanX = event.x
        self._lastPanY = event.y

    def _doPan(self, event):
        if not self.panActive or not self._imageID:
            return

        dx = event.x - self._lastPanX
        dy = event.y - self._lastPanY

        self.imageCanvas.move(self._imageID, dx, dy)

        self._lastPanX = event.x
        self._lastPanY = event.y


    from tkinter import filedialog, messagebox



    # saved images
    def _displayImage(self, img):
        # Save the full-size edited image for saving later
        self.editedImageOriginal = img.copy()

        # Resize to fit canvas for display / this is optional!
        self.imageCanvas.update_idletasks()
        canvas_width = self.imageCanvas.winfo_width()
        canvas_height = self.imageCanvas.winfo_height()
        img.thumbnail((canvas_width, canvas_height))

        self.currentImage = PIL.ImageTk.PhotoImage(img)
        self.imageCanvas.delete("all")
        self._imageID = self.imageCanvas.create_image(0, 0, image=self.currentImage, anchor="nw")

   
    def _saveImage(self):
        if not hasattr(self, 'editedImageOriginal') or self.editedImageOriginal is None:
            tkinter.messagebox.showerror("Error", "No edited image to save.")
            return

        try:
            # Create the "Saved Images" folder if it doesn't exist
            save_folder = os.path.join(os.getcwd(), "Saved Images")
            os.makedirs(save_folder, exist_ok=True)

            # Generate a new filename using timestamp
            base_name = os.path.basename(self.imageFileName)
            name, ext = os.path.splitext(base_name)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_file_name = f"{name}_edited_{timestamp}{ext}"
            save_path = os.path.join(save_folder, new_file_name)

            # Save the image
            self.editedImageOriginal.save(save_path)
            tkinter.messagebox.showinfo("Success", f"Image saved to:\n{save_path}")

        except Exception as e:
            tkinter.messagebox.showerror("Error", f"Failed to save image:\n{str(e)}")


    # save as images


    def _saveImageAs(self):
        if not hasattr(self, 'editedImageOriginal') or self.editedImageOriginal is None:
            messagebox.showerror("Error", "No edited image to save.")
            return

        # Ask user where to save the image
        file_path = asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg *.jpeg"), ("All Files", "*.*")],
            initialdir=os.path.join(os.getcwd(), "Saved Images"),
            title="Save Edited Image As"
        )

        if not file_path:
            return  # User cancelled

        try:
            # Create the folder if it doesn’t exist
            os.makedirs(os.path.dirname(file_path), exist_ok=True)

            # Save the image
            self.editedImageOriginal.save(file_path)
            messagebox.showinfo("Success", f"Image saved successfully:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save image:\n{str(e)}")

   


mainWindow=MainWindow()
mainWindow.mainloop()