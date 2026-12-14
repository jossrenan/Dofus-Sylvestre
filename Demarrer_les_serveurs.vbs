' Demarre, sans fenetre, le serveur de voix (port 8765) et le site (port 8000).
' Lance a l'ouverture de la session Windows (raccourci dans le dossier Demarrage).
' Un serveur deja en marche n'est pas relance.
Set sh = CreateObject("WScript.Shell")
dir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = dir
sh.Environment("PROCESS")("PYTHONIOENCODING") = "utf-8"
py = """" & dir & "\tts-server\.venv\Scripts\python.exe"""

Function EnMarche(port)
  EnMarche = (sh.Run("cmd /c netstat -an | find ""127.0.0.1:" & port & " "" | find ""LISTENING"" >nul", 0, True) = 0)
End Function

' Sorties du serveur de voix dans tts-server\serveur.log (hors git), pour voir ses erreurs
If Not EnMarche(8765) Then sh.Run "cmd /c """ & py & " -u """ & dir & "\tts-server\server.py"" > """ & dir & "\tts-server\serveur.log"" 2>&1""", 0, False
If Not EnMarche(8000) Then sh.Run py & " -m http.server 8000 --bind 127.0.0.1", 0, False
