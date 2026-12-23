# Playbook IR-02 — New persistence (rules 100101 scheduled task, 100102 Run key; T1053.005 / T1547.001)

1. Identify the program the task/Run key launches and its path (user-writable path = suspicious).
2. Get the file hash; look it up in VirusTotal / MalwareBazaar (do not upload internal files).
3. Who created it, from which parent process, and was there a logon from a new location?
4. Remove the task/key (`schtasks /delete /tn <name> /f`, `reg delete ...`), quarantine the file.
5. Hunt across all agents for the same name/hash in Wazuh (`data.win.eventdata.targetObject: *<name>*`).
