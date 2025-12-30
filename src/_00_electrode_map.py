import analog_output
output_cs = [analog_output.cs1_1, analog_output.cs1_2, analog_output.cs1_3, analog_output.cs1_4, analog_output.cs1_5, analog_output.cs1_6]

for i_ in range(len(output_cs)):
    i = output_cs[i_]
    for j in range(4):
        vals = [0] * 4
        vals[j] = 65535
        i.set_channels(*vals)
        input(f"Electrode {i_ * 4 + j} HIGH - press enter to continue...")
        i.set_channels(*([0]*4))

print("\nNOW FOR INPUT. Please put a 3.3V input into an input electrode...")

import initialize_spi_stream, time
initialize_spi_stream.initialize_spi()

while True:
    red = initialize_spi_stream.read_spi_one_cycle()
    for j in red:
        for i in j:
            if i['voltage'] > 1:
                print(f"That is electrode #{i['id']}!")
    time.sleep(0.5)