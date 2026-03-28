import os
import sys
import subprocess
import signal
from pathlib import Path

# Track background jobs
background_jobs = []
job_counter = 1

def clean_finished_jobs():
    """Removes background jobs that have finished executing."""
    global background_jobs
    active_jobs = []
    for job in background_jobs:
        if job['process'].poll() is None: # Still running
            active_jobs.append(job)
        else:
            print(f"\n[Background job {job['id']} (PID {job['pid']}) finished: {job['cmd']}]")
    background_jobs = active_jobs

def list_jobs():
    """Prints all running background jobs."""
    clean_finished_jobs()
    if not background_jobs:
        print("No background jobs running.")
    for job in background_jobs:
        print(f"[{job['id']}] PID: {job['pid']} Status: Running Command: {job['cmd']}")

def handle_builtin(args):
    """Handles built-in commands. Returns True if a built-in was executed."""
    cmd = args[0]
    
    try:
        if cmd == "cd":
            if len(args) < 2:
                print("cd: missing argument")
            else:
                os.chdir(args[1])
            return True
            
        elif cmd == "pwd":
            print(os.getcwd())
            return True
            
        elif cmd == "exit":
            print("Exiting shell...")
            sys.exit(0)
            
        elif cmd == "echo":
            print(" ".join(args[1:]))
            return True
            
        elif cmd == "clear":
            os.system('cls' if os.name == 'nt' else 'clear')
            return True
            
        elif cmd == "ls":
            files = os.listdir('.')
            print("  ".join(files))
            return True
            
        elif cmd == "cat":
            if len(args) < 2:
                print("cat: missing filename")
            else:
                with open(args[1], 'r') as f:
                    print(f.read(), end="")
                print() # Add a newline at the end of the file print
            return True
            
        elif cmd == "mkdir":
            if len(args) < 2: print("mkdir: missing directory name")
            else: os.mkdir(args[1])
            return True
            
        elif cmd == "rmdir":
            if len(args) < 2: print("rmdir: missing directory name")
            else: os.rmdir(args[1])
            return True
            
        elif cmd == "rm":
            if len(args) < 2: print("rm: missing filename")
            else: os.remove(args[1])
            return True
            
        elif cmd == "touch":
            if len(args) < 2: print("touch: missing filename")
            else: Path(args[1]).touch()
            return True
            
        elif cmd == "kill":
            if len(args) < 2: 
                print("kill: missing PID")
            else:
                os.kill(int(args[1]), signal.SIGTERM)
                print(f"Sent SIGTERM to PID {args[1]}")
            return True
            
        elif cmd == "jobs":
            list_jobs()
            return True
            
    except Exception as e:
        print(f"{cmd}: {e}")
        return True

    return False # Not a built-in command

def main():
    global job_counter
    
    while True:
        # 1. Clean up finished background jobs
        clean_finished_jobs()
        
        # 2. Display prompt and get input (FIXED BUFFERING ISSUE)
        try:
            print("py_shell> ", end="", flush=True)
            user_input = input().strip()
        except EOFError:
            print() # Print a newline on Ctrl+D
            break
        except KeyboardInterrupt:
            print() # Print a newline on Ctrl+C
            continue

        if not user_input:
            continue

        # 3. Parse input
        is_background = False
        if user_input.endswith("&"):
            is_background = True
            user_input = user_input[:-1].strip()

        args = user_input.split()
        if not args:
            continue

        # 4. Try executing as a built-in command
        if handle_builtin(args):
            continue

        # 5. External Command Execution
        try:
            process = subprocess.Popen(args)
            
            if is_background:
                background_jobs.append({
                    'id': job_counter,
                    'pid': process.pid,
                    'process': process,
                    'cmd': user_input
                })
                print(f"[{job_counter}] {process.pid}")
                job_counter += 1
            else:
                process.wait()
                
        except FileNotFoundError:
            print(f"Error: command '{args[0]}' not found")
        except Exception as e:
            print(f"Execution error: {e}")

# THIS IS THE CRITICAL PART THAT MAKES IT RUN
if __name__ == "__main__":
    main()