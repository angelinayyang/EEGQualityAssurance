# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
# SPDX-License-Identifier: MIT

import busio
import digitalio
import board
import adafruit_mcp3xxx.mcp3008 as MCP
from adafruit_mcp3xxx.analog_in import AnalogIn
import time
import board, time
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

i2c = board.I2C() # need to Specifcy bus?  # uses board.SCL and board.SDA
mcp4728 =  adafruit_mcp4728.MCP4728(i2c)
cs1_ = Chip(mcp4728)


# mcp4728.save_settings() # save the current values to the eeprom,making them the default on power up

# create the spi bus
spi = busio.SPI(clock=board.SCK, MISO=board.MISO, MOSI=board.MOSI)

# create the cs (chip select)
cs1 = digitalio.DigitalInOut(board.D5)

# create the cs (chip select)
cs2 = digitalio.DigitalInOut(board.D6)

# create the cs (chip select)
cs3 = digitalio.DigitalInOut(board.D13)

# create the mcp object
mcp1 = MCP.MCP3008(spi, cs1)

# create the mcp object
mcp2 = MCP.MCP3008(spi, cs2)

# create the mcp object
mcp3 = MCP.MCP3008(spi, cs3)


if __name__ == "__main__":
    while True:
        last_chan = None
        for i, mcp in enumerate([mcp1, mcp2, mcp3]):
            for j, channel_obj in enumerate([MCP.P0, MCP.P1, MCP.P2, MCP.P3, MCP.P4, MCP.P5, MCP.P6, MCP.P7]):
                # create an analog input channel on pin 0
                chan = AnalogIn(mcp, channel_obj)
                last_chan = chan

                print(f"{i}.{j}: Raw ADC Value: ", chan.value)
                print(f"{i}.{j}: ADC Voltage: " + str(chan.voltage) + "V")

        cs1_.set_channels(*[last_chan.value]*4)

        print("-------")
        time.sleep(1)