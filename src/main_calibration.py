import numpy as np
import pandas as pd
import sys, os, shutil, csv
from copy import deepcopy
import matplotlib.pyplot as plt
from PIL import Image
from random import random

TEMP_IMG_DIR = "img_temp_calibration"
img_files_counter = 0

if "--test" not in sys.argv:
    from read_write_main import main_read_write


def delete_all_files(directory):
  """Deletes all files within the specified directory.

  Args:
      directory: The path to the directory.
  """
  for filename in os.listdir(directory):
    file_path = os.path.join(directory, filename)
    try:
      if os.path.isfile(file_path) or os.path.islink(file_path):
        os.unlink(file_path)
      elif os.path.isdir(file_path):
        shutil.rmtree(file_path)
    except Exception as e:
      print(f"Failed to delete {file_path}. Reason: {e}")

def initialize_img_dir():
    if os.path.exists(TEMP_IMG_DIR):
        delete_all_files(TEMP_IMG_DIR)
    else:
       os.mkdir(TEMP_IMG_DIR)

def add_img_to_summary(pl):
   global img_files_counter
   pl.savefig(f"{TEMP_IMG_DIR}/_{img_files_counter}.png")
   img_files_counter += 1
   pl.clf()

def generate_img_summary(rows, cols):
    image_paths = [f"{TEMP_IMG_DIR}/_{i}.png" for i in range(img_files_counter)]

    images = [Image.open(path) for path in image_paths]

    if not images:
        raise ValueError("No images provided.")

    width, height = images[0].size
    grid_image = Image.new('RGB', (cols * width, rows * height))

    for index, img in enumerate(images):
        row = index // cols
        col = index % cols
        grid_image.paste(img, (col * width, row * height))

    grid_image.save("./calibration_summary_result.png")

    grid_image.show()


if __name__ == "__main__":
    if "--pretty" in sys.argv:
        rs = []
        with open("eegdata.csv", "r") as file:
            cont = csv.reader(file)
            ctr = 0
            for row_ in cont:
                ctr += 1
                if ctr == 4:
                   break
                row = row_[:200]
                rs.append(list(zip(range(len(row)),[float(_) for _ in row])))
        input_brainwaves_og = rs
        xy_pairs_og = []
        offset = 30*(random()-0.5)
        for row in rs:
           xy_pairs_og.append([])
           for pair in row:
              xy_pairs_og[-1].append([pair[0], pair[1]+offset])
              offset += 3*(random()-0.5)
    elif "--test" in sys.argv:
        xy_pairs_og, input_brainwaves_og = [
                [[1, 2], [2, 4], [3, 6], [4, 5]],
                [[1, 1], [2, 9], [3, 6], [4, 4]],
                [[1, 4], [2, 4], [3, 4], [4, 3]]
            ], [
                [[1, 3], [2, 4], [3, 5], [4, 4]],
                [[1, 2], [2, 8], [3, 9], [4, 6]],
                [[1, 3], [2, 4], [3, 5], [4, 3]]
            ]
    else:
        xy_pairs_og, input_brainwaves_og = main_read_write(return_input_brainwaves=True)

    xy_pairs = deepcopy(xy_pairs_og)
    input_brainwaves = deepcopy(input_brainwaves_og)

    # xy_pairs -- [[[x1, y1], [x2, y2], ...](channel1), [[x1, y1], [x2, y2], ...](channel2), ...]
    # STEP 1: remove the x-values

    rem_x = lambda arr: [[pair[1] for pair in channel] for channel in arr]
    def extract_vals_from_brainwaveholder(holder):
        return [bw.to_values_array() for bw in holder]
    
    def transform_array(arr, target_len=500, drop_rows=3):
        # if arr.shape != (1368, 24):
        #     raise ValueError(f"Expected input shape (1368, 24), got {arr.shape}")

        # Step 1: Transpose to shape (24, 1368)
        transposed = arr.T  # shape (24, 1368)

        # Step 2: Interpolate each row to 500 points
        x_original = np.linspace(0, 1, transposed.shape[1])
        x_target = np.linspace(0, 1, target_len)

        resampled = np.array([
            np.interp(x_target, x_original, row)
            for row in transposed
        ])  # shape (24, 500)

        # Step 3: Drop last 3 rows → shape (21, 500)
        trimmed = resampled[:-drop_rows, :]

        # Step 4: Transpose to final shape (500, 21)
        final_result = trimmed.T

        return final_result  # shape (500, 21)

    print("XYXYYXYYX", input_brainwaves)
    xy_pairs = rem_x(xy_pairs)
    input_brainwaves = extract_vals_from_brainwaveholder(input_brainwaves)

    # xy_pairs -- [[y1, y2, ...](channel1), [y1, y2, ...](channel2), ...]
    # STEP 2: convert to numpy array

    xy_pairs = np.array(xy_pairs)
    input_brainwaves = np.array(input_brainwaves)

    # STEP 3: rename based on math

    B = xy_pairs
    A = input_brainwaves

    # STEP 4: calculate transformation matrix

    Bp = np.linalg.pinv(B)

    T = np.dot(A, transform_array(Bp))

    # STEP 5: calculate calibrated brainwave

    Z = np.dot(T, A)
    # print(Z)

    # STEP 6: test the calibration

    B_approx = np.dot(np.linalg.pinv(T), A)
    # A_approx = np.dot(T, B) TEMP COMMENTED
    # print(B_approx, "\n", A_approx)

    # STEP 7: add x-values back in (actually unnecessary)

    Z_lst = Z.tolist()
    for i_channel in range(len(Z_lst)):
        for i_pair in range(len(Z_lst[i_channel])):
            Z_lst[i_channel][i_pair] = [input_brainwaves_og[i_channel][i_pair].get_time(), Z_lst[i_channel][i_pair]]

    # STEP 8: save data to csv

    print("Saving data...", Z.tolist())
    pd.DataFrame(Z.tolist()).to_csv("CALIBRATED_DATA.csv", header=False, index=False)

    # STEP 9: plot

    if "--plot" in sys.argv:
        initialize_img_dir()
        for i_channel in range(len(Z_lst)):
            plt.plot([pair.get_time() for pair in input_brainwaves_og[i_channel]], [pair.get_val() for pair in input_brainwaves_og[i_channel]], color='blue', label="original brainwave")
            plt.plot([pair[0] for pair in xy_pairs_og[i_channel]], [pair[1] for pair in xy_pairs_og[i_channel]], color='red', label="distorted brainwave")
            plt.plot([pair[0] for pair in Z_lst[i_channel]], [pair[1] for pair in Z_lst[i_channel]], color='green', label="calibrated brainwave")
            plt.plot([pair[0] for pair in Z_lst[i_channel]], B_approx.tolist()[i_channel], color='pink', label="simulated distorted calibrated brainwave")
            plt.title(f"Brainwave Channel #{i_channel+1} -- Calibration")
            plt.legend()
            add_img_to_summary(plt)
        generate_img_summary(1, len(input_brainwaves_og))