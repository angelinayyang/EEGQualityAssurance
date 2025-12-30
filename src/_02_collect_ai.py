import sys, random, statistics, json, os, pickle
import pandas as pd
import matplotlib.pyplot as plt
from pprint import pprint

class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

if '--calibrated' not in sys.argv:
    print(bcolors.FAIL + "\n---------------------------------------------\n| Warning: not using `--calibrated` data... |\n---------------------------------------------\n" + bcolors.ENDC)

from read_write_main import main_read_write
import train_nn

def extract_features(brainwave_):
    print(f"\n\n\nExtracting features...\n{brainwave}\n...")
    brainwave = brainwave_.to_values_array()
    return [statistics.stdev(brainwave), sum(brainwave)/len(brainwave), min(brainwave[10:-10]), max(brainwave[10:-10])]

def distort(lst, dist_type):
    if dist_type == 0:
        return lst
    elif dist_type == 1:
        i = 0
        while i < len(lst):
            if random.random() < 0.15:
                j = 0
                while random.random() < 0.5:
                    if i + j >= len(lst) - 1: break
                    lst[i+j] += 100*(random.random()-0.5)
                    j += 1
                    i += 1
            i += 1
        return lst
    elif dist_type == 2:
        return [0]*len(lst)
    elif dist_type == 3:
        return [_ / 5 for _ in lst]
    

def repeat_to_fill(lst, l):
    new_lst = []
    for i in lst: new_lst.append(i)
    for i in range(l-len(lst)):
        new_lst.append(lst[i % len(lst)])
    return new_lst

if __name__ == "__main__":
    if "--non-board" not in sys.argv:
        if "--clear-all" in sys.argv:
            os.system("rm stored_features.obj")
        elif "--label-name" in sys.argv:

            zipped_data = main_read_write()

            print(zipped_data)

            data_features_per_label = []

            labels = []
            labels.append(sys.argv[sys.argv.index('--label-name')+1].lower())
            electrode_nums = [int(_) for _ in sys.argv[sys.argv.index("--electrodes")+1].split(",")] # MAYBE HERE BROKEN TODO ###
            data_features = [extract_features(brainwave) for brainwave in repeat_to_fill([zipped_data[_] for _ in electrode_nums], 21)]# FORMAT MAY BE WRONG
            data_features_per_label.append(data_features)

            curr_feat = [[], []]
            if os.path.exists("stored_features.obj"):
                with open("stored_features.obj", "rb") as file:
                    curr_feat = pickle.load(file)
            with open("stored_features.obj", "wb") as f:
                pickle.dump([curr_feat[0] + labels, curr_feat[1] + data_features_per_label], f)
        else:
            with open("stored_features.obj", "rb") as file:
                curr_feat = pickle.load(file)

            print("Training AI - data collection complete...")
            train_nn.initialize_img_dir()

            feature_labels = []
            for i in range(len(curr_feat[1])):
                feature_labels.append(["Std_Dev", "Avg_V", "Min_V", "Max_V"])

            def range_multitime(r, n):
                tr = [] 
                for i in range(n):
                    for j in range(r):
                        tr.append(j)
                return tr   

            overall_labels = range_multitime(len(curr_feat[0]),21)###

            models = train_nn.train_specialist_generalist(
                        curr_feat[1], 
                        curr_feat[0], 
                        feature_labels,
                        overall_labels,
                        DONT_SHOW=True
                )
            
            # train_nn.generate_img_summary(21, 4)

            print(f"----------\n\n\nACCURACY RESULTS SUMMARY: {models['accuracy']}")

            with open("./trained/results_summary.json", "w") as f:
                json.dump(models['accuracy'], f)

        
    else:
        print(bcolors.WARNING + "Warning: generating fake results!" + bcolors.ENDC)

        df = pd.read_csv("./eegdata.csv", header=None)

        NUM_SAMPLE_IT = 100
        
        simulated_results = []
        for k in range(NUM_SAMPLE_IT):###
            for j in range(4):
                simulated_results.append([])
                for i in range(21):
                    simulated_results[-1].append(distort(list(df.iloc[i]), dist_type=j))

        # for dist_type in range(len(simulated_results)):
        #     plt.plot(range(len(simulated_results[dist_type][0])), simulated_results[dist_type][0])
        #     plt.show()

        features_extracted = [[extract_features(b) for b in _] for _ in simulated_results]

        rot_feat = []
        for i in range(len(features_extracted[0])):
            rot_feat.append([])
        for brainwave in features_extracted:
            for i, val in enumerate(brainwave):
                rot_feat[i].append(val)  
            
        train_nn.initialize_img_dir()

        def range_multitime(r, n):
            tr = []
            for i in range(n):
                for j in range(r):
                    tr.append(j)
            return tr   

        ind_labels = []
        for b in range(21):
            ind_labels.append(range_multitime(4,NUM_SAMPLE_IT))###

        feature_labels = []
        for i in range(21):
            feature_labels.append(["Std_Dev", "Avg_V", "Min_V", "Max_V"])

        overall_labels = range_multitime(4,NUM_SAMPLE_IT)###

        # print(rot_feat,"------------",ind_labels,"------------",feature_labels,"------------",overall_labels)

        models = train_nn.train_specialist_generalist(
                    rot_feat, 
                    ind_labels, 
                    feature_labels,
                    overall_labels,
                    DONT_SHOW=True
            )
        
        # train_nn.generate_img_summary(21, 4)

        print(f"----------\n\n\nACCURACY RESULTS SUMMARY: {models['accuracy']}")

        with open("./trained/results_summary.json", "w") as f:
            json.dump(models['accuracy'], f)