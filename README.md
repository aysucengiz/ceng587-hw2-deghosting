
# generating input files

run tiff_n_metadata_from_raw.py

Requirements: install and add exiftool and rawtherapee. For exiftool, remove the (-k) from the executable name if it exists

# khan
Code from: Hugin application
```

```
requirements:
- cv2 for reversing the gamma correction

combined images linearly so I first reverse gamma encoded the images

# Robust Patch-Based HDR Reconstruction of Dynamic Scenes (Sen et al., 2012)
Code from: [Robust Patch-Based HDR Reconstruction of Dynamic Scenes](https://web.ece.ucsb.edu/~psen/hdrvideo)
- Requirements: 
    - matlab
    - Image processing toolbox
    - OpenEXR
```
winget install Microsoft.VCRedist.2010.x64
winget install Microsoft.VCRedist.2012.x64
winget install Microsoft.VCRedist.2013.x64
```


- My edits: searches for tiff extension instead of tif, changed the txt expectation


# 
Found the paper from [The-State-of-the-Art-in-HDR-Deghosting GitHub Page](https://github.com/JimmyChame/The-State-of-the-Art-in-HDR-Deghosting?utm_source=chatgpt.com).

https://colab.research.google.com/drive/1VwJ_pPFH6jCWhAPgXv_XE7cqOceldld9