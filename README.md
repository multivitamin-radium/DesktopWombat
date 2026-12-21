# DesktopWombat

A small Windows desktop companion that naps at the edge of your screen. Wake it with a hover, pet it, or open a conversation with your own ChatGPT Dot.

**[Download DesktopWombat.exe for Windows x64](https://github.com/multivitamin-radium/DesktopWombat/raw/refs/heads/downloads/DesktopWombat.exe)** · [Download folder](https://github.com/multivitamin-radium/DesktopWombat/tree/downloads)

![Wombat King standing, scratching, rubbing against a stump, nuzzling, jumping and dozing](poses.png)

## Start here

1. Save `DesktopWombat.exe` in a folder you plan to keep and double-click it. The standalone app includes Python and the artwork. It is unsigned and may take a few seconds to start.
2. Look for two paws gripping the edge of your screen. Move the pointer over the wombat and pause briefly to wake it. If a game or video is in full screen, exit full screen first.
3. **Switch to English** by right-clicking the wombat and choosing **切换到 English**. This changes the desktop app only. Choose **Switch to 中文** to switch back.
4. To quit, right-click and choose **Quit Wombat King**. Quit before replacing the executable with a newer version.

You can play with the wombat without signing in. To use the assistant, use Microsoft Edge to sign in to a ChatGPT account that has access to Dots.

## Connect your ChatGPT Dot

**Dots with any name are supported.** The app checks your saved conversation URL before attempting a call.

1. In Edge, open [ChatGPT Dots](https://chatgpt.com/dots), select your Dot and open the conversation you want to use.
2. Press **Ctrl+L**, then **Ctrl+C** to copy the full URL from the address bar. It should look like `https://chatgpt.com/dots/example_123~abc`. Use your own conversation URL. The Dots home page, share links and URLs with query parameters are not accepted.
3. Right-click the wombat, select **Change Dot URL…** (更换 Dot 对话链接…), paste the URL and save.
4. Wake the wombat and click the **chat bubble** on the left. Check that the correct conversation opens. This opens text chat without placing a call.

To switch Dots, save a different URL. To disconnect, clear the field and save.

### Make a voice call

Click **Call Dot** (呼叫大王) when you are ready to start a real call. Keep the new Edge window in front and grant microphone access if prompted. Wait until ChatGPT shows that the call is connected before speaking. Use the web page to confirm tasks, mute the microphone or hang up.

If the call has not started after about 12 seconds, check that you are signed in and looking at the right conversation, then click the phone icon on the page. Switching windows, a different button language or a change to the ChatGPT interface can interrupt automatic dialing. Without Edge, the app tries your default browser and you start the call manually.

## Play and customize

| Action | What happens |
| --- | --- |
| Stroke the head | Cycle through a nuzzle, a peek, a hop and a sleepy nod. |
| Click or stroke the rump | Alternate between a hind-paw scratch and a rub against a stump. |
| Click the body | Hear a short chirp. Toggle **Click sound** in settings. |
| Drag the body | Move the wombat to either edge of the screen. |
| Move the pointer away | The wombat folds away after 3 seconds by default. Choose 1, 3 or 6 seconds in settings. |
| Enter full screen | The wombat hides until you leave full screen. |
| Use the bottom row | Open Google Calendar, ChatGPT schedules or Gmail. |

Right-click to hide the wombat immediately or manage startup at Windows sign-in. Startup is off by default. Settings are saved separately for each Windows user.

## Privacy and permissions

The app saves your conversation URL in `%LOCALAPPDATA%\WombatKing\dot.json`. Keep this file and your real conversation URL out of public issues and screenshots. The download contains no personal Dot configuration or chat history.

The desktop app opens ChatGPT in a browser. It does not record audio, listen for a wake word, read credentials or sync conversations. ChatGPT and your browser handle microphone access. Your Dot and its connected services determine which tasks it can perform.

The bundled `DotWindow.exe` helper uses Windows UI Automation to check a newly opened foreground Edge window against the saved URL. It positions the matching window on top. Only **Call Dot** attempts to activate a single matching call button, once. Close the window to dismiss it.

## Run from source

On Windows x64, install Python 3.12 with Tcl/Tk. Download or clone the full repository and double-click `Start-Wombat.cmd`. Running from source requires no additional Python packages.

### Build the standalone EXE

Run these commands in PowerShell from the repository root. The build uses the .NET Framework 4.x C# compiler to rebuild the Edge helper.

```powershell
python -m pip install pyinstaller==6.22.3
.\Build-EXE.cmd
```

The output is `dist\DesktopWombat.exe`. To rebuild only the helper, run `.\Build-DotWindow.cmd`.

### Development tools

- Run `.\Run-Test.cmd` for regression checks. Run `python preview.py` to preview animations and check transparency. Quit the desktop pet first and use `python preview.py --fullscreen` to check hiding and recovery.
- To check the saved Dot in Edge without dialing, run `python -c "import voice; print(voice.open_dot(voice.load(), check=True))"`. A result of `ready` means the helper found an available call button.
- To regenerate the artwork, quit the app, install Pillow and resvg-py 0.5.0, and run `python build_art.py` on Windows with Microsoft YaHei installed. Edit `animation.py` for artwork and motion or `layout.py` for the menu.
- Run `python build_chirp.py` to regenerate `sounds/coo.wav`.

## References

[Dot calling guide](https://learn.chatgpt.com/docs/dots/channels) · [Kando](https://github.com/kando-menu/kando) · [VPet](https://github.com/LorisYounger/VPet) · [Australian Museum: Bare-nosed Wombat](https://australian.museum/learn/animals/mammals/bare-nosed-wombat/)

## License

The original code, artwork, animations, sounds and documentation are available under the [MIT License](LICENSE). Commercial use, modification and redistribution are permitted. Include the copyright and permission notices in copies or substantial portions of the project. Third-party components retain their own licenses.

DesktopWombat is an independent community project and is not affiliated with OpenAI.
