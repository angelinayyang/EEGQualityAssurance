import numpy as np
import pandas as pd
import sys, os, shutil, csv
from copy import deepcopy
import matplotlib.pyplot as plt
from PIL import Image
from random import random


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


def gen_plts():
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

    xy_pairs = deepcopy(xy_pairs_og)
    input_brainwaves = deepcopy(input_brainwaves_og)

    # xy_pairs -- [[[x1, y1], [x2, y2], ...](channel1), [[x1, y1], [x2, y2], ...](channel2), ...]
    # STEP 1: remove the x-values

    rem_x = lambda arr: [[pair[1] for pair in channel] for channel in arr]
    xy_pairs = rem_x(xy_pairs)
    input_brainwaves = rem_x(input_brainwaves)

    # xy_pairs -- [[y1, y2, ...](channel1), [y1, y2, ...](channel2), ...]
    # STEP 2: convert to numpy array

    xy_pairs = np.array(xy_pairs)
    input_brainwaves = np.array(input_brainwaves)

    # STEP 3: rename based on math

    B = xy_pairs
    A = input_brainwaves

    # STEP 4: calculate transformation matrix

    Bp = np.linalg.pinv(B)

    T = np.dot(A, Bp)

    # STEP 5: calculate calibrated brainwave

    Z = np.dot(T, A)
    # print(Z)

    # STEP 6: test the calibration

    B_approx = np.dot(np.linalg.inv(T), A)
    A_approx = np.dot(T, B)
    # print(B_approx, "\n", A_approx)

    # STEP 7: add x-values back in (actually unnecessary)

    Z_lst = Z.tolist()
    for i_channel in range(len(Z_lst)):
        for i_pair in range(len(Z_lst[i_channel])):
            Z_lst[i_channel][i_pair] = [input_brainwaves_og[i_channel][i_pair][0], Z_lst[i_channel][i_pair]]

    # STEP 8: save data to csv

    print("Saving data...", Z.tolist())
    pd.DataFrame(Z.tolist()).to_csv("CALIBRATED_DATA.csv", header=False, index=False)

    # STEP 9: plot
    plts = []
    for i_channel in range(len(Z_lst)):
        fig = plt.Figure(figsize=(6, 4), dpi=100, facecolor="#2c2c3c")
        ax = fig.add_subplot(111)
        ax.plot([pair[0] for pair in input_brainwaves_og[i_channel]], [pair[1] for pair in input_brainwaves_og[i_channel]], color='blue', label="original brainwave")
        ax.plot([pair[0] for pair in xy_pairs_og[i_channel]], [pair[1] for pair in xy_pairs_og[i_channel]], color='red', label="distorted brainwave")
        ax.plot([pair[0] for pair in Z_lst[i_channel]], [pair[1] for pair in Z_lst[i_channel]], color='green', label="calibrated brainwave")
        ax.plot([pair[0] for pair in Z_lst[i_channel]], B_approx.tolist()[i_channel], color='pink', label="simulated distorted calibrated brainwave")
        ax.set_title(f"Brainwave Channel #{i_channel+1} -- Calibration", color="white")
        ax.tick_params(axis='x', colors="white")
        ax.tick_params(axis='y', colors="white")
        ax.legend(prop={'size': 8})
        fig.tight_layout()
        plts.append(fig)
    return plts
    # plts = []

    # for i_channel in range(len(Z_lst)):
    #     plt.plot([pair[0] for pair in input_brainwaves_og[i_channel]], [pair[1] for pair in input_brainwaves_og[i_channel]], color='blue', label="original brainwave")
    #     plt.plot([pair[0] for pair in xy_pairs_og[i_channel]], [pair[1] for pair in xy_pairs_og[i_channel]], color='red', label="distorted brainwave")
    #     plt.plot([pair[0] for pair in Z_lst[i_channel]], [pair[1] for pair in Z_lst[i_channel]], color='green', label="calibrated brainwave")
    #     plt.plot([pair[0] for pair in Z_lst[i_channel]], B_approx.tolist()[i_channel], color='pink', label="simulated distorted calibrated brainwave")
    #     plt.title(f"Brainwave Channel #{i_channel+1} -- Calibration")
    #     plt.legend()
    #     plts.append(plt)
    # return plts