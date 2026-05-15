#PID Threshold
angle_threshold = 25 #25 Degrees
distance_threshold = 2 #meters

#Earth Radius
earth_radius = 6371000 #earth radius

#Ethernet Details
ip_address = '192.168.1.50' #ip_address
port = 5005

#pwm limits
min_linear_pwm = 100
max_linear_pwm = 350

min_angular_velocity = -150
max_angular_velocity = 150

limits = [[min_angular_velocity,max_angular_velocity],[min_linear_pwm,max_linear_pwm]]

#COMM and Baud Rate Details

gps_ = ['GPS','/dev/ttyACM0',115200]
ahrs_ = ['AHRS','/dev/ttyUSB0',115200]
lora_ = ['LORA','/dev/ttyUSB1',38400]


#kp,kd,ki
linear_kp = 20
linear_kd = 1
linear_ki = 0

angular_kp = 5
angular_kd = 0
angular_ki = 0

pid_constants = [[angular_kp,angular_kd,angular_ki],[linear_kp,linear_kd,linear_ki]]


#Coordinates
destination_coordinates = [12.946428,80.212103]
init_coordinates = [12.946456,80.212140]

coordinates_ = [init_coordinates,destination_coordinates]


#Navigation_ Profile
square_profile = [[12.947064, 80.212623], [12.947073, 80.212766], [12.946975, 80.212657], [12.947072, 80.212618]]