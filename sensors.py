from communication import SerialComm
import params
import threading
import time
from data_process import DataProcess


class SensorData():
    def __init__(self, lora_send=None):
        self.gps = GPS(params.gps_)
        self.ahrs = AHRS_Sensor(params.ahrs_)
        self.lora_send = lora_send or DataProcess()
        self.idle_time = 0.05
        self.data_ = [None, None, None, [None, None, None]]
        self.data_ready = False

        threading.Thread(target=self.gps.read_data,daemon=True).start()
        threading.Thread(target=self.ahrs.process_data,daemon=True).start()
        threading.Thread(target=self.data_update,daemon=True).start()
        threading.Thread(target=self.lora_loop,daemon=True).start()

    def data_update(self):
        while True:
            self.data_ = [self.ahrs.pitch,self.ahrs.roll,self.ahrs.heading,[self.gps.latitude,self.gps.longitude,self.gps.no_satellites]]
            if None in self.data_[3]:
                self.data_ready = False
            else:
                self.data_ready = True 
            
            time.sleep(0.05)

    def lora_loop(self):
        while True:
            self.lora_send.send_through_lora(self.data_)
            time.sleep(0.05)
    


class AHRS_Sensor():
    def __init__(self,ahrs_com):
        self.ahrs_com = ahrs_com
        self.ser = SerialComm()
        self.ser.connect_to(self.ahrs_com)
        self.pitch = None
        self.roll = None
        self.heading = None

    def process_data(self):
        
        while True:
            data = self.ser.recieve_data()
            data_str = data.strip()

            if data_str.startswith('$PRDID'):
                parts = data_str.split(',')
                self.pitch = float(parts[1])
                self.roll = float(parts[2])
                self.heading = float(parts[3])


            


class GPS():
    def __init__(self,gps_com):
        self.ser = SerialComm()
        self.ser.connect_to(gps_com)
        self.latitude = None
        self.longitude = None
        self.no_satellites = None

    def read_data(self):
        while True:
            data_str = self.ser.recieve_data()
            if data_str.startswith('$GNGGA'):
                data_str = data_str.split(',')
                latitude_raw = float(data_str[2])
                degrees_lat = int(latitude_raw/100)
                minutes_lat = latitude_raw - (degrees_lat * 100)
                minutes_lat = minutes_lat/60
                self.latitude = round(degrees_lat + minutes_lat,5)
                

                longitude_raw = float(data_str[4])
                degrees_long = int(longitude_raw/100)
                minutes_long = longitude_raw - (degrees_long * 100)
                minutes_long = minutes_long/60
                self.longitude = round(degrees_long + minutes_long,5)

                self.no_satellites = float(data_str[7])

            else:
                self.latitude = self.latitude
                self.longitude = self.longitude
                self.no_satellites = self.no_satellites
