# Development

Run commands from the repository root. [Back to the user guide](../README.md)

## Run from source

On Windows x64, install Python 3.12 with Tcl/Tk. Download or clone the full repository and double-click `Start-Wombat.cmd`. Running from source requires no additional Python packages.

### Build the standalone EXE

Run these commands in PowerShell from the repository root. The build uses the .NET Framework 4.x C# compiler to rebuild the Edge helper.

```powershell
python -m pip install pyinstaller==6.22.3
.\tools\Build-EXE.cmd
```

The output is `dist\DesktopWombat.exe`. To rebuild only the helper, run `.\tools\Build-DotWindow.cmd`.

### Development tools

- Run `.\tests\Run-Test.cmd` for regression checks. Run `python tests/preview.py` to preview animations and check transparency. Quit the desktop pet first and use `python tests/preview.py --fullscreen` to check hiding and recovery.
- To check the saved Dot in Edge without dialing, run `python -c "import sys; sys.path.insert(0, 'app'); import voice; print(voice.open_dot(voice.load(), check=True))"`. A result of `ready` means the helper found an available call button.
- To regenerate the artwork, quit the app, install Pillow and resvg-py 0.5.0, and run `python tools/build_art.py` on Windows with Microsoft YaHei installed. Edit `app/animation.py` for artwork and motion or `app/layout.py` for the menu.
- Run `python tools/build_chirp.py` to regenerate `app/sounds/coo.wav`.

## References

[Dot calling guide](https://learn.chatgpt.com/docs/dots/channels) · [Kando](https://github.com/kando-menu/kando) · [VPet](https://github.com/LorisYounger/VPet) · [Australian Museum: Bare-nosed Wombat](https://australian.museum/learn/animals/mammals/bare-nosed-wombat/)


## Release checklist

Run python tests/release_test.py, build the EXE, then run python tests/smoke.py. It copies only the EXE to a temporary directory, removes Python from PATH and exercises the window without calling a Dot. Also check on a clean Windows machine before claiming clean-machine compatibility.

Bump VERSION in app/updates.py and publish the matching plain x.y.z VERSION file alongside the EXE on the downloads branch in one commit after checks pass. Tag builds run both checks before GitHub Releases publication.
