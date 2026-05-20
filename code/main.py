
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from skimage import data, exposure
from skimage.util import img_as_ubyte
from skimage.metrics import structural_similarity as ssim


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Histogram equalization experiment on a face image.")
    parser.add_argument("--input", type=str, default="my_image.jpg", help="Path to the input face image.")
    parser.add_argument(
        "--use-sample",
        action="store_true",
        help="Use the built-in skimage astronaut face image as a reproducible placeholder.",
    )
    parser.add_argument(
        "--simulate-low-contrast",
        action="store_true",
        help="Compress the dynamic range to emulate a low-contrast image before enhancement.",
    )
    parser.add_argument("--output-dir", type=str, default="results", help="Directory for saved outputs.")
    parser.add_argument("--clip-limit", type=float, default=2.0, help="CLAHE clip limit.")
    parser.add_argument("--tile-size", type=int, default=8, help="CLAHE tile size (tile x tile).")
    return parser.parse_args()


def load_image(args: argparse.Namespace) -> np.ndarray:
    if args.input:
        image_path = Path(args.input)
        if not image_path.exists():
            raise FileNotFoundError(f"Input image not found: {image_path}")
        bgr = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if bgr is None:
            raise ValueError(f"Failed to read image: {image_path}")
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        return rgb

    if args.use_sample:
        return data.astronaut()

    raise ValueError("Please provide --input <path> or enable --use-sample.")


def maybe_make_low_contrast(rgb: np.ndarray, enabled: bool) -> np.ndarray:
    if not enabled:
        return rgb
    return exposure.rescale_intensity(rgb, in_range="image", out_range=(40, 180)).astype(np.uint8)


def to_gray_u8(rgb: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    if gray.dtype != np.uint8:
        gray = img_as_ubyte(gray)
    return gray


def apply_global_he(gray: np.ndarray) -> np.ndarray:
    return cv2.equalizeHist(gray)


def apply_clahe_gray(gray: np.ndarray, clip_limit: float, tile_size: int) -> np.ndarray:
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_size, tile_size))
    return clahe.apply(gray)


def equalize_y_channel(rgb: np.ndarray) -> np.ndarray:
    ycrcb = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb)
    y, cr, cb = cv2.split(ycrcb)
    y_eq = cv2.equalizeHist(y)
    return cv2.cvtColor(cv2.merge([y_eq, cr, cb]), cv2.COLOR_YCrCb2RGB)


def clahe_lab(rgb: np.ndarray, clip_limit: float, tile_size: int) -> np.ndarray:
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    l_chan, a_chan, b_chan = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_size, tile_size))
    l_eq = clahe.apply(l_chan)
    return cv2.cvtColor(cv2.merge([l_eq, a_chan, b_chan]), cv2.COLOR_LAB2RGB)


def entropy_u8(gray: np.ndarray) -> float:
    hist = np.bincount(gray.ravel(), minlength=256).astype(np.float64)
    probabilities = hist / hist.sum()
    probabilities = probabilities[probabilities > 0]
    return float(-(probabilities * np.log2(probabilities)).sum())


def rms_contrast(gray: np.ndarray) -> float:
    return float(gray.astype(np.float64).std())


def average_gradient(gray: np.ndarray) -> float:
    image = gray.astype(np.float64)
    grad_x = np.diff(image, axis=1)
    grad_y = np.diff(image, axis=0)
    grad_x = grad_x[:-1, :]
    grad_y = grad_y[:, :-1]
    gradient_magnitude = np.sqrt((grad_x**2 + grad_y**2) / 2.0)
    return float(gradient_magnitude.mean())


def tenengrad(gray: np.ndarray) -> float:
    grad_x = cv2.Sobel(gray.astype(np.float64), cv2.CV_64F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray.astype(np.float64), cv2.CV_64F, 0, 1, ksize=3)
    return float(np.mean(grad_x**2 + grad_y**2))


def mean_brightness(gray: np.ndarray) -> float:
    return float(gray.mean())


def compute_metrics(reference_gray: np.ndarray, gray: np.ndarray) -> Dict[str, float]:
    return {
        "Entropy": entropy_u8(gray),
        "RMS Contrast": rms_contrast(gray),
        "Average Gradient": average_gradient(gray),
        "Tenengrad": tenengrad(gray),
        "Mean Brightness": mean_brightness(gray),
        "SSIM vs Input": float(ssim(reference_gray, gray, data_range=255)),
    }


def save_rgb(path: Path, rgb: np.ndarray) -> None:
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(path), bgr)


def save_gray(path: Path, gray: np.ndarray) -> None:
    cv2.imwrite(str(path), gray)


def plot_result_grid(
    output_path: Path,
    rgb_input: np.ndarray,
    gray_input: np.ndarray,
    gray_he: np.ndarray,
    gray_clahe: np.ndarray,
    color_he: np.ndarray,
    color_clahe: np.ndarray,
) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(10, 6))
    for ax in axes.ravel():
        ax.axis("off")

    axes[0, 0].imshow(rgb_input)
    axes[0, 0].set_title("Input face image")
    axes[0, 1].imshow(gray_input, cmap="gray")
    axes[0, 1].set_title("Input grayscale")
    axes[0, 2].imshow(gray_he, cmap="gray")
    axes[0, 2].set_title("Global HE (gray)")

    axes[1, 0].imshow(gray_clahe, cmap="gray")
    axes[1, 0].set_title("CLAHE (gray)")
    axes[1, 1].imshow(color_he)
    axes[1, 1].set_title("HE on Y channel")
    axes[1, 2].imshow(color_clahe)
    axes[1, 2].set_title("CLAHE on L* channel")

    plt.tight_layout()
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_histograms(output_path: Path, images: Dict[str, np.ndarray]) -> None:
    fig, axes = plt.subplots(1, len(images), figsize=(10.5, 3))
    if len(images) == 1:
        axes = [axes]

    for ax, (title, image) in zip(axes, images.items()):
        hist = cv2.calcHist([image], [0], None, [256], [0, 256]).ravel()
        ax.plot(hist)
        ax.set_title(title)
        ax.set_xlabel("Gray level")
        ax.set_ylabel("Count")
        ax.set_xlim(0, 255)

    plt.tight_layout()
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    rgb = load_image(args)
    rgb = maybe_make_low_contrast(rgb, args.simulate_low_contrast)
    gray = to_gray_u8(rgb)

    gray_he = apply_global_he(gray)
    gray_clahe = apply_clahe_gray(gray, clip_limit=args.clip_limit, tile_size=args.tile_size)
    color_he = equalize_y_channel(rgb)
    color_clahe = clahe_lab(rgb, clip_limit=args.clip_limit, tile_size=args.tile_size)

    save_rgb(output_dir / "input_rgb.png", rgb)
    save_gray(output_dir / "input_gray.png", gray)
    save_gray(output_dir / "gray_he.png", gray_he)
    save_gray(output_dir / "gray_clahe.png", gray_clahe)
    save_rgb(output_dir / "color_he_y_channel.png", color_he)
    save_rgb(output_dir / "color_clahe_lab.png", color_clahe)

    plot_result_grid(
        output_dir / "comparison_grid.png",
        rgb,
        gray,
        gray_he,
        gray_clahe,
        color_he,
        color_clahe,
    )
    plot_histograms(
        output_dir / "gray_histograms.png",
        {"Input": gray, "Global HE": gray_he, "CLAHE": gray_clahe},
    )

    metrics_df = pd.DataFrame(
        [
            compute_metrics(gray, gray),
            compute_metrics(gray, gray_he),
            compute_metrics(gray, gray_clahe),
        ],
        index=["Input", "Global HE", "CLAHE"],
    )
    metrics_df.to_csv(output_dir / "metrics.csv")
    metrics_df.round(4).to_markdown(output_dir / "metrics.md")

    summary_lines = [
        "Histogram equalization experiment completed successfully.",
        f"Output directory: {output_dir.resolve()}",
        "Saved files:",
        "  - comparison_grid.png",
        "  - gray_histograms.png",
        "  - metrics.csv",
        "  - metrics.md",
        "  - input_rgb.png / input_gray.png",
        "  - gray_he.png / gray_clahe.png",
        "  - color_he_y_channel.png / color_clahe_lab.png",
        "",
        "Key notes:",
        "  * Replace --use-sample with --input your_face.jpg for the final personalized submission.",
        "  * For the report, combine the metric table with visual inspection.",
    ]
    (output_dir / "summary.txt").write_text("\n".join(summary_lines), encoding="utf-8")

    print(metrics_df.round(4))
    print(f"\nResults saved to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
