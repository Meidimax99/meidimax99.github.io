---
title: "GDB"
order: 8
experiences:
  - name: "Bachelor’s thesis"
    role: "University of Bamberg"
    when: "2024"
    url: "/bachelor-thesis/"
    details: |
      I debugged the emulator and the operating system running inside it at the same time, with one GDB instance for each. This made it possible to follow a TLB miss from xv6 into QEMU and back.

      Removing the page tables also broke kernel debugging, because GDB could no longer find the code. A single fake page table entry that covers the kernel solved it. The [debugging section](/bachelor-thesis/implementation/) explains both.
  - name: "Antmicro"
    role: "Software Engineering R&D Internship"
    when: "09/2025 – 12/2025"
    details: |
      I debugged concurrency issues in the virtio modules of Zephyr RTOS.
  - name: "Siemens Digital Industries"
    role: "Working Student in Software Development"
    when: "06/2022 – 09/2024"
    details: |
      I worked on debugging tools for CNC machine software and diagnosed memory corruption from binary dumps.
  - name: "reumelv microkernel"
    role: "University project in a team, University of Bamberg"
    when: "2022 – 2023"
    url: "https://github.com/Meidimax99/reumelv"
    details: |
      I used GDB to debug the kernel while it ran in QEMU, for example to track down errors in message passing and scheduling.
---
The GNU debugger. It can stop a running program and inspect its memory and registers, also remotely or inside an emulator.
