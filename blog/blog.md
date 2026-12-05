# CENG 587 HW 2: Deghosting
Github: [aysucengiz/ceng587-hw2-deghosting](https://github.com/aysucengiz/ceng587-hw2-deghosting)

- [Algorithms](#Algorithms)
    - [Moving object removal](#Moving-object-removal)
    - [Moving Object Registration](#moving-object-registration)
    - [Deep Learning](#deep-learning)
- [Common Implementation Details](#Common-Implementation-Details)
- [Exposure Sequence Acquisition](#Exposure-Sequence-Acquisition)
- [Results and Discussion](#Results-and-Discussion)
- [Conclusion](#Conclusion)

## Algorithms
The three algorithms were chosen so that there were two that we had talked about in the class and one rather recent one. Moreover, the aim was to find three different algorithms where each belonged to a different category. algorithm. Information about the algorithm itself, the implementation and the experimentation settings are given for each algorithm in their respective sections. The results are shown and discussed separately in the results section.

### Moving object removal
---
For this category, I chose the implementation of "Ghost removal in high dynamic range images" by Khan et al.

**About the algorithm:** This paper focuses on determining whether a pixel belongs to the background (static) or a moving object. Instead of making a binary decision, the pixels are given weights and the ones with less weight are assumed to be part of a moving object in the scene.

**About the implementation:** The implementation is from Hugin Toolbox. This implementation is mentioned by Tursun et al. as well. However they also mention that this Hugin is not an exact replica of the original paper.

**How I run it:**  For this, I first normalize the 16-bit colours in our image to be between 0 and 1. Then apply inverse gamma since the images should be linear first. I did this because initially the result of this algorithm looked different to the next one. This also makes an assumption about the response function that may not be true. Regardless, I will use the inverse gamma applied versions without tonemapping. 


I then pass the user-given parameters to Hugin's Khan et al. algorithm. The parameters are iteration count and sigma. Sigma controls the standart deviation in the Gaussian function and iteration determines the number of iterations done to determine the weights. Default value is 30 for sigma and 4 for iterations.


### Moving Object Registration
---
For this category, Sen et al.'s "Robust patch-based
HDR reconstruction of dynamic scenes" is chosen. 

**About the algorithm:** As the name suggests, this algorithm is patch-based instead of pixel. It tries to find matching patches in a less expensive way by randomly selecting candidates and checking the neighbours if there is a match.

**About the implementation:** The original MATLAB code is given by the authors. 

**How I run it:** My edits: searches for tiff extension instead of tif, changed the txt expectation. This time the preprocessing is done by the available MATLAB script, but is not used. Most of the steps are already done for most of our inputs. Though I was not sure for the given dataset. I used the default configurations with no given iterations and normal profile. I did test with various configurations yet observed no big difference.

### Deep learning
---
I also wanted a recent deghosting algorithm, which apparently means it includes machine learning in some way. That is why I chose "Ghost-free High Dynamic Range Imaging with Context-aware Transformer" by Liu et al.. They had also made the pretrained model and a public codebase.

**About the algorithm:** The algorithm takes 3 images only and the model is specifically trained on images with 2EV differences max. The algorithm has both a global and a local branch. The global branch models long range dependency among image contexts. The local branch focuses more on the local details and features among different frames. The model is expected to hallucinate to some degree for some movements that does not leave enough information about the background. No explicit noise handling.

Figure from github page:
![Pipeline](images/181019035-dc3b141d-0cd7-407e-83c9-8c6fbbc36d4f.jpg)

**About the implementation:** The original implementation and the pretrained model was available on their github page [megvii-research/HDR-Transformer](https://github.com/megvii-research/HDR-Transformer).


**How I run it:**  This is the only script that runs on Google Colab due to expected DL limitations because I do not have CUDA on my computer. I do hate Google Colab with a passion though.

The python notebook has several main parts:
* **File Preparations**
    * Download github repository and get the pretrained checkpoint.
    * Download the dataset and unzip it. Check for the folders that contain 3 or more tiff files.
* **Image preparations**
    * Choose three frames based on user input (optimal is the middle and the ones right next to it if the exposure differences are 2EV)
    * Read the metadata of the corresponding chosen images and turn the absolute values into relative.
    * Check the images if they are suitable to work with (RGB, dimension match)
    * Normalize the pixel values
* **Model preparation**
    * Load the model HDRTransformer with the pretrained model configurations.
    * Load the checkpoint to the model
* **Run Inference**
    * Pads the image if the size is not a multiple of 64 and gives it to the model.
    * There is also a tile-based inference function that simply gives patches of the image to the model. This as expected doesnt work as perfectly.
* **Results**
    * The results are saved as both exr and tonemapped (Reinhard) png.

## Common Implementation Details
I use python scripts to run all the algorithms that are mentioned. The script expects one tiff file for each exposure where the name format is: {exp_number}.tiff. It also expects to have {exp_number}.txt files as well in the format:
```
ExposureTime: 1/32
ISO: 200
FNumber: 5.7
```
The exposure times are not relative.

## Exposure Sequence Acquisition

### Image Capture
I took the pictures from the upper floor of Caribou Coffee in Armada. My phone is Xiaomi Redmi Note 12 pro 4.5G. The photo from my phone's own camera app is this:

![sogutozu](images/sogutozu.jpeg)

Each photo I took was 4K and finding a proper app and taking proper photos took a few hours so the lighting and the clouds are way different. Also the window itself was quite dirty so I am not sure how much that affects the results.

I chose this scene because of the people walking and the cars moving which includes both linear and non-rigid movement even if the objects are very small.

Previously I had taken the images by hand, but this time that slight movement could be an issue so I needed an app that could do exposure bracketing automatically. The app I chose was HedgeCam2, I found it via a Reddit post and found it to be quite satisfactory for my purposes. It takes bracketed pictures and gives them in their raw form (.dng) which I then converted to .tiff via the script `tiff_n_metadata_from_raw.py`. HedgeCam did take the pictures too fast which resulted in images being almost the same with very slight movement. I searched for various settings or different apps to slow down image capture but could not find one as useful as that app so stayed with it. In the end, even slight movement was enough to observe deghosting differences in the algorithms. Moreover, some final images even ended up with ghosting artifacts.

The raw images look like this in Bracket.
![alt text](images/sogutozu_tiff.png)

Low exposure images are very noisy as well.
![alt text](images/sogutozu_noise.png)

An example comparison of input and sen et al.'s result:

![mine_orig_vs_gamma.png](images/mine_orig_vs_gamma.png)

### Image Conversion
I needed to convert my raw images to tiff images somehow. In this section, I will briefly explain the script `tiff_n_metadata_from_raw.png`.

The script requires RawTherapee which is an app that allows the user to play with most aspects of the photos. You can view raw images and save them as tiff via RawTherapee but I wanted to automatize it since the UI is not very user friendly and I needed to do this step a couple of times while trying to find the best way to capture images.

The second requirement is exiftool for the metadata we will generate as txt files.

The script first arranges the image files given as input and first extracts the metadata from raw images by running exiftool as a subprocess. We first get the EXIF metadata and then convert it to our txt format.

The next step is to get the .tiff files. This time we run rawtherapee as a subprocess with the parameters `-t` (for tiff), `-b16` for 16-bits, `-c` (for batch conversion) and `-Y` (so that overwrites and does not halt).

## Results and Discussion
> The dataset is from http://user.ceng.metu.edu.tr/~akyuz/files/eg2016/index.html

> For all images, left one is from Khan et al. (1) , right is Sen et al. (2) and bottom is Liu et al. (3)



In the paper of (3), a scene from the dataset used for this homework was shown. 
The results are different since different references were chosen. They did choose a scene that works well for their model.

![alt text](images/145_paper.png)
![alt text](images/145_fml_2_0_DL.png)

**16:** In this scene the (1) eliminates the man walking as expected while (2) keeps him. (2) Has some ghosting artifacts as the man's leg is in mid movement and transparent. It also looks slightly blurred. Interestingly (3) is nearly identical with (3) (let's ignore gamma differences for now I'm out of GPUs in Colab)
![16_khan_vs_sen](images/16_khan_vs_sen.png)
![16_fml_2_0_DL](images/16_fml_2_0_DL.png)
**122:** As opposed to 44, (2) is more successfull than (1) since (1) failed to remove every object and left the roead with multiple ghosting artifacts. I'm not sure if this is because of the Hugin implementation but this seems to be a recurring problem with (1). It fails with cars. (3) is just weird. But could be said that it is more successful than (1) though the purposes are slightly different.
![122_khan_vs_sen](images/122_khan_vs_sen.png)
![alt text](images/122_fml_8_0_DL.png)
**My images:** I move onto my scene which is basically a 4K mistake. Every algorithm took so long, it didn't even fit to my Google Colab RAM and I had to find a way to do it patched. It further shows that (1) is bad with roads, moreover the walking people are also not good this time while (2) successfully manages to keep subjects without ghosting. It is also a lot more clear than (1) It is important to note that these images are captured really fast and the subjects do not move as much as the other scenes. 
![mine_khan_vs_sen_3](images/mine_khan_vs_sen_3.png)

For (3) let's ignore the obvious game-like appearance with lighting which makes it look like there is an atom bomb behind Next level. I believe this model needed some training for bigger light ranges. Would be a cool Next Level poster though. (Kuzu effect poster for comparison)

<div style="display: flex; gap: 10px; align-items: stretch;">
  <img src="images/sogutozu_dl_fml_5_0_DL.png"
       style="width: 50%; height: 300px; object-fit: cover;">

  <img src="images/kuzu-effect-ankara_318.webp"
       style="width: 50%; height: 300px; object-fit: cover;">
</div>

The image of (3) is quite clear and there is little to no ghosting artifacts. Though it does seem like it kept the noise.
![mine_liu_xoom](images/mine_liu_xoom.png)

Here are some zoomed in (1) and (2) comparisons to show what I am talking about.

![mine_khan_vs_sen](images/mine_khan_vs_sen.png)

![mine_khan_vs_sen](images/mine_khan_vs_sen_2.png)

A couple more example scenes

**149:**
![alt text](images/149_khan_vs_sen.png)

![alt text](images/149_fml_2_0_DL.png)

**105:**
![alt text](images/105_khan_vs_sen.png)
![alt text](images/105_fml_2_0_DL.png)

**168:** 
![alt text](images/168_khan_vs_sen.png)

![alt text](images/168_fml_4_0_DL.png)

**Running Time Comparison**
I sadly do not have concrete running times. (3) is fastest as expected since it runs on GPU. (1) is slightly slower but definitely quite fast while (2) is extremely slow and usually required me to leave my computer on for a while for it to process every exposure sequence. This might be due to the implementation being on MATLAB.


## Conclusion
In this homework I tried to compare 3 different deghosting algorithms. The results show that the original Sen et al. works quite good in most scenes with no camera shake while Hugin's implementation of Khan et al.'s algorithm falls short on various harder scenes. Liu et al.'s algorithm seems promising both in terms of clarity and deghosting. However it needs training to be able to work for wider light ranges and possibly improvements for handling light. Moreover, using only three images and choosing the middle one as reference puts too much constraint on the possibilites.
