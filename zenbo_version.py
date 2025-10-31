import serial, time

def build_version_request(enable=True):
    """Build a Request Extra Info packet (0x09)."""
    payload = bytearray([0x09, 0x01, 0x1F if enable else 0x00])  # request all info
    packet = bytearray([0xAA, 0x55, len(payload)]) + payload

    checksum = 0
    for b in packet[2:]:  # exclude AA 55
        checksum ^= b
    packet.append(checksum)
    return packet

def send_and_measure(serial_port="/dev/ttyACM0", baudrate=115200):
    cmd = build_version_request(True)

    with serial.Serial(serial_port, baudrate, timeout=2) as ser:
        print(f"Sending: {cmd.hex(' ')}")

        start_time = time.time()
        ser.write(cmd)

        # Read feedback
        response = ser.read(64)
        elapsed = (time.time() - start_time) * 1000

        if response:
            print(f"Response received in {elapsed:.1f} ms")
            print(f"Response data: {response.hex(' ')}")
        else:
            print(f"No response received (waited {elapsed:.1f} ms)")

if __name__ == "__main__":
    send_and_measure("/dev/ttyACM0")
