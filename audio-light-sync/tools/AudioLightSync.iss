#ifndef AppVersion
  #define AppVersion "0.1.3"
#endif

[Setup]
AppId={{5B30AE20-A4BB-47C4-8E9C-3126CA402E31}
AppName=Audio Light Sync
AppVersion={#AppVersion}
AppPublisher=HomeAssistantDevices
SetupIconFile=..\companion\icons\app.ico
WizardSmallImageFile=..\custom_components\audio_light_sync\brand\icon.png
VersionInfoDescription=Audio Light Sync Setup
ShowLanguageDialog=no
DefaultDirName={localappdata}\Programs\AudioLightSync
DefaultGroupName=Audio Light Sync
PrivilegesRequired=lowest
OutputDir=..\dist\windows
OutputBaseFilename=AudioLightSync-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
UninstallDisplayIcon={app}\AudioLightSync.exe
ArchitecturesAllowed=x64compatible

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "de"; MessagesFile: "compiler:Languages\German.isl"

[CustomMessages]
en.Autostart=Start with Windows
de.Autostart=Mit Windows starten
en.UninstallShortcut=Uninstall Audio Light Sync
de.UninstallShortcut=Audio Light Sync deinstallieren
en.Launch=Launch Audio Light Sync
de.Launch=Audio Light Sync starten

[Tasks]
Name: autostart; Description: "{cm:Autostart}"; Flags: unchecked

[Files]
Source: "..\dist\AudioLightSync\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Audio Light Sync"; Filename: "{app}\AudioLightSync.exe"; IconFilename: "{app}\AudioLightSync.exe"
Name: "{autoprograms}\{cm:UninstallShortcut}"; Filename: "{uninstallexe}"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "AudioLightSync"; ValueData: """{app}\AudioLightSync.exe"" --start"; Tasks: autostart; Flags: uninsdeletevalue

[Run]
Filename: "{app}\AudioLightSync.exe"; Description: "{cm:Launch}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\AudioLightSync"

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Value: String;
begin
  if CurUninstallStep = usUninstall then
    if RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'AudioLightSync', Value) then
      if Pos(ExpandConstant('{app}\AudioLightSync.exe'), Value) > 0 then
        RegDeleteValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'AudioLightSync');
end;
