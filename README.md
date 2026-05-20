# EE7403 Assignment: Histogram Equalization for Image Enhancement

!\[Python](https://img.shields.io/badge/Python-3.9%2B-blue)
!\[OpenCV](https://img.shields.io/badge/OpenCV-Image%20Processing-green)
!\[License](https://img.shields.io/badge/License-MIT-lightgrey)

This repository contains an image enhancement experiment for **EE7403**, focusing on **histogram equalization** and **contrast enhancement**. The project compares traditional **Global Histogram Equalization** with **CLAHE** and evaluates their effects using both visual results and quantitative image-quality metrics.

## Project Highlights

* Implements **Global Histogram Equalization** on grayscale images.
* Implements **CLAHE** for adaptive local contrast enhancement.
* Applies color image enhancement through:

  * Histogram Equalization on the **Y channel** in YCrCb color space.
  * CLAHE on the **L\*** channel in LAB color space.
* Generates comparison images, histograms, and metric tables automatically.
* Evaluates enhancement performance using entropy, RMS contrast, average gradient, Tenengrad, mean brightness, and SSIM.

## Example Result

The experiment compares the original input image with different enhancement methods:

<p align="center">
  <img src="outputs/comparison\_grid.png" width="900" alt="Image enhancement comparison grid">
</p>

## Quantitative Results

|Method|Entropy|RMS Contrast|Average Gradient|Tenengrad|Mean Brightness|SSIM vs Input|
|-|-:|-:|-:|-:|-:|-:|
|Input|6.4664|24.0451|2.8641|1246.6646|43.8736|1.0000|
|Global HE|6.3669|73.1841|9.1670|14208.5681|129.1557|0.4387|
|CLAHE|7.3415|44.3025|6.4588|5971.7392|76.3127|0.7180|

## Key Observation

Global Histogram Equalization significantly increases contrast but may over-enhance the image and cause loss of natural appearance. CLAHE provides a more balanced enhancement by improving local contrast while preserving more structural similarity with the input image.

## Repository Structure

```text
EE7403\_Assignment/
├── code/
│   ├── main.py              # Main image enhancement experiment
│   └── my\_image.jpg         # Input image
├── outputs/
│   ├── comparison\_grid.png  # Visual comparison of all methods
│   └── metrics.csv          # Quantitative evaluation results
├── report/
│   └── EE7403\_report.pdf    # Assignment report
├── requirement/
│   └── task.png             # Assignment requirement
└── README.md
```

## Installation

Clone this repository and install the required Python packages:

```bash
git clone https://github.com/justinding89/EE7403\_Assignment.git
cd EE7403\_Assignment
pip install opencv-python matplotlib numpy pandas scikit-image tabulate
```

## Usage

Run the experiment with the provided image:

```bash
cd code
python main.py --input my\_image.jpg --output-dir ../outputs
```

You can also test the pipeline with a simulated low-contrast image:

```bash
python main.py --input my\_image.jpg --simulate-low-contrast --output-dir ../outputs
```

Adjust CLAHE parameters:

```bash
python main.py --input my\_image.jpg --clip-limit 2.0 --tile-size 8 --output-dir ../outputs
```

## Output Files

After running the script, the following files will be generated:

```text
outputs/
├── input\_rgb.png
├── input\_gray.png
├── gray\_he.png
├── gray\_clahe.png
├── color\_he\_y\_channel.png
├── color\_clahe\_lab.png
├── comparison\_grid.png
├── gray\_histograms.png
├── metrics.csv
├── metrics.md
└── summary.txt
```

## Methods Used

### 1\. Global Histogram Equalization

Global Histogram Equalization redistributes image intensity values over the full grayscale range. It is simple and effective for improving contrast, but it may amplify noise or create unnatural brightness changes.

### 2\. CLAHE

Contrast Limited Adaptive Histogram Equalization divides the image into small local regions and applies histogram equalization to each region. The contrast limit prevents excessive amplification, making CLAHE more robust for real images.

### 3\. Color-Space Enhancement

For color images, equalization is applied only to the luminance-related channel rather than directly to RGB channels. This avoids severe color distortion and keeps the enhanced image visually natural.

## Evaluation Metrics

* **Entropy**: measures the amount of information in the image.
* **RMS Contrast**: measures global intensity variation.
* **Average Gradient**: reflects edge and detail strength.
* **Tenengrad**: evaluates image sharpness using Sobel gradients.
* **Mean Brightness**: measures average luminance.
* **SSIM vs Input**: measures structural similarity compared with the original image.

## Why This Project Is Useful

This project provides a clear and reproducible pipeline for comparing classical image enhancement techniques. It is suitable for coursework, image processing experiments, and beginners who want to understand how histogram-based enhancement affects visual quality and image statistics.

## Author

**Samuel**  
GitHub: [@justinding89](https://github.com/justinding89)

## License

This project is released under the MIT License.

