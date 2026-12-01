# GPS waypoint following with PID (two-thruster surface vehicle)

Navigation code for a small surface vehicle with two thrusters. A companion computer reads GPS and AHRS
over serial, steers towards each waypoint with two PID loops (heading and distance), and sends
thruster commands over UDP. An operator GUI talks to it over a LoRa radio.

## How it works

1. `sensors.py` reads the GPS (`$GNGGA`) and AHRS (`$PRDID` pitch, roll, heading) in background threads
   and sends the latest readings back to the operator over LoRa every 50 ms.
2. `data_process.py` listens on LoRa for a waypoint list (`WP:[[lat, lon], ...]`) and the commands
   `ARM`, `START` and `STOP`.
3. `main.py` waits for waypoints, then for each one:
   - works out the distance and bearing with the haversine formula (`algorithms.py`)
   - turns on the spot (`LEFT`/`RIGHT`) while the heading error is above 25 degrees
   - drives `FORWARD` while it is more than 2 m away, then moves on to the next waypoint
4. Commands go out as `"<pwm>,<direction>"` over UDP to `192.168.1.50:5005`.
5. `arduino.cpp` is the thruster sketch. It reads the same commands from its serial port, arms the ESCs at 1500 us and mixes `FORWARD`, `REVERSE`,
   `LEFT`, `RIGHT` and `STOP` onto the two thrusters. Rename it to `.ino` to open it in the Arduino IDE.

## Setup

```
pip install -r requirements.txt
python main.py
```

Serial ports, baud rates, PID gains, thresholds, PWM limits and the UDP address are all in `params.py`.

## Known issues

- `PID.store_to_list` creates a new list on every call, so the integral and derivative terms never
  build up and the controller is effectively P-only. Keep a separate error history per loop before
  tuning `ki`/`kd`.
- `SerialComm.recieve_data` busy-waits while no data is waiting.
