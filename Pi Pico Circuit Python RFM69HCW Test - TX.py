# SPDX-FileCopyrightText: 2021 Thomas Barnes
#
# SPDX-License-Identifier: MIT

import time
import board
import digitalio
import busio

import adafruit_rfm69

# Define radio parameters.
RADIO_FREQ_MHZ = 915.0  # Frequency of the radio in Mhz. Must match your
# module! Can be a value like 915.0, 433.0, etc.

# Initialize SPI bus.
spi = busio.SPI(clock=board.GP18, MOSI=board.GP19, MISO=board.GP16)
CS = digitalio.DigitalInOut(board.GP17)
RESET = digitalio.DigitalInOut(board.GP20)

# Initialze RFM radio
rfm69 = adafruit_rfm69.RFM69(spi, CS, RESET, RADIO_FREQ_MHZ)

# Print out some chip state:
print(f"Temperature: {rfm69.temperature}C")
print(f"Frequency: {rfm69.frequency_mhz}mhz")
print(f"Bit rate: {rfm69.bitrate / 1000}kbit/s")
print(f"Frequency deviation: {rfm69.frequency_deviation}hz")

# Blink Onboard LED 
led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT

# Transmit loop 
while True:
    led.value = not led.value
    if led.value is True:
        rfm69.send('Hello world!')
        time.sleep(.1)
    else:
        time.sleep(1)
    
# Receive loop
# while True:
#     packet = rfm69.receive(timeout=0)  # Return immediately if no packet is available (i.e. wait 0 for packet)
#     if packet is None:
#         print("No packet received")
#         led.value = False
#     else:
#         packet_text = str(packet, 'ascii')
#         print('Received: {0}'.format(packet_text))
#         led.value = True
#         time.sleep(.1)