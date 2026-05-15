import socket
import serial

class Ethernet():
    def __init__(self):
        self.sock_connection = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send_data(self,ip_details,message):
        data = str(message)
        self.sock_connection.sendto(data.encode(),(ip_details[0],ip_details[1]))

class SerialComm():
    def __init__(self):
        self.rx_data = 0

    def connect_to(self,device):
        self.connection = serial.Serial(device[1],device[2])
        print(f"Connection established to {device[0]}")

    def send_data(self,data):
        self.connection.write((str(data)+'\n').encode())
    
    def recieve_data(self):
        while True:
            if self.connection.in_waiting:
                data = self.connection.readline().decode('utf-8',errors='ignore')

                return data
                
            