"""Stage Two application-level checks. Uses only Python's standard library."""
from pathlib import Path
import datetime
import hashlib
import shlex
import subprocess
import tempfile
import sys

base = Path(__file__).resolve().parents[1]
original = base.parents[1] / 'original/CS300_Course_Adviser/Module Seven/Project Two Guidelines and Rubric.html/course_documents'
log = []
passed = 0

def command(cmd, **kwargs):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, **kwargs)
    log.extend(['COMMAND: '+shlex.join(map(str,cmd)), 'EXIT: '+str(r.returncode), r.stdout, r.stderr])
    assert r.returncode == 0, r.stderr
    return r

try:
    command(['clang++','--version'])
    with tempfile.TemporaryDirectory(prefix='cs499_menu_checks_') as folder:
        tmp = Path(folder)
        flags = ['clang++','-std=c++17','-Wall','-Wextra','-Wpedantic']
        if '--sanitize' in sys.argv:
            flags += ['-fsanitize=address,undefined','-fno-omit-frame-pointer','-g']
        exe = tmp/'adviser'
        command(flags+[str(base/'ProjectTwo.cpp'),'-o',str(exe)])
        def fixture(name, text):
            p = tmp/(name+'.csv');p.write_bytes(text.encode());return str(p)
        valid = fixture('valid', 'B,Beta,A\nA,Alpha\nZ,Isolated\n')
        replacement = fixture('replacement','X,New course\n')
        duplicate = fixture('duplicate','B,Beta,A,A\nA,Alpha\n')
        missing = str(tmp/'missing.csv')
        def check(name, inputs, verify):
            global passed
            r = command([str(exe)],input=inputs)
            assert not r.stderr, r.stderr
            assert verify(r.stdout), name
            log.append('PASS: '+name);passed+=1
        check('unloaded guards','2\n3\n9\n',lambda s:s.count('Please load the course data first.')==2)
        check('first failed load stays unready',f'1\n{missing}\n2\n3\n9\n',lambda s:'Load failed:' in s and 'Courses loaded successfully.' not in s and s.count('Please load the course data first.')==2)
        check('sorted listing and individual lookup',f'1\n{valid}\n2\n3\n B \n3\nA\n3\nUNKNOWN\n9\n',lambda s:'A, Alpha\nB, Beta\nZ, Isolated\n' in s and 'B, Beta\nPrerequisites: A' in s and 'A, Alpha\nPrerequisites: None' in s and 'Course not found.' in s)
        check('missing-file reload preserves ready catalog',f'1\n{valid}\n1\n{missing}\n2\n3\nB\n9\n',lambda s:s.count('Courses loaded successfully.')==1 and 'Previous catalog remains available.' in s and 'A, Alpha\nB, Beta\nZ, Isolated\n' in s and 'B, Beta\nPrerequisites: A' in s)
        check('successful replacement removes previous catalog',f'1\n{valid}\n1\n{replacement}\n2\n3\nB\n9\n',lambda s:s.count('Courses loaded successfully.')==2 and 'X, New course\n' in s and 'Course not found.' in s and 'B, Beta' not in s)
        check('duplicate warnings and deduplicated display',f'1\n{duplicate}\n3\nB\n9\n',lambda s:'Courses loaded successfully.' in s and s.count("Repeated prerequisite 'A' ignored.")==1 and 'Prerequisites: A\n' in s and 'Prerequisites: A, A' not in s)
        bad = [
            ('empty','', 'The file contains no course records.'),
            ('whitespace_only',' \t\r\n', 'The file contains no course records.'),
            ('one_field','A\n','Expected a course ID and name.'),
            ('missing_id',',Alpha\n','Missing course ID.'),
            ('missing_name','A,\n','Missing course name.'),
            ('duplicate_id','A,Alpha\nA,Again\n',"Duplicate course ID 'A'."),
            ('intermediate','B,Beta,,A\nA,Alpha\n','Empty intermediate prerequisite.'),
            ('quoted','A,"Alpha"\n','Quoted CSV fields are unsupported.'),
            ('unknown','B,Beta,MISSING\n',"Course 'B' references unknown prerequisite 'MISSING'."),
        ]
        for name,text,error in bad:
            path = fixture(name,text)
            check('failed reload '+name,f'1\n{valid}\n1\n{path}\n2\n9\n',lambda s,e=error:s.count('Courses loaded successfully.')==1 and e in s and 'Previous catalog remains available.' in s and 'A, Alpha\nB, Beta\nZ, Isolated\n' in s)
        spaced = fixture('spaced','\r\n B , Beta Name , A , ,\r\n A, Alpha Name,,\r\n')
        check('CRLF trailing fields and forward references',f'1\n{spaced}\n3\nB\n9\n',lambda s:'Courses loaded successfully.' in s and 'B, Beta Name\nPrerequisites: A\n' in s)
        check('invalid menu input', 'x\n1junk\n2 3\n999999999999999999999999\n\n8\n9\n',lambda s:s.count('Invalid input.')==5 and s.count('Invalid option.')==1 and 'Exiting program.' in s)
        for name,inputs in [('EOF at menu',''),('EOF at filename','1\n'),('EOF at course lookup',f'1\n{valid}\n3\n')]:
            check(name,inputs,lambda s:'Invalid input.' not in s)
        check('lookup remains case sensitive',f'1\n{valid}\n3\nb\n9\n',lambda s:'Course not found.' in s)
        check('warnings remain distinct on failure',f'1\n{valid}\n1\n'+fixture('warning_failure','B,Beta,A,A\nC,\n')+'\n2\n9\n',lambda s:'Load failed: Line 2: Missing course name.' in s and "Repeated prerequisite 'A' ignored." in s and 'A, Alpha\nB, Beta\nZ, Isolated\n' in s)
        original_csv = str(original/'CS 300 ABCU_Advising_Program_Input.csv')
        check('original CSV sorted output and prerequisites',f'1\n{original_csv}\n2\n3\nCSCI300\n9\n',lambda s:'CSCI100, Introduction to Computer Science\nCSCI101, Introduction to Programming in C++\nCSCI200, Data Structures\nCSCI300, Introduction to Algorithms\nCSCI301, Advanced Programming in C++\nCSCI350, Operating Systems\nCSCI400, Large Software Development\nMATH201, Discrete Mathematics\n' in s and 'Prerequisites: CSCI200, MATH201\n' in s)
    digest=hashlib.sha256((original/'ProjectTwo.cpp').read_bytes()).hexdigest()
    assert digest=='ca5cd7f9ec1661ee024be1b7893a797210b75b544e7bd72e4d3d14a886fcb8d6'
    log.extend(['Original SHA256: '+digest, f'PASS: {passed} application checks.'])
except Exception as exc:
    log.append('FAILED: '+repr(exc))
    raise
finally:
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    report=base/'docs'/('menu_'+('sanitized_' if '--sanitize' in sys.argv else '')+stamp+'.txt')
    report.write_text('\n'.join(log)+'\n')
    print('\n'.join(line for line in log if line.startswith(('PASS:','FAILED:','Original SHA256:'))))
    print('Report:',report)
