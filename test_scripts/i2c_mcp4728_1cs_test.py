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
cs1 = Chip(mcp4728)

if __name__ == "__main__":
    cs1.set_channels(65535, int(65535/2), int(65535/4), 0)

    time.sleep(5)

    cs1.set_channels(0, 0, 0, 0)

# mcp4728.save_settings() # save the current values to the eeprom,making them the default on power up