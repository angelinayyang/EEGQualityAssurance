#!/bin/bash
source ../venv/bin/activate
export DISPLAY=:0

read -p "Please enter the electrode numbers (comma-separated, no spaces): " electrodes
python main.py --calibrated --electrodes "$electrodes"