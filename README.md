# Impulse Excitation Resonance Tester (IET)

A low-cost mechatronics data acquisition and digital signal processing (DSP) system that measures the natural resonant frequency of solid metal objects using the **Impulse Excitation Technique (IET)**. Built with a piezoelectric disc, an Arduino Uno, and a Python FFT analyzer.

---

## System Architecture

1. **Mechanical Probe:** A piezoelectric ceramic (PZT) disc bonded flat to a sanded ₹10 coin (acting as a rigid acoustic impedance-matching anvil) and mounted to an epoxy-bonded handle.
2. **Analog Protection Circuit:** A parallel **1 MΩ bleeder resistor** (drains ambient noise and prevents floating pins) and a **5.1 V Zener diode** (clamps high-voltage impact spikes to protect the Arduino ADC).
3. **High-Speed Data Acquisition (Arduino Uno):** Monitors `A0` for an impulse spike above threshold (`250`), records a `500 ms` free-vibration ring-down window with `100 µs` stabilization delays, and streams raw ADC counts at `115200` baud.
4. **Digital Signal Processing (Python):** Self-calibrates the sampling rate ($F_s = N / T$), removes DC offset, computes the Real Fast Fourier Transform (`rfft`), applies a **200 Hz digital high-pass filter** to reject low-frequency sensor bounce, and extracts the dominant metallic resonance peak.

### Wiring Diagram

![Arduino Wiring Diagram](docs/arduino_sketch.png)

---

## Repository Structure

```text
iet-resonance-tester/
├── firmware/
│   └── impulse_acquisition/
│       └── impulse_acquisition.ino   # Arduino impulse-triggered DAQ sketch
├── analysis/
│   ├── fft_analysis.py               # Serial reader, high-pass filter & FFT plotter
│   └── requirements.txt              # Python dependencies
└── docs/
    ├── arduino_sketch.png            # Breadboard & protection circuit schematic
    └── fft_result.png         # Sample time- and frequency-domain capture
