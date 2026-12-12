import csv
import math
import os

import numpy as np
from PIL import Image

ANALYSIS_PATH = os.path.join("output", "analysis.csv")


def mse(original_path, stego_path):
	original = np.asarray(Image.open(original_path).convert("RGB"), dtype=np.float64)
	stego = np.asarray(Image.open(stego_path).convert("RGB"), dtype=np.float64)
	return float(np.mean((original - stego) ** 2))


def psnr(mse_value):
	if mse_value == 0:
		return float("inf")
	return 10 * math.log10(255 ** 2 / mse_value)


def analyze(original_path, stego_path=os.path.join("output", "ciphertext.png")):
	mse_value = mse(original_path, stego_path)
	psnr_value = psnr(mse_value)

	os.makedirs(os.path.dirname(ANALYSIS_PATH), exist_ok=True)
	write_header = not os.path.exists(ANALYSIS_PATH)
	with open(ANALYSIS_PATH, "a", newline="") as file:
		writer = csv.writer(file)
		if write_header:
			writer.writerow(["filename", "mse", "psnr"])
		writer.writerow([os.path.basename(original_path), round(mse_value, 6), round(psnr_value, 6)])

	return mse_value, psnr_value
