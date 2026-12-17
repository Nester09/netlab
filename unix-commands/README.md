# Basic Unix/Linux commands

The commands below are useful when working in a Linux laboratory. The NetLab browser terminal provides a restricted practice implementation of the commands marked **Available in NetLab**. Other options can be tried in a normal Linux terminal.

| Command | Purpose                                       | Example                       | NetLab terminal      |
|---------|-----------------------------------------------|-------------------------------|----------------------|
| `pwd`   | Print the current working directory.          | `pwd`                         | Available            |
| `ls`    | List files and directories.                   | `ls -la`                      | Available            |
| `cd`    | Change the current directory.                 | `cd practice`                 | Available            |
| `mkdir` | Create a directory.                           | `mkdir practice`              | Available            |
| `rmdir` | Remove an empty directory.                    | `rmdir practice`              | Available            |
| `touch` | Create an empty file or update its timestamp. | `touch notes.txt`             | Available            |
| `cat`   | Display a text file.                          | `cat notes.txt`               | Available            |
| `cp`    | Copy a file.                                  | `cp notes.txt notes-copy.txt` | Available            |
| `mv`    | Move or rename a file.                        | `mv draft.txt notes.txt`      | Available            |
| `rm`    | Remove a file. Check the target carefully.    | `rm temporary.txt`            | Available            |
| `clear` | Clear the terminal display.                   | `clear`                       | Available            |
| `man`   | Open a command's manual page.                 | `man ping`                    | Basic reference only |

The NetLab browser terminal is intentionally limited. It does not execute arbitrary shell commands, scripts, pipes, redirection or administrative commands. Its file operations are confined to the project's `lab-workspace/` directory. Use a Linux terminal for the full command environment and manual pages.