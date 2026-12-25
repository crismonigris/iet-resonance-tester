import serial
import numpy as np
import matplotlib.pyplot as plt

# --- SETUP ---
arduino_port = 'COM3'  # Verify this matches your Arduino IDE port
baud_rate = 115200
capture_time_seconds = 0.5 

print(f"Connecting to Arduino on {arduino_port}...")
ser = serial.Serial(arduino_port, baud_rate, timeout=1)
print("System Armed! Waiting for impulse strike...")

while True:
    try:
        raw_data = []
        recording = False
        
        line = ser.readline().decode('utf-8').strip()
        
        if line.isdigit():
            print("\nImpulse detected! Capturing free vibration...")
            recording = True
            raw_data.append(int(line))
            
            while recording:
                line = ser.readline().decode('utf-8').strip()
                if line == "END_OF_IMPACT":
                    recording = False
                elif line.isdigit():
                    raw_data.append(int(line))
            
            # --- SAFETY NET ---
            # Ignore incomplete captures caused by loose wires or ADC latch-up
            if len(raw_data) < 500:
                print(f"HARDWARE GLITCH: Only received {len(raw_data)} points.")
                print("The impact disrupted the Arduino. Check wires or tap slightly softer.")
                continue
                
            print(f"Capture complete. Received {len(raw_data)} data points.")
            
            # --- SIGNAL PROCESSING ---
            Fs = len(raw_data) / capture_time_seconds
            signal = np.array(raw_data)
            signal = signal - np.mean(signal)  # Remove DC offset
            
            fft_values = np.fft.rfft(signal)
            fft_frequencies = np.fft.rfftfreq(len(signal), 1/Fs)
            fft_magnitude = np.abs(fft_values)
            
            # HIGH-PASS FILTER: Ignore the first 100 buckets (~0 Hz to 200 Hz)
            # Bypasses low-frequency sensor bounce to isolate metallic ringing
            peak_index = np.argmax(fft_magnitude[100:]) + 100
            natural_frequency = fft_frequencies[peak_index]
            
            print(f">>> DOMINANT NATURAL FREQUENCY: {natural_frequency:.2f} Hz <<<")
            
            # --- PLOTTING ---
            plt.figure(figsize=(10, 6))
            
            plt.subplot(2, 1, 1)
            time_axis = np.linspace(0, capture_time_seconds, len(signal))
            plt.plot(time_axis, signal, color='blue')
            plt.title("Time Domain: Impact & Ring-down")
            plt.ylabel("Voltage (Raw)")
            plt.grid(True)
            
            plt.subplot(2, 1, 2)
            plt.plot(fft_frequencies, fft_magnitude, color='red')
            plt.plot(natural_frequency, fft_magnitude[peak_index], "ko", markersize=8) 
            plt.annotate(f"{natural_frequency:.1f} Hz", 
                         (natural_frequency, fft_magnitude[peak_index]),
                         xytext=(10, 10), textcoords='offset points', fontsize=12, weight='bold')
            plt.title("Frequency Domain: Fast Fourier Transform")
            plt.xlabel("Frequency (Hz)")
            plt.ylabel("Magnitude")
            plt.xlim(0, Fs/2) 
            plt.grid(True)
            
            plt.tight_layout()
            plt.show()
            
            print("\nWaiting for next impulse...")

    except KeyboardInterrupt:
        print("\nClosing connection.")
        ser.close()
        break
    except Exception as e:
        print(f"\nERROR: {e}")