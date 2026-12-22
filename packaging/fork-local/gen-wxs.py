#!/usr/bin/env python3
"""WiX 3 source for wixl: per-machine CADCraft install from a staged folder.
usage: gen-wxs.py STAGE_DIR VERSION ARCH(x64|x86) ICON > cadcraft.wxs"""
import os, sys, uuid
from xml.sax.saxutils import quoteattr as q
stage, version, arch, icon = sys.argv[1:5]
NS = uuid.UUID("5b3f0c2e-8d0a-4f43-9d55-6a1f2b7c9e01")
gid = lambda name: str(uuid.uuid5(NS, f"{arch}/{name}")).upper()
pf = "ProgramFiles64Folder" if arch == "x64" else "ProgramFilesFolder"
win64 = ' Win64="yes"' if arch == "x64" else ""
mver = version.split("-")[0]
docs = sorted(f for f in os.listdir(stage) if f not in ("cadcraft.exe", "cadcraft-cli.exe"))
o = []
w = o.append
w('<?xml version="1.0" encoding="utf-8"?>')
w('<Wix xmlns="http://schemas.microsoft.com/wix/2006/wi">')
w(f'<Product Id="*" Name="CADCraft" Language="1033" Version="{mver}" Manufacturer="Learning Machines LLC" UpgradeCode="119D7D76-0167-4A9E-8F37-09DA0235F68E">')
w(f'<Package InstallerVersion="500" Compressed="yes" InstallScope="perMachine" Description={q("CADCraft computer-aided design " + version)}/>')
w('<MajorUpgrade AllowSameVersionUpgrades="yes" DowngradeErrorMessage="A newer version of CADCraft is already installed." />')
w('<Media Id="1" Cabinet="cadcraft.cab" EmbedCab="yes" />')
w(f'<Icon Id="CadcraftIcon.ico" SourceFile={q(icon)} />')
w('<Property Id="ARPPRODUCTICON" Value="CadcraftIcon.ico" />')
w('<Property Id="ARPURLINFOABOUT" Value="https://github.com/KvasFan/cadcraft" />')
w('<Property Id="ARPNOMODIFY" Value="1" />')
w('<Directory Id="TARGETDIR" Name="SourceDir">')
w(f'<Directory Id="{pf}"><Directory Id="CraftSuiteFolder" Name="ArtCraft"><Directory Id="INSTALLFOLDER" Name="CADCraft">')
exe = os.path.join(stage, "cadcraft.exe")
w(f'<Component Id="CadcraftApp" Guid="{gid("app")}"{win64}>')
w(f'<File Id="CadcraftExe" Name="cadcraft.exe" Source={q(exe)} KeyPath="yes" />')
for key, name, val in [
    (r"Software\Microsoft\Windows\CurrentVersion\App Paths\cadcraft.exe", None, "[#CadcraftExe]"),
    (r"Software\Classes\Applications\cadcraft.exe\shell\open\command", None, '"[#CadcraftExe]" "%1"'),
    (r"Software\Classes\.dxf\OpenWithProgids", "CADCraft.Drawing", ""),
    (r"Software\Classes\.dwg\OpenWithProgids", "CADCraft.Drawing", ""),
    (r"Software\Classes\CADCraft.Drawing\shell\open\command", None, '"[#CadcraftExe]" "%1"'),
    (r"Software\CADCraft", "InstallDir", "[INSTALLFOLDER]"),
]:
    n = f" Name={q(name)}" if name else ""
    w(f'<RegistryValue Root="HKLM" Key={q(key)}{n} Value={q(val)} Type="string" />')
w('</Component>')
w(f'<Component Id="CadcraftCli" Guid="{gid("cli")}"{win64}><File Id="CadcraftCliExe" Name="cadcraft-cli.exe" Source={q(os.path.join(stage, "cadcraft-cli.exe"))} KeyPath="yes" /></Component>')
for i, d in enumerate(docs):
    w(f'<Component Id="Doc{i}" Guid="{gid("doc/" + d)}"{win64}><File Id="DocFile{i}" Name={q(d)} Source={q(os.path.join(stage, d))} KeyPath="yes" /></Component>')
w('</Directory></Directory></Directory>')
w('<Directory Id="ProgramMenuFolder" /><Directory Id="DesktopFolder" />')
w('</Directory>')
for cid, folder in [("StartMenuShortcut", "ProgramMenuFolder"), ("DesktopShortcut", "DesktopFolder")]:
    w(f'<DirectoryRef Id="{folder}"><Component Id="{cid}" Guid="{gid(cid)}">')
    w(f'<Shortcut Id="{cid}" Name="CADCraft" Description="CADCraft computer-aided design" Target="[INSTALLFOLDER]cadcraft.exe" WorkingDirectory="INSTALLFOLDER" Icon="CadcraftIcon.ico" IconIndex="0" />')
    w(f'<RegistryValue Root="HKCU" Key="Software\\Learning Machines LLC\\CADCraft" Name="{cid}" Type="integer" Value="1" KeyPath="yes" />')
    w('</Component></DirectoryRef>')
w('<Feature Id="Main" Title="CADCraft" Level="1">')
for c in ["StartMenuShortcut", "DesktopShortcut", "CadcraftApp", "CadcraftCli"] + [f"Doc{i}" for i in range(len(docs))]:
    w(f'<ComponentRef Id="{c}" />')
w('</Feature></Product></Wix>')
print("\n".join(o))
