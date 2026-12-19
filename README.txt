PEDALPAD 4.0.0  |  Windows 10/11  |  Phone browser

1. Run PedalPad-v4.exe for Windows x64, or use the source instructions below.
   For source only, extract the whole ZIP. Keep vendor, phone.html and pad.py together.
   Requires Python 3.10+ for Windows. If missing, install from
   https://www.python.org/downloads/windows/ and enable Add Python to PATH.
   All libraries needed to run the controller are included. No pip required.

2. Connect the phone and PC to the same trusted home Wi-Fi.
   In a race, check the physical left and right arrows. If those work,
   run the EXE or START_WINDOWS.bat. If A and D work instead, use
   PedalPad-v4.exe --ad or START_AD.bat.
   Run only one launcher. Allow PedalPad or Python on private networks if prompted.
   No administrator rights are required.

3. Keep the terminal open. Use the phone camera to scan the first QR
   on the laptop and open in Chrome or Safari. Or type the complete link
   under the QR, including /# and the code. Each launch creates a new link.
   The 127.0.0.1 dashboard is for the laptop only.

4. Select the actual Hill Climb Racing window. Start a race on the laptop.
   Rotate your phone sideways. Once Ready appears hold GAS or BRAKE.
   The buttons support two fingers. Keep this tab visible and phone awake.
   Use Win+P > Duplicate for your TV. HDMI can reduce screen delay.
   Stop with Ctrl+C in the terminal, then close the controller tab.

Troubleshooting
- No pairing page? Copy the terminal's Pairing page URL to the PC browser.
- Can't connect? Try the other QR codes, check private network permission
  for PedalPad or Python (TCP 8769), avoid guest Wi-Fi, VPNs and client isolation.
  Close other controller tabs and rescan after each restart.
- Select the game message? The active window title must contain Hill Climb
  or HillClimb. Check Alt+Tab. A localized title may not be recognized.
- Ready but no response? Run both apps normally, check the keyboard in
  an active race and try the matching launcher. Some games ignore
  simulated input. Use the arrows and Enter for menus. If Enter has no
  effect, test the physical Enter key on the same screen. If a key sticks after a force quit, tap that physical key.
- Only use on trusted home networks. Local HTTP and WebSocket traffic
  is unencrypted. Keep the QR private, especially when duplicating the TV.
  No port forwarding. The title check limits input by window title only.
  The server releases keys on disconnect or after 550 ms without updates.

Source included. Bundled qrcode and websockets licenses are under vendor.
