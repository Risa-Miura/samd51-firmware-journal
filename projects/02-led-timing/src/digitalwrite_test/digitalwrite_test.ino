// Same 10 us test, but switching the pin with Arduino's digitalWrite().
// Compare its high time with the OUTTGL version to see what digitalWrite costs.
// Delete both delay lines for the "digitalWrite, no delay" floor.

void setup() {
    pinMode(13, OUTPUT);
}

void loop() {
    digitalWrite(13, HIGH);
    delayMicroseconds(10);
    digitalWrite(13, LOW);
    delayMicroseconds(10);
}
