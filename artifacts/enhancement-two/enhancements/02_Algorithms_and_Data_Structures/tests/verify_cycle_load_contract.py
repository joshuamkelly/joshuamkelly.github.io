"""Checks the remaining cycle-load requirements against the actual application.
Verifies cycle rejection and catalog preservation. Does not test planning.
"""
from pathlib import Path
import datetime
import hashlib
import json
import shlex
import subprocess
import tempfile

base=Path(__file__).resolve().parents[1]
fixtures=base/'tests/fixtures/remaining'
manifest=json.loads((fixtures/'expectations.json').read_text())
log=[]
failed=0
with tempfile.TemporaryDirectory(prefix='cs499_cycles_') as folder:
    exe=Path(folder)/'adviser'
    cmd=['clang++','-std=c++17','-Wall','-Wextra','-Wpedantic','-fsanitize=address,undefined','-fno-omit-frame-pointer',str(base/'ProjectTwo.cpp'),'-o',str(exe)]
    built=subprocess.run(cmd,capture_output=True,text=True)
    log += ['COMMAND: '+shlex.join(cmd),'EXIT: '+str(built.returncode),built.stdout,built.stderr]
    if built.returncode:
        failed+=1
    else:
        for category in ['valid','cycles']:
            for filename in manifest[category]:
                path=fixtures/filename
                if category=='valid':
                    inputs=f'1\n{path}\n9\n'
                else:
                    inputs=f'1\n{fixtures / "isolated.csv"}\n1\n{path}\n2\n9\n'
                result=subprocess.run([str(exe)],input=inputs,capture_output=True,text=True,timeout=30)
                if category=='valid':
                    ok=result.stdout.count('Courses loaded successfully.')==1
                else:
                    ok=(result.stdout.count('Courses loaded successfully.')==1 and
                        'Load failed:' in result.stdout and
                        'Previous catalog remains available.' in result.stdout and
                        'A, Alpha\nB, Beta\n' in result.stdout)
                ok=ok and result.returncode==0 and not result.stderr
                if not ok:failed+=1
                log += [('PASS: ' if ok else 'FAIL: ')+category+'/'+filename,
                        'INPUT:\n'+inputs,'OUTPUT:\n'+result.stdout,result.stderr]
original=base.parents[1]/'original/CS300_Course_Adviser/Module Seven/Project Two Guidelines and Rubric.html/course_documents/ProjectTwo.cpp'
digest=hashlib.sha256(original.read_bytes()).hexdigest()
assert digest=='ca5cd7f9ec1661ee024be1b7893a797210b75b544e7bd72e4d3d14a886fcb8d6'
log += ['Original SHA256: '+digest,'Failed checks: '+str(failed),
        'Completed-course and planning cases are not executed by this suite.']
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
report=base/'docs'/('cycle_load_contract_'+stamp+'.txt')
report.write_text('\n'.join(log)+'\n')
print('\n'.join(x for x in log if x.startswith(('PASS:','FAIL:','Failed checks:','Original SHA256:'))))
print('Report:',report)
raise SystemExit(bool(failed))
