"""Full final verification, including sanitizer builds and planning menu behavior."""
from pathlib import Path
import datetime, hashlib, shlex, subprocess, tempfile

base=Path(__file__).resolve().parents[1]
logs=[]
def run(cmd, **kwargs):
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=120,**kwargs)
    logs.extend(['COMMAND: '+shlex.join(map(str,cmd)),'EXIT: '+str(r.returncode),r.stdout,r.stderr])
    if r.returncode or r.stderr:
        raise RuntimeError('Failed command or diagnostics: '+shlex.join(map(str,cmd)))
    return r.stdout

try:
    run(['clang++','--version'])
    with tempfile.TemporaryDirectory(prefix='cs499_final_') as folder:
        tmp=Path(folder)
        flags=['clang++','-std=c++17','-Wall','-Wextra','-Wpedantic','-fsanitize=address,undefined','-fno-omit-frame-pointer','-g']
        for name in ['verify_planning','verify_properties']:
            run(flags+[str(base/'tests'/(name+'.cpp')),'-o',str(tmp/name)])
            run([str(tmp/name)])
        run(flags+[str(base/'ProjectTwo.cpp'),'-o',str(tmp/'adviser')])
        fixture=base/'tests/fixtures/remaining/diamond.csv'
        def check(name,inputs,test):
            output=run([str(tmp/'adviser')],input=inputs)
            assert test(output), name
            logs.append('PASS: '+name)
        start=f'1\n{fixture}\n'
        check('planning unloaded guards','4\n5\n9\n',lambda s:s.count('Please load the course data first.')==2)
        check('available and remaining',start+'4\nA\n9\n',lambda s:'Available next:\nB, Beta\nC, Gamma\nZ, Unrelated\n' in s and 'Remaining prerequisite sequence:\n' in s and 'D, Delta\n' in s)
        check('target excludes unrelated and completed',start+'5\nD\nA,B\n9\n',lambda s:'Target prerequisite sequence:\nC, Gamma\nD, Delta\n' in s and 'Z, Unrelated' not in s)
        check('completed target has empty plan',start+'5\nA\nA\n9\n',lambda s:'Target prerequisite sequence:\nNone.\n' in s)
        check('all completed',start+'4\nD,B,C,A,Z\n9\n',lambda s:'Available next:\nNone.\nRemaining prerequisite sequence:\nNone.\n' in s)
        check('unknown target',start+'5\nMISSING\n\n9\n',lambda s:"Unknown target course 'MISSING'." in s and 'Target prerequisite sequence:' not in s)
        for value in ['B','A,,B','A,',',A','MISSING','a','D,A,B']:
            check('reject completed '+repr(value),start+'4\n'+value+'\n9\n',lambda s:'Planning failed:' in s and 'Available next:' not in s)
        check('duplicate completed accepted',start+'4\n A , A \n9\n',lambda s:'Available next:\nB, Beta\nC, Gamma\nZ, Unrelated\n' in s)
        check('completed state local to request',start+'5\nA\nA\n5\nA\n\n9\n',lambda s:'Target prerequisite sequence:\nNone.\n' in s and 'Target prerequisite sequence:\nA, Alpha\n' in s)
        for suffix in ['4\n','5\n','5\nD\n']:
            check('planning EOF '+repr(suffix),start+suffix,lambda s:'Planning failed:' not in s)
        # Explicit sample-plan outcomes from Module One.
        original=base/'data/courses.csv'
        sample=f'1\n{original}\n'
        check('CSCI100 unlocks CSCI101',sample+'4\nCSCI100\n9\n',lambda s:'Available next:\nMATH201, Discrete Mathematics\nCSCI101, Introduction to Programming in C++\n' in s)
        check('CSCI300 requires both prerequisites',sample+'4\nCSCI100,CSCI101,CSCI200\n9\n',lambda s:'CSCI300, Introduction to Algorithms' not in s.split('Available next:\n')[1].split('Remaining prerequisite sequence:')[0])
        check('CSCI300 available when both complete',sample+'4\nCSCI100,CSCI101,CSCI200,MATH201\n9\n',lambda s:'CSCI300, Introduction to Algorithms' in s.split('Available next:\n')[1].split('Remaining prerequisite sequence:')[0])
        # Large catalog goes through actual loader cycle validation and planning menu.
        large=base/'tests/fixtures/remaining/large_chain.csv'
        check('10000-course integrated target plan',f'1\n{large}\n5\nC09999\n\n9\n',lambda s:s.count(', Course ')==10000 and 'C00000, Course 0\n' in s and 'C09999, Course 9999\n' in s)
    for script in ['verify_catalog.py','verify_menu.py','verify_cycle_load_contract.py']:
        run(['python3',str(base/'tests'/script)])
    logs.append('PASS: final algorithm, property, menu, loader, and cycle suites.')
except Exception as exc:
    logs.append('FAILED: '+repr(exc));raise
finally:
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    p=base/'docs'/('final_verification_'+stamp+'.txt')
    p.write_text('\n'.join(logs)+'\n')
    print('\n'.join(x for x in logs if x.startswith(('PASS:','FAILED:'))))
    print('Report:',p)
