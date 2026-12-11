# Creates: Desktop\Jarvis (opens the chat) and Startup\Jarvis server (starts Jarvis when you sign in to Windows).
# To remove: delete those two shortcuts.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$sh = New-Object -ComObject WScript.Shell
function Make($path, $script) {
  $s = $sh.CreateShortcut($path); $s.TargetPath = "wscript.exe"; $s.Arguments = "`"$here\$script`""
  $s.WorkingDirectory = (Split-Path -Parent $here); $s.Save()
}
Make "$([Environment]::GetFolderPath('Desktop'))\Jarvis.lnk" "open_jarvis.vbs"
Make "$([Environment]::GetFolderPath('Startup'))\Jarvis server.lnk" "start_server.vbs"
Write-Output "Shortcuts created."
