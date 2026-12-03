# Eras cellular network simulator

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
