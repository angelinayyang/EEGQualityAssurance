# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
# SPDX-License-Identifier: MIT

# This example shows using two TSL2491 light sensors attached to TCA9548A channels 0 and 1.
# Use with other I2C sensors would be similar.
import time
import board
import adafruit_tca9548a

import adafruit_mcp4728

class Chip(object):
    def __init__(self, mcp4728_obj):
        self.mcp4728 = mcp4728_obj
        self.current_vals = [0] * 4
        self.set_channels(*self.current_vals)

    def set_channels(self, *vals):
        objs = [self.mcp4728.channel_a, self.mcp4728.channel_b, self.mcp4728.channel_c, self.mcp4728.channel_d]
        
        if len(vals) != 4:
            raise Exception(f"Vals length != 4: {vals}")
        
        for i in range(4):
            if self.current_vals[i] != vals[i]:
                objs[i].value = vals[i] # Voltage = VDD
                self.current_vals[i] = vals[i]

# Create I2C bus as normal
i2c = board.I2C()  # uses board.SCL and board.SDA
# Create the TCA9548A object and give it the I2C bus
tca = adafruit_tca9548a.TCA9548A(i2c)
# i2c = board.STEMMA_I2C()  # For using the built-in STEMMA QT connector on a microcontroller

# for i in range(8):
#     if tca[i].try_lock():
#         print(f"Scanning TCA channel {i}...")
#         devices = tca[i].scan()
#         print(f"Found devices on channel {i}: {[hex(dev) for dev in devices]}")
#         tca[i].unlock()

time.sleep(0.1)
mcp4728_1 = adafruit_mcp4728.MCP4728(tca[0])
cs1_1 = Chip(mcp4728_1)

time.sleep(0.1)
mcp4728_2 = adafruit_mcp4728.MCP4728(tca[1])
cs1_2 = Chip(mcp4728_2)

if __name__ == "__main__":
    cs1_1.set_channels(65535, int(65535/2), int(65535/4), 0)

    cs1_2.set_channels(0, int(65535/4), int(65535/2), 65535)

    time.sleep(5)

    cs1_1.set_channels(0, 0, 0, 0)
    cs1_2.set_channels(0, 0, 0, 0)

