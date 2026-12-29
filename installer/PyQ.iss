#define AppName "PyQ"
#define AppVersion "1.0.0"
#define AppPublisher "LaBanane415"

[Setup]
AppId={{AB2A6E5B-5D19-4F9B-9D76-282B84CB90D7}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={localappdata}\Programs\PyQ
DefaultGroupName=PyQ
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=PyQ-Setup-{#AppVersion}-windows-x64
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest
WizardStyle=modern
ChangesEnvironment=yes
UninstallDisplayIcon={app}\pyq.exe

[Files]
Source: "..\dist\pyq.exe"; DestDir: "{app}"; Flags: ignoreversion

[Registry]
; Add PyQ to the current user's PATH, preserving the existing value.
Root: HKCU; Subkey: "Environment"; ValueType: expandsz; ValueName: "Path"; ValueData: "{olddata};{app}"; Check: NeedsPathEntry; Flags: preservestringtype

[Code]
function NeedsPathEntry: Boolean;
var
  ExistingPath: string;
begin
  if not RegQueryStringValue(HKCU, 'Environment', 'Path', ExistingPath) then
    ExistingPath := '';
  Result := Pos(';' + ExpandConstant('{app}') + ';', ';' + ExistingPath + ';') = 0;
end;
