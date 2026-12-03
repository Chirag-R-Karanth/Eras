function profiles = eras_profiles()
%ERAS_PROFILES Representative inputs matching simulate.py.
generation = ["1G"; "2G"; "3G"; "4G"; "5G"; "6G"];
technology = ["Analog voice"; "GSM/GPRS"; "UMTS/HSPA"; "LTE"; "NR"; ...
    "IMT-2030 scenario"];
bandwidth_hz = [30e3; 200e3; 5e6; 20e6; 100e6; 400e6];
bits_per_symbol = [0; 1; 2; 4; 6; 8];
payload_fraction = [0; 0.285; 0.7; 0.75; 0.8; 0.8];
fixed_delay_ms = [0; 250; 100; 25; 8; 2];
profiles = table(generation, technology, bandwidth_hz, bits_per_symbol, ...
    payload_fraction, fixed_delay_ms);
end
