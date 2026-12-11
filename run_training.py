"""Run preprocessing/training and plots, retaining actual subprocess stdout/stderr."""
from pathlib import Path
import subprocess,sys
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    with (ROOT/'results/training_log.txt').open('w',encoding='utf-8') as log:
        log.write('Run started '+datetime.now(timezone.utc).isoformat()+'\n')
        for cmd in [[sys.executable,'-u','prepare_activity.py',*sys.argv[1:]],[sys.executable,'-u','generate_results.py'],[sys.executable,'-u','hybrid_training.py']]:
            log.write('Command: '+str(cmd)+'\n'); log.flush()
            with subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace') as proc:
                for line in proc.stdout: print(line,end=''); log.write(line); log.flush()
                if proc.wait()!=0: raise SystemExit(proc.returncode)
        log.write('Run completed '+datetime.now(timezone.utc).isoformat()+'\n')
