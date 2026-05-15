from sensors import SensorData
from algorithms import PID
from communication import Ethernet,SerialComm
import params
from data_process import DataProcess
import threading
import time

    
pid = PID()
ethernet1 = Ethernet()
data_lora = DataProcess()
sensor_data = SensorData(data_lora)
sensor_data.idle_time = 2  
re_coor = None
armed = False
mission_started = False
stop_requested = False
profile = []
current_waypoint_index = 0


ip_details = [params.ip_address,params.port]


coordinates = sensor_data.data_[3]

re_coor = coordinates[:2]

def listen_for_waypoints():
    global profile, armed, mission_started, stop_requested, current_waypoint_index
    while True:
        result = data_lora.process_data()

        if not result:
            continue

        kind, payload = result

        if kind == 'WP':
            profile = payload
            params.square_profile = profile
            current_waypoint_index = 0
            print("Waypoints updated from GUI.")

        elif kind == 'CMD':
            print("Command received:", payload)

            if payload == 'ARM':
                armed = True
                mission_started = False
                stop_requested = False
                ethernet1.send_data(ip_details, "ARM")

            elif payload == 'START':
                if armed and profile:
                    mission_started = True
                    stop_requested = False
                    ethernet1.send_data(ip_details, "START")
                else:
                    print("START ignored: system is not armed or no waypoints loaded.")

            elif payload == 'STOP':
                stop_requested = True
                mission_started = False
                ethernet1.send_data(ip_details, "0,STOP")

threading.Thread(target=listen_for_waypoints, daemon=True).start()

while not profile:
    time.sleep(0.1)

params.square_profile = profile


def send_motor_command(control_output):
    pwm, direction = control_output
    ethernet1.send_data(ip_details, f"{pwm},{direction}")


def stop_vehicle():
    pid.target_reached = True
    ethernet1.send_data(ip_details, "0,STOP")

while True:

    if not sensor_data.data_ready:
        time.sleep(0.01)   # prevent CPU hogging
        continue

    if stop_requested or not mission_started:
        time.sleep(0.05)
        continue

    while current_waypoint_index < len(profile):
        if stop_requested or not mission_started:
            break

        destination_coordinates = profile[current_waypoint_index]
        print(destination_coordinates)
        pid.target_reached = False

        while not pid.target_reached:
            if stop_requested or not mission_started:
                stop_vehicle()
                break

            current_angle = (sensor_data.data_[2] + 180) % 360 -180
            coordinates = sensor_data.data_[3]
            re_coor = coordinates[:2]

            params.coordinates_[0] = re_coor
            params.coordinates_[1] = destination_coordinates

            u_t = pid.move_to_target(params.pid_constants,params.coordinates_,params.limits,current_angle)
            
            if stop_requested or not mission_started:
                stop_vehicle()
                break

            send_motor_command(u_t)

        if stop_requested or not mission_started:
            break

        print("Moved to way point :",profile[current_waypoint_index])
        current_waypoint_index += 1

    if current_waypoint_index >= len(profile) and profile:
        print("Mission completed.")
        mission_started = False
        stop_requested = False
        current_waypoint_index = 0

    time.sleep(0.05)

