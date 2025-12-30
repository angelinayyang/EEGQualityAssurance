#!/bin/bash
source ../venv/bin/activate


i=0

while true; do
  read -p "Would you like to add another data sample? If so, what is its name: " label_name

  # Check for "no" or empty input
  if [[ -z "$label_name" || "$label_name" =~ ^([nN][oO]?)$ ]]; then
    echo "Done collecting data."
    break
  fi

  read -p "Which electrode(s)? (comma-separated, no spaces): " electrodes

  # Call the Python script with current index and label name
  python _02_collect_ai.py --$i --label-name "$label_name" --calibrated --electrodes "$electrodes"

  # Increment counter
  ((i++))
done


python _02_collect_ai.py --calibrated