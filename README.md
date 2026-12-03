# Eras cellular network simulator

Start with the [guide to cellular generations and network layers](CELLULAR_ERAS.md) for the history, architecture, and context behind the simulation.

Compare bit error rate (BER), payload data rate, packet goodput, and one-way packet latency across representative 1G–6G cellular profiles. The simulator runs with Python 3.8 or later and uses the standard library.

```sh
python3 simulate.py
python3 simulate.py --generation 5G --ebn0-db 20 --packet-bytes 512
python3 simulate.py --distance-km 10 --trials 250000 --seed 7 --csv > results.csv
```

## How to read the results

- **Modeled BER** uses additive white Gaussian noise (AWGN) with uncoded BPSK/QPSK formulas or a Gray-coded square QAM approximation. Each digital profile uses the same user-specified energy per bit to noise density ratio (Eb/N0). The modulation choices are representative proxies. The QAM approximation is most accurate at moderate to high Eb/N0.
- **Sampled BER** divides simulated bit errors by the number of trials. A value of zero means no sampled bit errors. The random seed makes runs reproducible.
- **Payload data rate** uses nominal bandwidth × bits per symbol × payload fraction as a simplified capacity estimate.
- **Goodput** multiplies payload rate by the probability that every bit in a packet arrives correctly, assuming independent errors and discarding errored packets.
- **One-way latency** adds the profile's assumed fixed network delay, packet serialization time, and radio propagation time. It describes a single transmission attempt.

| Generation | Representative profile | Bandwidth | Modulation proxy | Payload fraction | Fixed delay |
| --- | --- | ---: | --- | ---: | ---: |
| 1G | Analog voice | 30 kHz | Analog | N/A | N/A |
| 2G | GSM/GPRS | 200 kHz | BPSK | 28.5% | 250 ms |
| 3G | UMTS/HSPA | 5 MHz | QPSK | 70% | 100 ms |
| 4G | LTE | 20 MHz | 16-QAM | 75% | 25 ms |
| 5G | NR | 100 MHz | 64-QAM | 80% | 8 ms |
| 6G | IMT-2030 scenario | 400 MHz | 256-QAM | 80% | 2 ms |

1G carries analog voice, so the simulator reports digital BER, packet rate, and packet latency as N/A for that generation. The 6G scenario is hypothetical. The profile values are illustrative assumptions. Real networks add effects such as fading, channel coding, retransmissions, scheduling, congestion, and multiple spatial streams. Increasing distance here adds propagation delay only. Change Eb/N0 separately to explore radio quality.

## MATLAB and Simulink

From the repository root, run these commands in MATLAB R2022a or later.
MATLAB runs the first example on its own. Install Simulink for the block model.

```matlab
addpath('matlab')
results = simulate_eras()
simulinkResults = simulate_eras(Engine="simulink", EbN0dB=20, PacketBytes=512)
writetable(simulinkResults, 'matlab-results.csv')
```

Inspect or save an editable Simulink model with these commands.

```matlab
model = build_eras_model();
open_system(model)
save_system(model, 'eras_link_model.slx')
```

The model evaluates a single link scenario at time zero and exposes BER, payload
rate, goodput, and latency as output ports. Its default scenario is 5G. The
`simulate_eras` runner applies the same block model to all six profiles and
samples bit errors from each modeled BER in MATLAB. The two MATLAB engines use
the same seeded sampler. Python uses a separate random number generator, so its
individual sampled errors can differ. MATLAB represents unavailable 1G metrics
with `NaN`. Keep the repository's `matlab` directory on the MATLAB path when
running the saved model.

## Python animation

This GIF sweeps Eb/N₀ from 2 to 30 dB and radio path length from 0 to 100 km.
The BER cursor marks the current scenario. In the goodput panel, the gray bars
show nominal payload rates and the colored bars show rates after modeled packet
loss. The latency panel responds to the radio path length. All three panels use
logarithmic scales for their metrics.

![Animated BER, data rate, and latency comparison](cellular-metrics.gif)

```sh
python3 -m pip install -r requirements-animation.txt
python3 animate.py
python3 animate.py --packet-bytes 512 --max-distance-km 20 --output short-link.gif
```
