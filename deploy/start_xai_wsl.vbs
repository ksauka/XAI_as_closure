' Start Ubuntu-22.04 at Windows logon. WSL systemd starts the enabled XAI
' apps, Cloudflare tunnel, backup timer and health timer.
Option Explicit

Dim shell
Set shell = CreateObject("WScript.Shell")
shell.Run "C:\Windows\System32\wsl.exe -d Ubuntu-22.04 -u suvh -- true", 0, False
Set shell = Nothing
