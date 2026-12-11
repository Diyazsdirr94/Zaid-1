' Starts Jarvis quietly in the background (no window). If it is already running, the second copy just exits.
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
app = fso.GetParentFolderName(fso.GetParentFolderName(WScript.ScriptFullName))
q = Chr(34)
py = "C:\Jarvis\.venv\Scripts\python.exe"
logfile = "C:\Jarvis\data\run.log"
sh.CurrentDirectory = app
sh.Run "cmd /c " & q & q & py & q & " main.py >> " & q & logfile & q & " 2>&1" & q, 0, False
