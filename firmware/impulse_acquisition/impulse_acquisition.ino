// --- MECHATRONICS VIBRATION SENSOR: IMPULSE ACQUISITION ---

const int piezoPin = A0;      
const int threshold = 250;    // Trigger sensitivity (0-1023) to ignore room noise
const int captureTime = 500;  // Recording window in milliseconds

void setup() {
  Serial.begin(115200); 
}

void loop() {
  int liveValue = analogRead(piezoPin);

  // STEP 1: Trigger on physical impact
  if (liveValue >= threshold) {
    unsigned long startTime = millis();

    // STEP 2: Record free vibration ring-down for 500ms
    while (millis() - startTime < captureTime) {
      Serial.println(analogRead(piezoPin));
      delayMicroseconds(100); 
    }

    // STEP 3: Send end marker to Python
    Serial.println("END_OF_IMPACT");

    // STEP 4: Cooldown before re-arming
    delay(2000); 
  }
}