
#define MyAppName "PresentationMaker"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "PresentationMaker"

[Setup]
AppId={{7B3F2C91-8E64-4A12-BD75-91C8F2A6D430}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\PresentationMaker
DefaultGroupName={#MyAppName}
UninstallDisplayIcon={app}\PresentationMaker.exe
OutputDir=installer
OutputBaseFilename=PresentationMaker_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Files]
Source: "dist\PresentationMaker\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; Automatically install backend configuration
Source: "presentationmaker.env"; DestDir: "{localappdata}\PresentationMaker"; DestName: ".env"; Flags: onlyifdoesntexist

[Icons]
Name: "{autoprograms}\PresentationMaker"; Filename: "{app}\PresentationMaker.exe"
Name: "{autodesktop}\PresentationMaker"; Filename: "{app}\PresentationMaker.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\PresentationMaker.exe"; Description: "Launch PresentationMaker"; Flags: postinstall nowait skipifsilent
    