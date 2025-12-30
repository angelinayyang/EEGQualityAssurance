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
                # print(vals[i],"HHHH")
                objs[i].value = int(vals[i]) # Voltage = VDD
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

time.sleep(0.1)
mcp4728_3 = adafruit_mcp4728.MCP4728(tca[2])
cs1_3 = Chip(mcp4728_3)

time.sleep(0.1)
mcp4728_4 = adafruit_mcp4728.MCP4728(tca[3])
cs1_4 = Chip(mcp4728_4)

time.sleep(0.1)
mcp4728_5 = adafruit_mcp4728.MCP4728(tca[4])
cs1_5 = Chip(mcp4728_5)

time.sleep(0.1)
mcp4728_6 = adafruit_mcp4728.MCP4728(tca[5])
cs1_6 = Chip(mcp4728_6)