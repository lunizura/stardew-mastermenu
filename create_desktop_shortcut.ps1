$WshShell = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath('Desktop')
$proj = 'C:\Users\asus\.gemini\antigravity\scratch\StardewValley-MasterMenu'
$targetExe = Join-Path $proj 'dist\StardewMasterMenu.exe'
$iconPath = Join-Path $proj 'assets\app_icon.ico'

# 1. Create a dedicated Desktop Shortcut (.lnk) with explicit icon binding
$shortcutPath = Join-Path $desktop 'Stardew Valley MasterMenu.lnk'
$shortcut = $WshShell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $targetExe
$shortcut.WorkingDirectory = $proj
$shortcut.IconLocation = "$iconPath,0"
$shortcut.Description = "Stardew Valley MasterMenu - Complete 1.6 Control Suite"
$shortcut.Save()

Write-Host "Created Desktop Shortcut with explicit icon at: $shortcutPath"

# 2. Flush and refresh Windows Explorer Icon Cache
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class ShellHelper {
    [DllImport("shell32.dll")]
    public static extern void SHChangeNotify(int wEventId, int uFlags, IntPtr dwItem1, IntPtr dwItem2);
}
"@
[ShellHelper]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero)
Write-Host "Notified Windows Shell (SHCNE_ASSOCCHANGED) to refresh icon cache."
