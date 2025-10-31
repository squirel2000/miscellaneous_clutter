import serial
import time
import struct

def calculate_checksum(data_packet):
    """Calculates the XOR checksum for the packet."""
    checksum = 0
    for byte in data_packet:
        checksum ^= byte
    return checksum

def construct_neck_position_command(yaw_deg, pitch_deg, move_time_ms):
    """
    Constructs the full byte stream for the Neck Position Control command.
    
    Args:
        yaw_deg (float): Target yaw position in degrees.
        pitch_deg (float): Target pitch position in degrees.
        move_time_ms (int): Time for the movement to complete in milliseconds.
    """
    # 1. Define constants from the protocol
    HEADER_0 = 0xAA
    HEADER_1 = 0x55
    CMD_ID = 0x04  # Neck Position Control

    # 2. Convert high-level inputs to protocol-specific integer values
    # Position unit is 0.1 degrees
    position_yaw_val = int(yaw_deg * 10)
    position_pitch_val = int(pitch_deg * 10)
    
    # Time unit is ms
    time_val = int(move_time_ms)

    # 3. Construct the payload
    # LSB-First is specified, which corresponds to 'little' endian byte order.
    # The 'h' format is for a signed 2-byte integer.
    # The 'H' format is for an unsigned 2-byte integer. We'll use 'h' for position
    # as it can be negative, and 'H' for time.
    
    # Pack data fields into bytes (LSB first)
    pos_yaw_bytes = struct.pack('<h', position_yaw_val)
    pos_pitch_bytes = struct.pack('<h', position_pitch_val)
    time_yaw_bytes = struct.pack('<H', time_val)
    time_pitch_bytes = struct.pack('<H', time_val)

    # Assemble the data part of the sub-payload
    data_bytes = pos_yaw_bytes + pos_pitch_bytes + time_yaw_bytes + time_pitch_bytes
    
    # Construct the full payload (sub-payload)
    payload = bytearray()
    payload.append(CMD_ID)
    payload.append(len(data_bytes)) # This should be 0x08 as per the doc
    payload.extend(data_bytes)
    
    # 4. Construct the main packet to be sent
    main_packet = bytearray()
    main_packet.append(len(payload)) # Main Length
    main_packet.extend(payload)

    # 5. Calculate the checksum
    # Checksum is XOR of [Main Length + Payload]
    checksum = calculate_checksum(main_packet)
    
    # 6. Assemble the final command stream
    final_command = bytearray()
    final_command.append(HEADER_0)
    final_command.append(HEADER_1)
    final_command.extend(main_packet)
    final_command.append(checksum)
    
    return final_command

if __name__ == "__main__":
    # --- Your target values here ---
    TARGET_YAW_DEGREES = 5.0
    TARGET_PITCH_DEGREES = 0.0 # No pitch movement requested
    MOVE_TIME_SECONDS = 3.0
    
    # Note: The protocol document says "Set motor position in degree".
    # This usually implies an ABSOLUTE position, not a relative one.
    # This script will command the neck to go to the absolute position of 5 degrees.
    
    # --- Serial port configuration ---
    # You might need to change this to /dev/ttyACM1, etc.
    # Check with `dmesg | grep tty` after plugging in the device.
    SERIAL_PORT = "/dev/ttyACM0" 
    
    # The baud rate is not specified in the document. 115200 is a common default.
    # Other common values are 9600, 57600. You may need to try them.
    BAUD_RATE = 115200

    # Convert time to milliseconds
    move_time_ms = MOVE_TIME_SECONDS * 1000
    
    # Build the command packet
    command_packet = construct_neck_position_command(
        TARGET_YAW_DEGREES, 
        TARGET_PITCH_DEGREES, 
        move_time_ms
    )

    print(f"Serial Port: {SERIAL_PORT}")
    print(f"Baud Rate:   {BAUD_RATE}")
    print(f"Target Yaw:  {TARGET_YAW_DEGREES}° in {MOVE_TIME_SECONDS}s")
    print(f"Generated Command Packet (Hex): {' '.join(f'{b:02x}' for b in command_packet)}")

    try:
        # The 'with' statement ensures the port is closed automatically
        with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser:
            print("\nSerial port opened successfully.")
            ser.write(command_packet)
            print("Command sent to the device.")
            
            # Optional: Wait for a moment and try to read any response/acknowledgement
            time.sleep(0.1)
            response = ser.read(100) # read up to 100 bytes
            if response:
                print(f"Received response (Hex): {' '.join(f'{b:02x}' for b in response)}")
            else:
                print("No response received.")

    except serial.SerialException as e:
        print(f"\nError: Could not open or use serial port '{SERIAL_PORT}'.")
        print(f"Details: {e}")
        print("Please check the following:")
        print("1. Is the device connected?")
        print("2. Is the port name correct? Try `ls /dev/ttyACM*` or `ls /dev/ttyUSB*`.")
        print("3. Do you have the correct permissions? You may need to run with 'sudo' or add your user to the 'dialout' group:")
        print("   `sudo usermod -a -G dialout $USER` (requires logout/login to take effect).")