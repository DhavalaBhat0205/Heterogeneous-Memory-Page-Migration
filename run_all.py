import subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for args in [['-m','unittest','discover','-s','tests','-v'],['-m','scripts.run_experiments'],['-m','scripts.generate_plots']]:
    subprocess.run([sys.executable,*args],cwd=ROOT,check=True)
