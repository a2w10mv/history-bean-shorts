# History Bean Shorts: install on a new PC

For Claude, when the user gives you this folder or zip and says "install this":
1. Unzip it if needed. Then run `powershell -ExecutionPolicy Bypass -File <this folder>\install.ps1`. It copies the skill to `%USERPROFILE%\.claude\skills\history-bean-shorts` and prints what the PC is missing. It installs nothing.
2. Read `SKILL.md` in the installed folder and follow "First run on a PC". That step asks the user before installing Blender, Python, FFmpeg and the Python packages, then offers video ideas.

For the user: open Claude Code on the PC, attach `history-bean-shorts.zip`, and type "install this". You need Windows 10/11 and internet. An NVIDIA GPU is recommended.
