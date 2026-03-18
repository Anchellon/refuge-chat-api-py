---
name: user_environment
description: User's Python environment setup for refuge-chat-api-py project
type: user
---

User's venv is located at: C:\Anshul\code\projects\refuge-chat-api-py\venv

WSL networking: The correct Windows host IP from WSL2 is 172.26.64.1 (default gateway, not nameserver).
Use this IP for all Windows-side services (Ollama, PostgreSQL, etc.) when running from WSL.

The venv was created inside WSL — symlinks point to /usr/bin/python3 which only exists in WSL context.
Always run commands via: `wsl -e bash -c "..."` using the WSL path `/mnt/c/Anshul/code/projects/refuge-chat-api-py/venv/bin/python3.12`

Examples:
- Install: `wsl -e bash -c "/mnt/c/Anshul/code/projects/refuge-chat-api-py/venv/bin/python3.12 -m pip install <pkg>"`
- Run app: `wsl -e bash -c "cd /mnt/c/Anshul/code/projects/refuge-chat-api-py && /mnt/c/Anshul/code/projects/refuge-chat-api-py/venv/bin/python3.12 main.py"`
