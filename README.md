# PedalPad

Use your phone as a wireless controller for Hill Climb Racing on Windows. The game runs on your PC, so you can duplicate the display to a TV while keeping the pedals on your phone.

**[Download PedalPad-v4.exe for Windows x64](https://github.com/VyshnavReddyPinreddy/pedalpad/releases/download/v4.0.0/PedalPad-v4.exe)** · [SHA-256 checksum](https://github.com/VyshnavReddyPinreddy/pedalpad/releases/download/v4.0.0/SHA256.txt)

## Quick start

1. Connect your Windows PC and phone to the same trusted Wi-Fi.
2. Open `PedalPad-v4.exe` and keep its console open. Python is included. If Windows Firewall prompts you, allow access on private networks only.
3. Scan the QR code with your phone and open the link in your browser. Turn the phone sideways.
4. Select the game window. When the phone shows **Ready**, use the arrows to navigate and **Enter / Continue** to select. Hold **Brake** or **Gas** to drive. **Full screen** expands the controller in supported browsers. Press **Ctrl+C** in the PC console to stop.

The executable is unsigned. The default controls use the arrow keys. For A and D, run `.\PedalPad-v4.exe --ad` from PowerShell in the download folder.

## Run from source

Install [Python 3.10+](https://www.python.org/downloads/windows/), extract the repository and run `START_WINDOWS.bat` or `START_AD.bat`. The Python dependencies are bundled.

## How it works

The phone sends pedal states and menu key presses over a local WebSocket. Python uses Windows SendInput while the active window title contains “Hill Climb”. Pedals release when the connection drops or updates stop for 550 ms.

“ENTER sent by laptop” confirms Windows accepted the simulated key. The game may still ignore it on some screens.

Keep the pairing link private. Traffic is unencrypted, so use a trusted network and avoid port forwarding. See [troubleshooting](README.txt) for connection and keyboard issues.
