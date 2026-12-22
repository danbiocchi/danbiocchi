<p align="center">
  <img alt="Animated banner: a small figure and a giant fragmented face exchanging light. Lines: Rust for machines that move. Local first. Small attack surface. Tested before I call it done. Teaching robots to think but not overthink. Physics doesn't accept pull requests. Undefined behaviour is still behaviour. Every dependency is a stranger in your build. The cloud is someone else's failure mode. Gravity is the final integration test. A Kalman filter is hope with error bars. Sensors lie. Fuse them anyway. Fail loud. Recover quiet. Determinism is a gift to your future self. Latency is a budget. Spend it on purpose." src="assets/animated-hero.svg" width="100%">
</p>

## Manifesto

I don't trust code I can't read, machines I can't see, or dependencies nobody chose on purpose.

### Engineering doctrine

1. **Small attack surface.** Reuse what's already installed. New software comes from a well-maintained official source, gets pinned to a version, and has to earn its place.
2. **Working beats claimed.** I run it before I say it works. If I haven't tested it, I say so.
3. **Numbers over adjectives.** If I say something got faster, the benchmark is in the repo and you can run it yourself.
4. **Delete what you replace.** Git keeps the history, so the working tree doesn't need old versions and scratch files lying around.
5. **Own the stack when it's practical.** I run models, image generation and inference on my own hardware whenever I can. Cloud is for when the job needs it, with the cost and failure modes in view.
6. **Delegate the typing, keep the judgment.** I brief coding agents clearly, check what they hand back, and own the result.

### What's on the bench

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/bench-dark.svg">
    <img alt="Graph of what I'm building, with dots moving from sender to receiver. Colmi smart rings: colmi-ring-firmware sends a patched image to the R09 and R12 rings, the rings send readings to RingLab on Android and to colmi-ring-tools on a PC, and the firmware findings tell RingLab which readings the stock firmware makes up. Home server: hermes-vcc-engine gives Hermes Agent its compacted context, and a llama.cpp router sends answers to Hermes and to Lookout. ComfyUI, on the same two Pascal GPUs, tells the router to unload before an image job and sends its images to AI Gallery. Hermes calls the apps on Home Hub, opens pull requests on Transmute every night, and delivers Lookout's finds to Discord. Control Room sends uptime alerts to Discord. The Pi-hole sends its DNS log to Loom, Loom sends back device names, and Pi Fleet sends the Pi-hole commands. Smart Hub controls and reads Govee devices. 3D Modeller sends print jobs to a Bambu P1S and gets status and camera frames back. The hub also runs The Deck, Transcribe, Lead Radar and Benchbook. A 4v4 tactics game posts its devlog to Discord. Also on the bench: airborne-oxide, Attendex, OxidizedOasis and a Rust VPN." src="assets/bench-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/danbiocchi/colmi-ring-firmware"><img alt="colmi-ring-firmware" src="https://img.shields.io/badge/colmi--ring--firmware-firmware-7A3FD1?style=for-the-badge"></a>
  <a href="https://github.com/danbiocchi/colmi-ring-app"><img alt="RingLab" src="https://img.shields.io/badge/RingLab-Android-7A3FD1?style=for-the-badge&logo=android&logoColor=white"></a>
  <a href="https://github.com/danbiocchi/colmi-ring-tools"><img alt="colmi-ring-tools" src="https://img.shields.io/badge/colmi--ring--tools-PC_sync-7A3FD1?style=for-the-badge&logo=python&logoColor=white"></a>
  <br>
  <a href="https://github.com/danbiocchi/hermes-vcc-engine"><img alt="hermes-vcc-engine" src="https://img.shields.io/badge/hermes--vcc--engine-compaction-6E56CF?style=for-the-badge"></a>
  <a href="https://github.com/danbiocchi/airborne-oxide"><img alt="airborne-oxide" src="https://img.shields.io/badge/airborne--oxide-drones-000000?style=for-the-badge&logo=rust&logoColor=white"></a>
  <a href="https://github.com/danbiocchi/Attendex"><img alt="Attendex" src="https://img.shields.io/badge/Attendex-live_demo-3178C6?style=for-the-badge&logo=typescript&logoColor=white"></a>
</p>

### Worth a closer look

- **Colmi smart rings.** When a measurement fails, the stock R09 firmware stores a random number in a believable range. The stock firmware on both the R09 and the R12 lets anyone nearby read and write the ring's memory while no phone is connected. I reverse engineered the two rings, and [colmi-ring-firmware](https://github.com/danbiocchi/colmi-ring-firmware) builds patched firmware from the vendor's own file: it closes most of the security holes on both, and the R09 stores a real value or nothing. [RingLab](https://github.com/danbiocchi/colmi-ring-app) is the Android app, which marks each number with how far to trust it. [colmi-ring-tools](https://github.com/danbiocchi/colmi-ring-tools) syncs a ring to a SQLite file on a PC.
- **[hermes-vcc-engine](https://github.com/danbiocchi/hermes-vcc-engine).** When a Hermes Agent conversation fills its context window, the stock compactor asks the model to summarize it, which takes about 8 minutes on a local model. My engine does it in 0.05 seconds with no model call, and the agent remembers more afterwards: it gets 91% of follow-up questions right, against 76% after the stock compactor and 87% with the untouched transcript. It's listed in the official Hermes plugin catalog and has 48 stars.
- **[airborne-oxide](https://github.com/danbiocchi/airborne-oxide).** Flight software for drones, in Rust. A deterministic simulator runs much faster than real time, and a hard real-time flight core for STM32 already flies a simulated quad through lost radio, lost GPS, a dead IMU and a lost motor. Any logged flight replays through the core bit for bit. In the simulator it passed its first benchmark gate against ArduCopter 4.7.2, on the second run: none of its 380 failure flights ended in a crash or a fly-away, against 60 of 380 for ArduCopter.
- **A 4v4 tactics game** where all eight players plan in the same 20 seconds, then the turn plays out in four fixed phases. TypeScript, Three.js and Node, 650+ commits so far, with a Discord community I run. The repo stays private until it's ready to play.
- **Loom**, network defence for my house. Every connection is drawn as a thread from its place on Earth, through the network that owns it, to the device it reached. It reads the Pi-hole's DNS log and the firewall log, and it never draws a number it didn't measure.
- **Lookout** watches feeds and web pages for opportunities, prices and rewards. A local model reads each find into an eligibility card, and the ones worth a look go to Discord.
- **Lead Radar** pulls about 92,000 building permits from a municipal open data API and posts a digest to Discord.
- **[Attendex](https://danbiocchi.github.io/Attendex/)**, a clickable prototype for a school board rule that teachers take attendance at every transition in the day. If a student goes missing, the principal's screen raises the alert straight away. The live demo works best with two tabs open side by side.

### Stack

![Rust](https://img.shields.io/badge/Rust-000000?style=for-the-badge&logo=rust&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Node.js](https://img.shields.io/badge/Node.js-5FA04E?style=for-the-badge&logo=nodedotjs&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-000000?style=for-the-badge&logo=threedotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![STM32](https://img.shields.io/badge/STM32-03234B?style=for-the-badge&logo=stmicroelectronics&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Raspberry Pi](https://img.shields.io/badge/Raspberry_Pi-A22846?style=for-the-badge&logo=raspberrypi&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![llama.cpp](https://img.shields.io/badge/llama.cpp-111111?style=for-the-badge)
![Hermes Agent](https://img.shields.io/badge/Hermes_Agent-6E56CF?style=for-the-badge)

Pinned repos are right below.

<!-- Contact links go here when you want them public. -->
