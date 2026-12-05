
# Generating input files

run tiff_n_metadata_from_raw.py

Requirements: install and add [exiftool](https://exiftool.org/) and [rawtherapee](https://rawtherapee.com/). For [exiftool](https://exiftool.org/), remove the (-k) from the executable name if it exists

Example usage:
```powershell
python3 .\tiff_n_metadata_from_raw.py --raw .\inputs\raw_inputs\mine_sogutozu\ --tiff .\inputs\mine_sogutozu\ --metadata .\inputs\mine_sogutozu\ --exiftool 'C:\HDR\ceng587-hw2-deghosting\exiftool-13.64_64\exiftool.exe' --rawtherapee "C:\Program Files\RawTherapee\5.13\rawtherapee-cli.exe"

```
# Locally running algorithms
Example usage:
```powershell
 python3 .\main.py inputs/44   
```
### Ghost removal in high dynamic range images (Khan et al.)
* Code from: [Hugin](https://hugin.sourceforge.io/download/) 
* Application requirements: cv2 and numpy
```powershell
pip install opencv-python numpy   
```

### Robust Patch-Based HDR Reconstruction of Dynamic Scenes (Sen et al., 2012)
* Code from: [Robust Patch-Based HDR Reconstruction of Dynamic Scenes](https://web.ece.ucsb.edu/~psen/hdrvideo)
- Requirements: 
    - matlab
    - Image processing toolbox
    - OpenEXR
```
python -m pip install OpenEXR  
winget install Microsoft.VCRedist.2010.x64
winget install Microsoft.VCRedist.2012.x64
winget install Microsoft.VCRedist.2013.x64
```
I did make minor changes for this code, changed tif to tiff and changed the metadata expectations. I sadly lost those changes since I uploaded to git after.



# Python Notebook (HDR_Transformer_Colab_final.ipnyb)
### Ghost-free High Dynamic Range Imaging with Context-aware Transformer (Liu et al.)

Requirements: Upload the dataset to drive and give that as path to the colab notebook. Open the notebook via Google colab.
