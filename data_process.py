from communication import SerialComm
import params
import ast
import time

class DataProcess():
    def __init__(self):
        self.lora = SerialComm()
        self.lora.connect_to(params.lora_)
        self.waypoints = None
        self.latest_command = None

    def send_through_lora(self,data):
        self.lora.send_data(data)    
        time.sleep(0.05)  

    def process_data(self):
        data = self.lora.recieve_data()
        if not data:
            return None

        data = data.strip()

        if data.startswith('WP:'):
            self.waypoints = ast.literal_eval(data[3:])
            return ('WP', self.waypoints)

        if data in ('ARM', 'START', 'STOP'):
            self.latest_command = data
            return ('CMD', data)

        return None
