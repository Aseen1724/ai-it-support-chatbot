# Hardware & Peripheral Troubleshooting Runbook

## Overview
Covers corporate-issued laptops (MacBook Pro, ThinkPad/Dell Latitude), docking stations, external monitors, and peripherals.

## Laptop Won't Power On or Battery Draining Rapidly
1. Confirm the USB-C charger is connected to a primary Thunderbolt/PD port and the wall outlet has power.
2. Perform a hard power reset: hold the power button for 15 seconds, release, wait 5 seconds, and press power again.
3. Check battery health in System Settings (macOS) or `powercfg /batteryreport` (Windows).

## External Monitor / Docking Station Not Detecting Display
1. Disconnect all cables from the dock, power-cycle the dock for 10 seconds, and reconnect.
2. Connect the monitor directly to the laptop's HDMI/USB-C port to rule out a faulty dock cable.
3. Check display arrangement settings (`Win + P` on Windows, System Settings > Displays on macOS).

## Laptop Overheating, Loud Fan, or Severe Lag
1. Open Task Manager (Windows) or Activity Monitor (macOS) to identify runaway CPU/RAM processes.
2. Ensure air vents are unobstructed and reboot if uptime exceeds 14 days.

## Physical Damage, Lost Device, or Loaner Request
- **Lost or stolen laptop**: Immediately call the **Security Incident Hotline** (`ext. 9111`) so MDM remote-wipe can be initiated.
- **Liquid spill or cracked screen**: Power off immediately and request a loaner laptop via Hardware Support.

## Escalation Criteria
Escalate to **Desktop / Hardware Support** with a P1/P2 ticket if:
- Device is lost/stolen (immediate P1 security escalation).
- Hardware fails POST/diagnostics, battery is swollen, or replacement hardware is needed.
