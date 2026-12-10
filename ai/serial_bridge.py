import serial
import sys
import json
import time

PORT = "/dev/cu.usbserial-GT4I3RM4"
BAUD = 115200

try:
    with serial.Serial(PORT, BAUD, timeout=1) as ser:

        print(
            "USB Serial connected",
            file=sys.stderr,
            flush=True
        )

        time.sleep(2)
        ser.reset_input_buffer()

        while True:
            line = ser.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            if not line:
                continue

            try:
                data = json.loads(line)

                required = [
                    "ax", "ay", "az",
                    "gx", "gy", "gz", "seq"
                ]

                if all(k in data for k in required):
                    print(
                        json.dumps(data),
                        flush=True
                    )

            except (ValueError, TypeError):
                continue

except KeyboardInterrupt:
    pass

except serial.SerialException as e:
    print(f"Serial error: {e}", file=sys.stderr)
    sys.exit(1)