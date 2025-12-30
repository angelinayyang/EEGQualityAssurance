import smbus, os  # Import the smbus library for I2C communication

print(os.system("i2cdetect -y 1"))

# Define the I2C bus number and device address
bus = smbus.SMBus(1)  # Usually bus 1 on Raspberry Pi
DEVICE_ADDRESS = 0x20  # Replace with the actual I2C address of your device 

def read_byte(register_address):
    """Reads a single byte from the specified register address on the I2C device."""
    data = bus.read_byte_data(DEVICE_ADDRESS, register_address)
    return data

def write_byte(register_address, data):
    """Writes a single byte to the specified register address on the I2C device."""
    bus.write_byte_data(DEVICE_ADDRESS, register_address, data) 

# Example usage:
# Read a value from register 0x00 on the device
value = read_byte(0x00) 
print("Read value:", value) 

# Write a value to register 0x01 on the device
write_byte(0x01, 0x55) 
