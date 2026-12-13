[Setup]
AppName=AutoForm AI
AppVersion=1.26.0-alpha
DefaultDirName={localappdata}\Programs\AutoFormAI
PrivilegesRequired=lowest
OutputBaseFilename=AutoFormAI-Setup-1.26.0-alpha
AppId=AutoFormAI.Desktop
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\AutoFormAI.exe
ArchitecturesAllowed=x64compatible
[Files]
Source: "..\dist\AutoFormAI\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\AutoForm AI"; Filename: "{app}\AutoFormAI.exe"
