[Setup]
AppId=JARVIS.PersonalAssistant
AppName=JARVIS
AppVersion=0.2.0-beta
DefaultDirName={localappdata}\Programs\JARVIS
DefaultGroupName=JARVIS
PrivilegesRequired=lowest
OutputDir=output
OutputBaseFilename=JARVIS_Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayName=JARVIS

[Files]
Source: "..\*.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\*.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\JARVIS"; Filename: "{app}\start_windows.bat"; WorkingDir: "{app}"
Name: "{group}\Configure JARVIS"; Filename: "{app}\setup_windows.bat"; WorkingDir: "{app}"
Name: "{userdesktop}\JARVIS"; Filename: "{app}\start_windows.bat"; WorkingDir: "{app}"; Tasks: desktopicon

[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"

[Run]
Filename: "{app}\setup_windows.bat"; Description: "Configure Python dependencies (requires Python 3.11 or 3.12 and Ollama)"; Flags: postinstall shellexec skipifsilent
