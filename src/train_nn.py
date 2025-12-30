import numpy as np
import os, pickle, shutil, sys
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.model_selection import train_test_split
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report
from keras.optimizers import Adam
from keras.callbacks import EarlyStopping
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense
from tensorflow.keras.callbacks import ModelCheckpoint
from termcolor import colored
from PIL import Image
from llama_int import print_results

TEMP_IMG_DIR = "./img_temp"
img_files_counter = 0

SPEC_TRAIN_COUNTER = 0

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

    grid_image.save("./summary_result.png")

    grid_image.show()

def print_rainbow_text(text):
    colors = ["red", "yellow", "green", "cyan", "blue", "magenta"]
    for i, char in enumerate(text):
        color = colors[i % len(colors)]
        print(colored(char, color), end="")
    print()

##########

def train_specialist_generalist(y_values_list, labels_list, feature_labels_list, overall_labels, model_checkpoint_save="model_save", DONT_SHOW=False):
    models = []
    accs = []
    j = 0
    for y_val, lab, feat in zip(y_values_list, labels_list, feature_labels_list):
        print(y_val, lab, feat)
        j += 1
        print_rainbow_text(f"Training specialist model #{j}...")
        m, acc = train_model_spec(y_val, lab, feat, model_checkpoint_save=model_checkpoint_save, DONT_SHOW=DONT_SHOW)
        models.append(m)
        accs.append(acc)
    
    res_spec = []
    # NOW LOOP THROUGH EACH Y VALUE LIST SIMULTANEOUSLY AND TAKE THE NN OUTPUTS AND GENERATE A NEW DATASET FOR TRAINING THE OVERAL MODEL (+ LLM)
    for item_l in list(zip(*y_values_list)):
        res_spec.append([])
        for i, m in list(zip(item_l, models)):
            # with open("temp.obj", "wb") as file: pickle.dump(m, file);quit()
            res = np.argmax(m.predict(np.array([i])), axis=1)[0]
            res_spec[-1].append(res)

    feeder_model, acc = train_model_gen(res_spec, overall_labels, ["N/A"]*len(res_spec), DONT_SHOW=DONT_SHOW)
    with open("feeder_model.obj", "wb") as file: pickle.dump(feeder_model, file)

    return {"specialists": models, "feeder": feeder_model, "accuracy": {"specialists": accs, "feeder": acc}}

## TRAIN THE GENERALIST DISCREET INPUT MODEL
def train_model_gen(y_values, labels, feature_labels, model_checkpoint_save="model_save", DONT_SHOW=False):
    """
    Train a neural network with grid search over hyperparameters and visualize the decision boundary.

    Parameters:
        y_values (list or np.array): Input feature vectors.
        labels (list or np.array): Discrete labels corresponding to the inputs.
        feature_labels (list): List of feature names (used for labeling plot axes).
        model_checkpoint_save (str): Filename prefix for saving model checkpoints.
        DONT_SHOW (bool): If True, the plot is not displayed.

    Returns:
        best_model: The trained Keras model with the best (highest validation) accuracy.
    """
    # Convert input lists to numpy arrays
    X = np.array(y_values)
    y = np.array(labels)
    
    # Create a train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Initialize grid search variables
    best_accuracy = -np.inf
    best_model = None
    best_param = None

    # Grid search over hyperparameters
    for learning_rate in [0.04]:  # You can try multiple values, e.g., [0.004, 0.006, 0.008]
        for batch_size in [16]:   # You can try multiple values, e.g., [16, 32]
            for hidden_size in [64, 128]:  # You can try multiple values, e.g., [64, 128, 256, 512, 1000]
                # Define the NN architecture
                model = Sequential([
                    Dense(16, activation='relu', input_shape=(X_train.shape[1],)),
                    Dense(hidden_size, activation='relu'),
                    Dense(hidden_size, activation='relu'),
                    Dense(hidden_size, activation='relu'),
                    Dense(len(set(labels)), activation='softmax')
                ])
                
                # Compile the model
                model.compile(optimizer=Adam(learning_rate=learning_rate),
                              loss='sparse_categorical_crossentropy',
                              metrics=['accuracy'])
                
                # Set up callbacks for checkpointing and early stopping
                checkpoint = ModelCheckpoint(f'{model_checkpoint_save}.keras',
                                             save_best_only=True,
                                             monitor='val_loss',
                                             mode='min')
                early_stopping = EarlyStopping(monitor='val_loss',
                                               patience=30,
                                               restore_best_weights=True)
                
                # Train the model (using a validation split from the training data)
                history = model.fit(X_train, y_train, epochs=20, validation_split=0.2,
                                    callbacks=[checkpoint, early_stopping],
                                    batch_size=batch_size, verbose=('--verbose' in sys.argv))
                
                # Evaluate the model on the training data (you might also check on the validation set)
                val_loss, val_accuracy = model.evaluate(X_train, y_train, verbose=('--verbose' in sys.argv))
                print(f"Learning Rate: {learning_rate}, Batch Size: {batch_size}, Hidden Size: {hidden_size} -> "
                      f"Validation Accuracy: {val_accuracy * 100:.2f}%")
                
                # Save the model if it is the best so far
                if val_accuracy > best_accuracy:
                    best_accuracy = val_accuracy
                    best_model = model
                    best_param = (learning_rate, batch_size, hidden_size)
    
    # Evaluate the best model on the test data (data not seen during training)
    test_loss, test_accuracy = best_model.evaluate(X_test, y_test, verbose=('--verbose' in sys.argv))
    print(f"Best Model Test Accuracy: {test_accuracy * 100:.2f}%")
    print(f"Best Parameters: Learning Rate={best_param[0]}, Batch Size={best_param[1]}, Hidden Size={best_param[2]}")
    
    # Save the best model
    best_model.save("./trained/feeder.keras")
    
    # Visualization: plot decision boundaries (only valid if there are at least 2 features)
    if not DONT_SHOW:
        if X_train.shape[1] < 2:
            print("Visualization requires at least 2 features. Skipping plot.")
        else:
            # Set step size for mesh grid
            h = 0.01
            x_min, x_max = X_train[:, 0].min() - 1, X_train[:, 0].max() + 1
            y_min, y_max = X_train[:, 1].min() - 1, X_train[:, 1].max() + 1
            xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
                                 np.arange(y_min, y_max, h))
            
            # Prepare grid points for prediction
            grid_points = np.c_[xx.ravel(), yy.ravel()]
            # If there are more than 2 features, fix additional features to their mean values.
            if X_train.shape[1] > 2:
                mean_vals = np.mean(X_train[:, 2:], axis=0)
                grid_points = np.hstack([grid_points, np.tile(mean_vals, (grid_points.shape[0], 1))])
            
            # Predict the label for each point in the grid
            Z = best_model.predict(grid_points)
            Z = np.argmax(Z, axis=1)
            Z = Z.reshape(xx.shape)
            
            # Create the plot
            plt.figure(figsize=(10, 8))
            plt.contourf(xx, yy, Z, alpha=0.5, cmap=plt.cm.coolwarm)
            
            # Scatter plot of the training data
            plt.scatter(X_train[:, 0], X_train[:, 1], c=y_train, edgecolor='k', s=20)
            plt.xlabel(feature_labels[0] if len(feature_labels) > 0 else "Feature 1")
            plt.ylabel(feature_labels[1] if len(feature_labels) > 1 else "Feature 2")
            plt.title(f"GENERALIST: NN Trained [optimal: lr={best_param[0]}, batch={best_param[1]}, hidden={best_param[2]}], "
                      f"Accuracy={test_accuracy * 100:.2f}%")
            plt.colorbar()
            add_img_to_summary(plt)
    
    return best_model, test_accuracy

## TRAIN THE NORMAL NEURAL NETWORK FEATURE EXTRACTION
# train the nn, run gridsearch, and visualize in plot
def train_model_spec(y_values, labels, feature_labels, model_checkpoint_save="model_save", DONT_SHOW=False):
    # convert  lists to numpy arrays for easier manipulation
    X = np.array(y_values)
    y = np.array(labels)

    # create train-test-split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    ### NEURAL NETWORK ###

    # initialize grid search variables
    best_accuracy, best_model, best_param = -float('inf'), None, None

    # run grid search algorithm for specified test values
    for learning_rate in [0.01]:#[0.04, 0.004, 0.006, 0.008]:
        for batch_size in [32]:#[16, 32]:
            for hidden_size in [64]:#, 128]:#, 256, 512, 1000]:
                # define nn architecture
                model = Sequential([
                    Dense(16, activation='relu', input_shape=(X_train.shape[1],)),
                    Dense(hidden_size, activation='relu'),
                    Dense(hidden_size, activation='relu'),
                    Dense(hidden_size, activation='relu'),
                    Dense(len(set(labels)), activation='softmax')  
                ])

                # compile the model
                model.compile(optimizer=Adam(learning_rate=learning_rate), loss='sparse_categorical_crossentropy', metrics=['accuracy']) 

                # save the model after every epoch
                checkpoint = ModelCheckpoint(f'{model_checkpoint_save}.keras', save_best_only=True, monitor='val_loss', mode='min')

                # stop if the model converges and stops learning
                early_stopping = EarlyStopping(monitor='val_loss', patience=30, restore_best_weights=True) 

                # train the model
                history = model.fit(X_train, y_train, epochs=20, validation_split=0.2, callbacks=[checkpoint, early_stopping], batch_size=32, verbose=('--verbose' in sys.argv))

                # evaluate the model
                val_loss, val_accuracy = model.evaluate(X_train, y_train, verbose=('--verbose' in sys.argv)) 

                # output the accuracy
                print(f"Validation Accuracy: {val_accuracy * 100:.2f}%")

                # if the model is the best so far, save it
                if val_accuracy > best_accuracy:
                    best_accuracy = val_accuracy
                    best_model = model
                    best_param = (learning_rate, batch_size, hidden_size)

    # evaluate the best model on the test data, not included in the training set
    test_loss, test_accuracy = best_model.evaluate(X_test, y_test, verbose=('--verbose' in sys.argv))

    # output the best model's stats
    print(f"Best Model Test Accuracy: {test_accuracy * 100:.2f}%")
    print(f"Best Parameters: Learning Rate={best_param[0]}, Batch Size={best_param[1]}, Hidden Size={best_param[2]}")

    # save the best model
    global SPEC_TRAIN_COUNTER
    best_model.save(f"./trained/spec_{SPEC_TRAIN_COUNTER}.keras")
    SPEC_TRAIN_COUNTER += 1


    if not DONT_SHOW:
        # visualize the neural network's classification (in a 2D space) by creating a mesh grid and classifying each point
        h = 0.01 # step size
        x_min, x_max = X_train[:, 0].min() - 1, X_train[:, 0].max() + 1
        y_min, y_max = X_train[:, 1].min() - 1, X_train[:, 1].max() + 1

        # create mesh grid
        x_mesh, y_mesh = np.meshgrid(np.arange(x_min, x_max, h), np.arange(y_min, y_max, h))

        # classify each point in the mesh grid using the best model
        grid_points = np.c_[x_mesh.ravel(), y_mesh.ravel()]
        Z = best_model.predict(grid_points)
        Z = np.argmax(Z, axis=1) # convert the confidences to labels
        Z = Z.reshape(x_mesh.shape)

    
        # plot the countours that divide the space where a data point would be classifiedinto each label
        plt.figure(figsize=(10, 8))
        plt.contourf(x_mesh, y_mesh, Z, alpha=0.5, cmap=plt.cm.coolwarm)
        
        # plot the actual training and set data points
        data_points_and_labels = list(zip(y_values, labels))
        plt.scatter(
            [data_point[0][0] for data_point in data_points_and_labels], 
            [data_point[0][1] for data_point in data_points_and_labels], 
            c=[data_point[1] for data_point in data_points_and_labels]
            )
        plt.xlabel(feature_labels[0])
        plt.ylabel(feature_labels[1])
        plt.colorbar()
        plt.title(f"SPECIALIST: NN Trained [optimal: lr={best_param[0]}, batch={best_param[1]}, hidden={best_param[2]}], Accuracy={test_accuracy * 100:.2f}%")
        # plt.show()
        add_img_to_summary(plt)
    return best_model, test_accuracy

def classify_new_result(spec, fed, data):
    """
    Given a list of specialist models, the feeder model, and new data,
    generate predictions. 
    The `data` should be a list of lists: one list per specialist,
    and each inner list contains the samples for that specialist.
    """
    # Assuming all specialists have the same number of samples:
    num_samples = len(data[0])
    predictions = []  # Will hold one prediction vector per sample

    # For each sample index, collect predictions from each specialist
    for i in range(num_samples):
        sample_preds = []
        for m, spec_data in zip(spec, data):
            # Note: spec_data[i] is one sample (a list/array of length 2)
            # Wrap it in an array to make it a batch of 1 sample:
            pred = np.argmax(m.predict(np.array([spec_data[i]])), axis=1)[0]
            sample_preds.append(pred)
        predictions.append(sample_preds)
    
    # Convert to numpy array with shape (num_samples, num_specialists)
    predictions = np.array(predictions)
    
    # Now predict with the feeder model; it expects input shape (num_samples, num_specialists)
    feeder_result = fed.predict(predictions)
    
    return {"specialists": predictions, "feeder": feeder_result}


def load_and_classify_all(trained_dir_path, data):
    specs = []
    i = 0
    while True:
        try:
            specs.append(load_model(f"{trained_dir_path}/spec_{i}.keras"))
            i += 1
        except Exception as e:
            print(f"EXPECTED ERROR: {e}")
            break
    fed = load_model(f"{trained_dir_path}/feeder.keras")
    
    return classify_new_result(specs, fed, data)
    

if __name__ == "__main__":
    initialize_img_dir()

    models = train_specialist_generalist(
                    [
                        [
                            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
                        ],
                        [
                            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
                        ],
                        [
                            [2, 0], [2, 0], [2, 0], [3, 3], [4, 4], [5, 5], [6, 6], [7, 7]
                        ],
                        [
                            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
                        ],
                        [
                            [2, 0], [2, 0], [2, 0], [3, 3], [4, 4], [5, 5], [6, 6], [7, 7]
                        ],
                        [
                            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
                        ]
                    ], 
                    [
                        [0, 0, 0, 0, 1, 1, 1, 1],
                        [0, 0, 0, 0, 1, 1, 1, 1],
                        [0, 0, 0, 0, 1, 1, 1, 1],
                        [0, 0, 0, 0, 1, 1, 1, 1],
                        [0, 0, 0, 0, 1, 1, 1, 1],
                        [0, 0, 0, 0, 1, 1, 1, 1]
                    ], 
                    [
                        ["Feature #1", "Feature #2"],
                        ["Feature #1", "Feature #2"],
                        ["Feature #1", "Feature #2"],
                        ["Feature #1", "Feature #2"],
                        ["Feature #1", "Feature #2"],
                        ["Feature #1", "Feature #2"]
                    ],
                    [
                        0, 0, 0, 0, 0, 0, 1, 1
                    ]
            )

    generate_img_summary(2, 4)


    specialists = models['specialists']
    feeder = models['feeder']
    classified_results = classify_new_result(specialists, feeder, [
        [
            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
        ],
        [
            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
        ],
        [
            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
        ],
        [
            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
        ],
        [
            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
        ],
        [
            [0, 0], [1, 0], [2, 0], [3, 2], [4, 3], [5, 3], [6, 3], [7, 3]
        ]
    ])
    el_names = ["Fp1", "Fp2", "F3", "F4", "T5", "T6"]
    el_data_comp = { v: classified_results['specialists'][i] for i, v in enumerate(el_names) }
    el_data_comp['GENERALIST_NN_DIAGNOSIS'] = classified_results['feeder']
    print_results(el_data_comp)