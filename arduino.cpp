#include <Servo.h>

Servo thruster1;
Servo thruster2;

#define THRUSTER1_PIN 9
#define THRUSTER2_PIN 10

int BASE = 1500;
int correction_variable = 5;

String receivedData = "";
bool isArmed = false;
bool isRunning = false;

void setup() {
  Serial.begin(115200);

  thruster1.attach(THRUSTER1_PIN);
  thruster2.attach(THRUSTER2_PIN);

  Serial.println("Arming ESC...");

  stopThrusters();

  delay(3000);

  Serial.println("System Armed");
}

void loop() {

  if (Serial.available()) {

    receivedData = Serial.readStringUntil('\n');
    receivedData.trim();

    Serial.print("Received: ");
    Serial.println(receivedData);

    int commaIndex = receivedData.indexOf(',');

    if (receivedData == "ARM") {
      isArmed = true;
      isRunning = false;
      stopThrusters();
      Serial.println("ARMED");
    }
    else if (receivedData == "START") {
      if (isArmed) {
        isRunning = true;
        Serial.println("STARTED");
      }
    }
    else if (receivedData == "STOP") {
      isRunning = false;
      stopThrusters();
      Serial.println("STOPPED");
    }
    else if (commaIndex > 0) {

      int pwm = receivedData.substring(0, commaIndex).toInt();
      String direction = receivedData.substring(commaIndex + 1);

      direction.trim();

      if (!isArmed || !isRunning) {
        stopThrusters();
      }
      else if (direction == "FORWARD") {
        FORWARD(pwm);
      }

      else if (direction == "REVERSE") {
        REVERSE(pwm);
      }

      else if (direction == "LEFT") {
        LEFT(pwm);
      }

      else if (direction == "RIGHT") {
        RIGHT(pwm);
      }

      else if (direction == "STOP") {
        isRunning = false;
        stopThrusters();
      }
    }
  }
}

void stopThrusters() {

  thruster1.writeMicroseconds(BASE);
  thruster2.writeMicroseconds(BASE);

  Serial.println("STOP");
}

void FORWARD(int pwm) {

  int speed = BASE + pwm;

  thruster1.writeMicroseconds(speed);
  thruster2.writeMicroseconds(speed + correction_variable);

  Serial.println("FORWARD");
}

void REVERSE(int pwm) {

  int speed = BASE - pwm;

  thruster1.writeMicroseconds(speed);
  thruster2.writeMicroseconds(speed + correction_variable);

  Serial.println("REVERSE");
}

void LEFT(int pwm) {

  thruster1.writeMicroseconds(BASE + pwm);
  thruster2.writeMicroseconds(BASE - pwm);

  Serial.println("LEFT");
}

void RIGHT(int pwm) {

  thruster1.writeMicroseconds(BASE - pwm);
  thruster2.writeMicroseconds(BASE + pwm);

  Serial.println("RIGHT");
}
