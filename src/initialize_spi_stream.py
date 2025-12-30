# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
# SPDX-License-Identifier: MIT
import sys

if "--non-board" not in sys.argv:
    import busio
    import digitalio
    import board
    import adafruit_mcp3xxx.mcp3008 as MCP
    from adafruit_mcp3xxx.analog_in import AnalogIn
import time

def initialize_spi():
    if "--non-board" in sys.argv: return
    global spi, cs1, cs2, cs3, mcp1, mcp2, mcp3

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

def read_spi_one_cycle():
    ret = []
    k = 0
    for i, mcp in enumerate([mcp1, mcp2, mcp3]):
        ret.append([])
        for j, channel_obj in enumerate([MCP.P0, MCP.P1, MCP.P2, MCP.P3, MCP.P4, MCP.P5, MCP.P6, MCP.P7]):
            # create an analog input channel on pin 0
            chan = AnalogIn(mcp, channel_obj)

            ret[-1].append({"id": k, "value": chan.value, "voltage": chan.voltage})
            k += 1

            # print(f"{i}.{j}: Raw ADC Value: ", chan.value)
            # print(f"{i}.{j}: ADC Voltage: " + str(chan.voltage) + "V")

    # print("-------")
    # time.sleep(sleep_dur)

    return ret