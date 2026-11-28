# P02 — Process lifecycle

Windows, CPython 3.12.14. The parent launches a child with redirected standard input. The file is placed in a temporary directory to make repeated observations independent.

## File request path

Python application → pathlib and Python file I/O → Windows file API → kernel I/O and file-system driver → underlying storage. The file handle is closed after the write. Closing is not a guarantee against sudden power loss.

## Prediction and observation

While the child waits for Enter, the parent sees a live process and no output file. Sending Enter unblocks the child. It writes the selected value and exits with code 0. Changing the value from confirmed to rechecked should change the saved contents without changing the lifecycle.

Actual output:

```text
child=7356 parent=13288 waiting
before input: alive=True, file=False
after input: exit=0, saved=confirmed
child=12192 parent=13288 waiting
before input: alive=True, file=False
after input: exit=0, saved=rechecked
```

The shell starts the parent. The Python runtime interprets the code. The kernel mediates process creation, scheduling, pipes, and file access. A live process may be blocked rather than running on a CPU. Windows creates a process with CreateProcess. On POSIX, fork can create a child that then calls exec to load the target program, and wait observes its exit. The lab uses the cross-platform subprocess interface.

For the future hotel service, run the server and database as separate processes. Apply timeouts to operations that can block, and persist booking records outside the process.

[Course brief](https://teaching.ultimerinc.com/#/P02/welcome)
