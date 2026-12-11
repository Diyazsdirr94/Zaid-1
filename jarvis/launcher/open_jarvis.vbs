' Desktop shortcut target: make sure Jarvis is running, then open the chat page.
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
here = fso.GetParentFolderName(WScript.ScriptFullName)
sh.Run "wscript.exe " & Chr(34) & here & "\start_server.vbs" & Chr(34), 0, True
WScript.Sleep 4000
sh.Run "http://127.0.0.1:8765"
