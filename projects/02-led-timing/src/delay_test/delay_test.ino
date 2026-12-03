// Toggle D13 (PB01) once per delay so the scope can time the delay.
// High time on the scope = one delay + the loop's own overhead.
// Change ONLY the marked line for each row of the results table.

#define LED_MASK (1u << 1)  // PB01 = D13

void setup() {
    PORT->Group[1].DIRSET.reg = LED_MASK;  // PB01 as output
}

void loop() {
    PORT->Group[1].OUTTGL.reg = LED_MASK;  // flip D13
    delayMicroseconds(10);                 // <-- change per row (delete for the "no delay" floor)
}
