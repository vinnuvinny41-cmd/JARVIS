[Setup]
AppId=JARVIS.PersonalAssistant
AppName=JARVIS
#ifndef JarvisVersion
  #define JarvisVersion "0.2.0-rc.1"
#endif
AppVersion={#JarvisVersion}
DefaultDirName={localappdata}\Programs\JARVIS
DefaultGroupName=JARVIS
PrivilegesRequired=lowest
OutputDir=output
OutputBaseFilename=JARVIS_Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayName=JARVIS
ArchitecturesAllowed=x64compatible
CloseApplications=yes

[Files]
Source: "..\jarvis_*.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\*.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\JARVIS"; Filename: "{app}\start_windows.bat"; WorkingDir: "{app}"
Name: "{group}\Configure JARVIS"; Filename: "{app}\setup_windows.bat"; WorkingDir: "{app}"
Name: "{userdesktop}\JARVIS"; Filename: "{app}\start_windows.bat"; WorkingDir: "{app}"; Tasks: desktopicon

[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"

[Run]
Filename: "{app}\install_and_start_windows.bat"; Description: "Configure and launch JARVIS (requires Python 3.11 or 3.12 and Ollama)"; WorkingDir: "{app}"; Flags: postinstall shellexec skipifsilent
