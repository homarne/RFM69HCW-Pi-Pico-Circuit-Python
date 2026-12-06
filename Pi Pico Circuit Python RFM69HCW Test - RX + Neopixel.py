# SPDX-FileCopyrightText: 2026 Thomas Barnes
# SPDX-License-Identifier: MIT

import time
import board
import busio

#neopixel setup
import neopixel_spi as neopixel
from rainbowio import colorwheel

NUM_PIXELS = 8
PIXEL_ORDER = neopixel.GRB
COLORS = (0xFF0000, 0x00FF00, 0x0000FF)
DELAY = 0.1

spi_neo = busio.SPI(clock=board.GP10, MOSI=board.GP11, MISO=board.GP8)

pixels = neopixel.NeoPixel_SPI(
    spi_neo, NUM_PIXELS, pixel_order=PIXEL_ORDER, auto_write=False, brightness=0.3
)

# Radio setup
import digitalio
import adafruit_rfm69

# Define radio parameters.
RADIO_FREQ_MHZ = 915.0  # Frequency of the radio in Mhz. Must match your
# module! Can be a value like 915.0, 433.0, etc.

# Initialize SPI bus.
spi_radio = busio.SPI(clock=board.GP18, MOSI=board.GP19, MISO=board.GP16)
CS = digitalio.DigitalInOut(board.GP17)
RESET = digitalio.DigitalInOut(board.GP20)

# Initialze RFM radio
rfm69 = adafruit_rfm69.RFM69(spi_radio, CS, RESET, RADIO_FREQ_MHZ)

# Print out some chip state:
print(f"Temperature: {rfm69.temperature}C")
print(f"Frequency: {rfm69.frequency_mhz}mhz")
print(f"Bit rate: {rfm69.bitrate / 1000}kbit/s")
print(f"Frequency deviation: {rfm69.frequency_deviation}hz")

# Run once, after configuring the radio and checking chip state (which idles radio).
rfm69.listen()

# RX Globals
packet_text = ""
rx_poll_count = 0
rx_receive_count = 0
rx_packet_count = 0
rx_error_count = 0
next_rx_report = time.monotonic() + 5.0

def check_rx():
    global packet_text
    global rx_poll_count, rx_receive_count
    global rx_packet_count, rx_error_count

    rx_poll_count += 1
    if not rfm69.payload_ready():
        return

    rx_receive_count += 1
    packet = rfm69.receive(timeout=0, keep_listening=True)
    if packet is None:
        return

    rx_packet_count += 1
    try:
        packet_text = str(packet, "ascii")
    except UnicodeError as error:  #NOTE: CircuitPython does not define the more specific UnicodeDecodeError subclass
        rx_error_count += 1
        packet_text = ""
        led.value = False
        print("Decode error:", error)
        return

    led.value = True
    #print("Received:", packet_text)

def print_rx_stats():
    print(
        "Polls:", rx_poll_count,
        "| Receive calls:", rx_receive_count,
        "| Packets:", rx_packet_count,
        "| Decode errors:", rx_error_count,
        "| Last packet received:", packet_text
    )
    
def check_rx_stats_update():
    global next_rx_report

    now = time.monotonic()
    if now >= next_rx_report:
        next_rx_report = now + 5.0
        print_rx_stats()
        
    
# Onboard LED 
led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT


# Simple Neopixel loop
# Based on https://learn.adafruit.com/getting-started-with-raspberry-pi-pico-circuitpython/neopixel-leds
# while True:
#     for color in COLORS:
#         for i in range(NUM_PIXELS):
#             pixels[i] = color
#             pixels.show()
#             time.sleep(DELAY)
#             pixels.fill(0)
            
            
# Complex Neopixel loop
# Based on https://learn.adafruit.com/circuitpython-essentials/circuitpython-neopixel           
def color_chase(color, wait):
    for i in range(num_pixels):
        pixels[i] = color
        time.sleep(wait)
        pixels.show()
    time.sleep(0.5)


def rainbow_cycle(wait):
    for j in range(255):
        for i in range(num_pixels):
            rc_index = (i * 256 // num_pixels) + j
            pixels[i] = colorwheel(rc_index & 255)
        pixels.show()
        time.sleep(wait)
        
def rainbow_cycle_poll_rx(wait):
    for j in range(255):
        for i in range(num_pixels):
            rc_index = (i * 256 // num_pixels) + j
            pixels[i] = colorwheel(rc_index & 255)
        pixels.show()
        check_rx()
        time.sleep(wait)
                 
RED = (255, 0, 0)
YELLOW = (255, 150, 0)
GREEN = (0, 255, 0)
CYAN = (0, 255, 255)
BLUE = (0, 0, 255)
PURPLE = (180, 0, 255)

num_pixels = NUM_PIXELS

while True:
    FILL = False
    CHASE = False
    CYCLE = True
    
    if FILL:
        FILL_TIME = .25
        pixels.fill(RED)
        pixels.show()
        # Increase or decrease to change the speed of the solid color change.
        time.sleep(FILL_TIME)
        check_rx()
        pixels.fill(GREEN)
        pixels.show()
        time.sleep(FILL_TIME)
        check_rx()
        pixels.fill(BLUE)
        pixels.show()
        time.sleep(FILL_TIME)
        check_rx()
#
    if CHASE:
        CHASE_TIME = 0.02
        color_chase(RED, CHASE_TIME)  # Increase the number to slow down the color chase
        check_rx()
        color_chase(YELLOW, CHASE_TIME)
        check_rx()
        color_chase(GREEN, CHASE_TIME)
        check_rx()
        color_chase(CYAN, CHASE_TIME)
        check_rx()
        color_chase(BLUE, CHASE_TIME)
        check_rx()
        color_chase(PURPLE, CHASE_TIME)
        check_rx()
    
    if CYCLE:
        rainbow_cycle_poll_rx(0)  # Increase the number to slow down the rainbow
        #check_rx()
    
    check_rx_stats_update()
    #print('Received: {0}'.format(packet_text))
    
