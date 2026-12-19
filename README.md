# PedalPad

Use your phone as a wireless brake and accelerator for Hill Climb Racing on Windows. The game runs on your PC, so you can duplicate the display to a TV while keeping the pedals on your phone.

**[Download PedalPad.exe for Windows x64](https://github.com/VyshnavReddyPinreddy/pedalpad/releases/download/v1.0.1/PedalPad.exe)** · [SHA-256 checksum](https://github.com/VyshnavReddyPinreddy/pedalpad/releases/download/v1.0.1/SHA256.txt)

## Quick start

1. Connect your Windows PC and phone to the same trusted Wi-Fi.
2. Open `PedalPad.exe` and keep its console open. Python is included. If Windows Firewall prompts you, allow access on private networks only.
3. Scan the QR code with your phone and open the link in your browser. Turn the phone sideways.
4. Start a race on your PC. When the phone shows **Ready**, hold **Brake** or **Gas**. Press **Ctrl+C** in the PC console to stop.

The executable is unsigned. The default controls use the arrow keys. For A and D, run `.\PedalPad.exe --ad` from PowerShell in the download folder.

## Run from source

Install [Python 3.10+](https://www.python.org/downloads/windows/), extract the repository and run `START_WINDOWS.bat` or `START_AD.bat`. The Python dependencies are bundled.

## How it works

The phone sends pedal states over a local WebSocket. Python uses Windows SendInput while the active window title contains “Hill Climb”. Pedals release when the connection drops or updates stop for 550 ms.

Keep the pairing link private. Traffic is unencrypted, so use a trusted network and avoid port forwarding. See [troubleshooting](README.txt) for connection and keyboard issues.
