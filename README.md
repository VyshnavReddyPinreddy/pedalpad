# PedalPad

Use your phone as a wireless brake and accelerator for Hill Climb Racing on Windows. The game runs on your PC, so you can duplicate the display to a TV while keeping the pedals on your phone.

## Quick start

1. Install [Python 3.10+](https://www.python.org/downloads/windows/) on Windows. Download and extract this repository or clone it. The Python dependencies are bundled.
2. Connect your PC and phone to the same trusted Wi-Fi network.
3. Run `START_WINDOWS.bat` for the left and right arrow keys, or `START_AD.bat` for A and D. Allow Python on private networks if prompted.
4. Scan the QR code with your phone and open the link in your browser. Turn the phone sideways.
5. Start a race on the PC. When the phone shows **Ready**, hold **Brake** or **Gas**. Press **Ctrl+C** in the PC terminal to stop.

## How it works

The phone sends pedal states over a local WebSocket. Python uses Windows SendInput while the active window title contains “Hill Climb”. Pedals release when the connection drops or updates stop for 550 ms.

Keep the pairing link private. Traffic is unencrypted, so use a trusted network and avoid port forwarding. See [troubleshooting](README.txt) for connection and keyboard issues.
