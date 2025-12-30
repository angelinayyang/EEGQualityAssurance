from brainwave import Brainwave, BrainwaveHolder, Timestep, MultiChannelTimestep
import matplotlib.pyplot as plt
import threading, time, itertools
import initialize_spi_stream
import sys
import pandas as pd
if "--non-board" not in sys.argv:
    import RPi.GPIO as GPIO
    # from rpi_hardware_pwm import HardwarePWM
    import analog_output
    output_cs = [analog_output.cs1_1, analog_output.cs1_2, analog_output.cs1_3, analog_output.cs1_4, analog_output.cs1_5, analog_output.cs1_6]

NUM_CHANNELS = 21

# normalize a voltage value based on the max and min microvolts in the dataset
def normalize_voltage(volts):
    return (volts - MIN_MICROVOLTS) / (MAX_MICROVOLTS - MIN_MICROVOLTS)

# load pre-calibration generated brainwave
def load_brainwave_data(filename=('./eegdata.csv' if '--calibrated' not in sys.argv else './CALIBRATED_DATA.csv')):
    global MAX_MICROVOLTS, MIN_MICROVOLTS

    # only import select channels (rows) from generated brainwave data
    specific_rows = list(range(NUM_CHANNELS))

    # imports data based on desired rows
    data = pd.read_csv(filename, skiprows=lambda x: x not in specific_rows, header=None)
    
    # define max and min microvolts from imported dataset
    MAX_MICROVOLTS = data.max().max()
    MIN_MICROVOLTS = data.min().min()
    print(f"Dataset Max Microvolts: {MAX_MICROVOLTS}; Min Microvolts: {MIN_MICROVOLTS}")
    
    # normalize data based on min and max volts to allow for scaling to the desired output voltage range
    data = data.apply(lambda x: normalize_voltage(x))

    return data


if "--freq-hz" in sys.argv:
    freq_hz = int(sys.argv[sys.argv.index('--freq-hz')+1])
else:
    freq_hz = 50

if "--smooth" in sys.argv:
    smooth_graph = True
else:
    smooth_graph = False

if "--smooth-len" in sys.argv:
    smooth_len = int(sys.argv[sys.argv.index('--smooth-len')+1])
else:
    smooth_len = 5

print(f"FREQ_HZ: {freq_hz}Hz; SMOOTH_GRAPH: {smooth_graph}; SMOOTH_LEN: {smooth_len}")

# GPIO.setmode(GPIO.BCM)  # Use BCM pin numbering
# GPIO.setup(14, GPIO.OUT)  # Set pin 18 as output
# analog_output_1 = GPIO.PWM(14, freq_hz)  # Create a PWM object on pin 18 with 50Hz frequency
# analog_output_1.start(0) 


ns_to_sec = lambda ns: ns / (10**9)

def write_simultaneous_analog_outputs(pins, timesteps):
    # pins is a list of ints that represent the channels to write on, timesteps is a list of Timestep objects
    vals = [_.val for _ in timesteps] 
    if len(pins) != len(vals):
        raise Exception(f"Pins and vals lengths don't match: {pins}, {vals}")

    print(f"Simultaneously writing to pins=({pins}), vals=({vals})")

    vals += [0]*3
    print(vals)
    for i in range((len(pins) // 4) + 1):
        if "--non-board" not in sys.argv:
            output_cs[i].set_channels(*[65535 * vals[_ + i*4] for _ in range(4)])
        else:
            print(f"output_cs[{i}].set_channels({', '.join([str(65535 * vals[_ + i*4]) for _ in range(4)])})")

    # simultaneously write analog output to each pin with value val

def generate_analog_brainwaves():
    raw_data = load_brainwave_data()
    return BrainwaveHolder([Brainwave(__, [Timestep(raw_data.iloc[__][_], _) for _ in range(len(list(raw_data.iloc[__])))]) for __ in range(NUM_CHANNELS)]) # return list<Brainwave>

def read_next_analog():
    vals = initialize_spi_stream.read_spi_one_cycle()
    return vals
    #return "1|1.1|2|1|2|1|2|1|2|1|2|1|2|1|2|1|2|1|2|1|2|1|2" # FORMAT: unique id (int)|time (float)|val1|val2|...|val21

OUTPUT_VAL = None
STOP_FLAG = False
def read_serial_json():
    global OUTPUT_VAL
    initialize_spi_stream.initialize_spi()
    read_vals = []
    prev_id = None
    original_time = time.perf_counter_ns()
    while True:
        raw_inp = read_next_analog()

        new_time = time.perf_counter_ns()

        # NEW CODE, NOT YET TESTED, TODO
        read_vals.append(MultiChannelTimestep({
            _['id']: Timestep(int(_['voltage']), new_time - original_time) for _ in list(itertools.chain(*raw_inp))
        }))

        if STOP_FLAG:
            OUTPUT_VAL = read_vals
            break

def begin_output_tracker():
    print("Beginning output tracker") # begin async recording analog inputs for each channel
    t = threading.Thread(target=read_serial_json)
    t.start()
    return t

def end_output_tracker(thread):
    global STOP_FLAG
    STOP_FLAG = True
    start_time = time.time()
    while thread.is_alive():
        if time.time() - start_time > 10:
            raise Exception("Thread killing timed out")
    print("Ended output tracker") # end async recording analog inputs for each channel

def get_recorded_brainwaves():
    return OUTPUT_VAL #BrainwaveHolder([Brainwave(__, [Timestep(20 - _*2, _) for _ in range(10)]) for __ in range(NUM_CHANNELS)]) # return list<Brainwave>

def output_tracker(func):  
    def inner_f(*args, **kwargs):  
        t = begin_output_tracker() 
        func(*args, **kwargs)
        end_output_tracker(t)
        return get_recorded_brainwaves()
    return inner_f 

# def apply_expected_distortion(brainwaves): # WITH AI APPROACH, DONT EVEN NEED THIS
#     return brainwaves # need to write calibration code

def delay_for(time_amount):
    time.sleep(time_amount);print(f"Delaying for {time_amount}") # actually delay

@output_tracker
def simulate_brainwaves(brainwaves):
    # timestep_gap = brainwaves.get_timestep_gap()
    for multi_channel_timestep, timestep_gap in zip(brainwaves.iterate_brainwaves(), brainwaves.get_timestep_gaps()):
        channels = multi_channel_timestep.get_channel_list()
        write_simultaneous_analog_outputs(channels, multi_channel_timestep.get_channels(channels))
        delay_for(timestep_gap)

def smooth_pwm(x, y):
    y_ = [None] * len(y)
    for i in range(len(y)):
        cropped_y = y[max(0, i-((smooth_len-1)//2)):min(len(y)-1, i+((smooth_len-1)//2))]
        y_[i] = sum(cropped_y) / len(cropped_y)
    return x, y_

def main_read_write(return_input_brainwaves=False):
    brainwaves = generate_analog_brainwaves()

    recorded_brainwaves = MultiChannelTimestep.to_brainwave_holder(simulate_brainwaves(brainwaves))
    print(recorded_brainwaves.brainwaves)
    # expected_brainwaves = apply_expected_distortion(brainwaves) # REALLY COOL THING IS WITH THE AI APPROACH WE DONT EVEN NEED THIS

    xy_pairs = []
    for i in range(len(recorded_brainwaves)):
        x, y = recorded_brainwaves[i].to_timestep_array(), recorded_brainwaves[i].to_values_array()
        if smooth_graph:
            x, y = smooth_pwm(x, y)
        plt.plot(x, y)
        plt.title(f"One Channel Analog Input, Output Frequency={freq_hz}Hz, Smooth={smooth_len}")
        plt.savefig(f"result_{i}.png")
        xy_pairs.append(zip(x, y))

    if return_input_brainwaves:
        return xy_pairs, brainwaves
    return xy_pairs