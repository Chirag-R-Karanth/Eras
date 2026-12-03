# Cellular networks from 1G to 6G

A cellular network divides a service area into cells and reuses radio spectrum across them. A phone communicates with a nearby base station over the air. The network tracks where the phone is and can hand an active connection to another cell as the phone moves. Each generation changed how the radio carries signals, how the core handles calls or packets, or both.

| Era | Representative systems | Radio access | Core network and services |
| --- | --- | --- | --- |
| 1G | AMPS, NMT, TACS | Analog voice over frequency channels | Circuit-switched voice |
| 2G | GSM, IS-95 | Digital radio using time slots or spreading codes | Digital voice and SMS, with packet data added in systems such as GPRS |
| 3G | UMTS, CDMA2000 | Wideband spread spectrum in UMTS, with faster packet scheduling in HSPA | Packet data alongside circuit-switched voice in typical UMTS deployments |
| 4G | LTE, LTE-Advanced | OFDMA downlink, DFT-spread OFDM uplink, MIMO | Evolved Packet Core, mobile broadband, and IMS voice where deployed |
| 5G | New Radio (NR) | Flexible OFDM, beamforming, and support for diverse frequency bands | LTE core in common non-standalone deployments, 5G Core in standalone deployments |
| 6G | ITU IMT-2030 framework | Candidate radio technologies under development | Proposed capabilities include integrated sensing and communication and more ubiquitous connectivity |

The examples emphasize the GSM → UMTS → LTE → NR path. Other standards and regional deployments followed different paths.

## What changed in each era

### 1G brought mobile voice to a cellular network

In AMPS, an analog FM waveform carried the caller's voice. Frequency-division multiple access (FDMA) assigned different radio channels to simultaneous calls within a cell. A traffic channel stayed assigned during the call, and a switching office connected the call to the telephone network and coordinated handoffs. Analog voice quality can degrade audibly with noise and interference. The analog voice path has no digital payload bits to count for bit error rate (BER), although systems such as AMPS used digital control signaling.

### 2G digitized voice and introduced packet-data upgrades

GSM encoded speech as bits, added error protection, and sent bursts in recurring time slots on a radio carrier. Combining frequency channels and time slots let multiple users share the spectrum. Another 2G family, IS-95, separated users using code-division multiple access (CDMA). GSM initially switched voice calls through a circuit-switched core. GPRS added a packet-switched path so users could share radio capacity as data arrived, and EDGE improved data rates using additional modulation and coding schemes. In the GSM family, the radio access network included base transceiver stations and base station controllers, while the mobile switching center handled circuit-switched calls.

### 3G made mobile packet data more useful

UMTS used wideband CDMA (W-CDMA) on its radio interface. A Node B handled the radio link, and a Radio Network Controller managed functions such as radio resources and mobility. Typical deployments kept circuit-switched voice and used a separate packet domain for internet access. HSPA moved fast packet scheduling and retransmission functions closer to the radio at the Node B. It could adapt transmissions more quickly to changing channel conditions, improving throughput and reducing some radio delays.

### 4G moved ordinary traffic onto an IP packet core

LTE flattened the radio architecture by moving many controller functions into the eNodeB. It divided bandwidth into orthogonal subcarriers and scheduled users on groups of time-frequency resources. OFDMA was used on the downlink, while the uplink used SC-FDMA, a form of DFT-spread OFDM that reduces the handset transmitter's peak power demands. Multiple-input multiple-output (MIMO) could send parallel spatial streams when radio conditions supported them. The Evolved Packet Core (EPC) carried IP traffic. Voice over LTE (VoLTE) used the IP Multimedia Subsystem (IMS) for call control and carried media as packets.

### 5G made radio and core configuration more flexible

NR supports multiple subcarrier spacings, letting deployments choose different symbol durations and slot lengths. Beamforming directs radio energy, and wide channels in suitable bands can increase capacity. These capabilities vary by band and deployment. A common non-standalone option adds NR alongside LTE and uses the LTE EPC. Standalone NR connects to the 5G Core (5GC), which separates functions for access and mobility (AMF), session management (SMF), and user traffic forwarding (UPF). A UPF placed near an application can shorten the network path, and network slices can provide different service characteristics over shared infrastructure. [3GPP NR and NG-RAN overview](https://www.3gpp.org/dynareport/38300.htm) · [3GPP 5G system architecture](https://www.3gpp.org/dynareport/23501.htm)

### 6G is an evolving framework

The ITU's IMT-2030 framework describes six usage scenarios, including immersive communication, ubiquitous connectivity, AI and communication, and integrated sensing and communication. Measuring an object's motion from radio echoes is one example of integrated sensing. The framework guides development of future systems. This repository's 6G bandwidth, modulation, and delay values are scenario assumptions. [ITU-R M.2160](https://www.itu.int/rec/R-REC-M.2160/en)

## How the network is organized

Architecture describes **where** work happens. Protocol layers describe **what** each processing stage does. Control and user planes describe **why** the information is being sent.

```text
Phone (UE)  <-- radio -->  Base station (RAN)  <-- transport -->  Mobile core  -->  Data network
```

- The **user equipment (UE)** runs applications and implements the handset side of the modem and cellular protocols.
- The **radio access network (RAN)** schedules radio resources, manages the radio connection, and participates in handovers. The base station is an eNodeB in LTE and a gNodeB in NR.
- The **transport network** connects radio sites to other network functions, often over fiber or microwave links. Its capacity, queues, and route length contribute to end-to-end performance.
- The **mobile core** authenticates subscribers, manages mobility and sessions, and forwards user traffic toward a data network such as the internet or a private application network.

The **control plane** carries signaling such as registration, authentication, bearer or session setup, and handover coordination. The **user plane** carries content such as voice media, web traffic, and video. For example, when a phone registers on standalone 5G, Non-Access Stratum (NAS) signaling travels via the gNodeB to the AMF. Once a data session is established, the gNodeB sends the user's packets toward the UPF, which forwards them to the data network.

## Radio protocol layers in LTE and NR

Read the table from top to bottom to follow outgoing NR user data from an IP packet toward the antenna. Reception processes the signal in the reverse direction.

| Layer | What it does |
| --- | --- |
| IP and transport | IP addresses and routes packets. TCP can recover lost bytes end to end, while UDP provides datagrams with minimal transport overhead. These protocols sit above the cellular radio stack. |
| SDAP (Service Data Adaptation Protocol) | In NR, maps 5G QoS flows onto data radio bearers. For example, real-time voice and a file download can receive different treatment. LTE uses its own bearer-based QoS architecture. |
| PDCP (Packet Data Convergence Protocol) | Handles sequence numbering, ciphering where configured, optional header compression, and functions such as reordering and duplicate detection. |
| RLC (Radio Link Control) | Segments data to fit transmission opportunities and reassembles it at the receiver. Acknowledged mode can retransmit missing data. |
| MAC (Medium Access Control) | Multiplexes logical channels, works with scheduling grants, and manages hybrid automatic repeat request (HARQ), which combines retransmissions with forward error correction. |
| PHY (Physical layer) | Applies channel coding and modulation, maps symbols onto radio resources, and transmits the waveform. The receiver estimates the channel and decodes the bits. |

On the control plane, **RRC (Radio Resource Control)** configures the radio connection and bearers, collects measurements used for mobility, and carries NAS messages between the phone and RAN for forwarding to the core. RRC operates between the phone and base station. NAS operates between the phone and core. The PHY corresponds broadly to OSI layer 1. MAC, RLC, and PDCP provide link-layer functions, while IP is the network layer. The LTE/NR stack describes these generations specifically. GSM and UMTS used their own stacks. [3GPP LTE overview](https://www.3gpp.org/dynareport/36300.htm) · [3GPP NR and NG-RAN overview](https://www.3gpp.org/dynareport/38300.htm)

## How the evolution appears in the simulator

- **BER is a radio-link metric.** The simulator estimates uncoded BER from modulation and energy per bit relative to noise density (Eb/N₀). Coding, link adaptation, and retransmissions change how often applications encounter packet loss. At the same Eb/N₀ a denser constellation can produce more bit errors even though it carries more bits per symbol.
- **Data rate and goodput measure different things.** The profile's bandwidth, bits per symbol, and payload fraction determine its modeled payload rate. Goodput discounts packets that contain any modeled bit error. Real rates also depend on scheduling, interference, coding, and the number of spatial streams.
- **Latency adds up along the path.** Scheduling, serialization, propagation, processing, queues, and retransmissions may contribute at different points. The simulator adds fixed network delay, serialization, and radio propagation for a single one-way attempt. Network measurements should specify whether they cover the radio link, application path, or a round trip.

Run the [Python, MATLAB, or Simulink examples](README.md) to compare the profiles. The [Python animation](https://github.com/Chirag-R-Karanth/Eras/tree/ani) shows how varying Eb/N₀ and radio path length affects the modeled results.
