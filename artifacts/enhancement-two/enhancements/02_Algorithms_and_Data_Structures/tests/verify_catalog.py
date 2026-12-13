"""Contract checks for Final catalog validation, graph construction, and reloads."""
from pathlib import Path
import datetime
import hashlib
import json
import shlex
import subprocess
import tempfile

base = Path(__file__).resolve().parents[1]
original = base.parents[1] / 'original/CS300_Course_Adviser/Module Seven/Project Two Guidelines and Rubric.html/course_documents'
q = json.dumps
log = []

def run(cmd):
    r = subprocess.run(cmd, text=True, capture_output=True)
    log.extend(['COMMAND: ' + shlex.join(map(str, cmd)), 'EXIT: ' + str(r.returncode), r.stdout, r.stderr])
    return r

with tempfile.TemporaryDirectory(prefix='cs499_catalog_') as folder:
    tmp = Path(folder)
    fixtures = {
        'forward_shared': 'D,Delta,B,A\nC,Gamma,B\nB,Beta\nA,Alpha\nZ,Isolated\n',
        'duplicate_edge': 'D,Delta,B,B\nB,Beta\n',
        'unknown': 'D,Delta,MISSING\n',
        'malformed': 'A,\n',
        'replacement': 'X,New catalog\n',
        'self_cycle': 'A,Alpha,A\n',
    }
    for name, value in fixtures.items():
        (tmp/(name+'.csv')).write_text(value)
    source = r'''
#define main adviser_main
#include SOURCE
#undef main
int failures = 0;
void check(bool ok, const string& name) {
    cout << (ok ? "PASS: " : "FAIL: ") << name << '\n';
    if (!ok) ++failures;
}
bool sameCourses(const unordered_map<string, Course>& a,
                 const unordered_map<string, Course>& b) {
    if (a.size() != b.size()) return false;
    for (const auto& item : a) {
        auto found = b.find(item.first);
        if (found == b.end()) return false;
        const auto& x = item.second;
        const auto& y = found->second;
        if (x.courseNumber != y.courseNumber || x.courseName != y.courseName ||
            x.prerequisites != y.prerequisites) return false;
    }
    return true;
}
int main() {
    unordered_map<string, Course> courses{{"KEEP", {"KEEP", "Existing catalog", {}}}};
    unordered_map<string, vector<string>> edges{{"KEEP", {}}};
    vector<string> order{"KEEP"};
    string error;
    vector<string> warnings;
    const auto beforeCourses = courses;
    const auto beforeEdges = edges;
    const auto beforeOrder = order;
    bool loaded = loadValidatedCourses(UNKNOWN, courses, edges, order, error, warnings);
    check(!loaded && error.find("D") != string::npos && error.find("MISSING") != string::npos &&
          sameCourses(courses, beforeCourses) && edges == beforeEdges && order == beforeOrder,
          "unknown prerequisite identifies both IDs and preserves all active state");
    loaded = loadValidatedCourses(MALFORMED, courses, edges, order, error, warnings);
    check(!loaded && sameCourses(courses, beforeCourses) && edges == beforeEdges && order == beforeOrder,
          "malformed reload preserves all active state");
    loaded = loadValidatedCourses(MISSINGFILE, courses, edges, order, error, warnings);
    check(!loaded && sameCourses(courses, beforeCourses) && edges == beforeEdges && order == beforeOrder,
          "missing file preserves all active state");
    loaded = loadValidatedCourses(FORWARD, courses, edges, order, error, warnings);
    const unordered_map<string, vector<string>> expectedEdges{
        {"D", {}}, {"C", {}}, {"B", {"D", "C"}}, {"A", {"D"}}, {"Z", {}}};
    check(loaded && error.empty() && warnings.empty() && courses.size() == 5 &&
          edges == expectedEdges && order == vector<string>({"D", "C", "B", "A", "Z"}) &&
          courses.at("D").prerequisites == vector<string>({"B", "A"}),
          "forward references, shared dependencies, isolated vertex, and deterministic order");
    // If the successful-load prerequisite is unavailable, do not report a reload pass.
    if (loaded) {
        const auto savedCourses = courses;
        const auto savedEdges = edges;
        const auto savedOrder = order;
        bool rejected = !loadValidatedCourses(UNKNOWN, courses, edges, order, error, warnings);
        check(rejected && sameCourses(courses, savedCourses) && edges == savedEdges && order == savedOrder,
              "failed reload after actual successful load preserves catalog");
    } else {
        cout << "BLOCKED: failed-reload check requires a successful load first\n";
    }
    loaded = loadValidatedCourses(DUPLICATE, courses, edges, order, error, warnings);
    check(loaded && error.empty() && warnings.size() == 1 && courses.size() == 2 &&
          edges == unordered_map<string, vector<string>>({{"D", {}}, {"B", {"D"}}}) &&
          courses.at("D").prerequisites == vector<string>({"B"}),
          "duplicate prerequisite creates one edge and retains warning");
    loaded = loadValidatedCourses(REPLACEMENT, courses, edges, order, error, warnings);
    check(loaded && error.empty() && warnings.empty() && courses.size() == 1 &&
          courses.at("X").courseName == "New catalog" &&
          edges == unordered_map<string, vector<string>>({{"X", {}}}) && order == vector<string>({"X"}),
          "valid replacement removes old courses, edges, order, and diagnostics");
    loaded = loadValidatedCourses(ORIGINAL, courses, edges, order, error, warnings);
    const unordered_map<string, vector<string>> originalEdges{
        {"MATH201", {"CSCI300"}}, {"CSCI300", {"CSCI350"}}, {"CSCI350", {"CSCI400"}},
        {"CSCI101", {"CSCI301", "CSCI200"}}, {"CSCI100", {"CSCI101"}},
        {"CSCI301", {"CSCI400"}}, {"CSCI400", {}}, {"CSCI200", {"CSCI300"}}};
    check(loaded && error.empty() && courses.size() == 8 && edges == originalEdges &&
          order == vector<string>({"MATH201", "CSCI300", "CSCI350", "CSCI101", "CSCI100", "CSCI301", "CSCI400", "CSCI200"}),
          "original CSV exact graph and input order");
    loaded = loadValidatedCourses(SELF, courses, edges, order, error, warnings);
    check(!loaded && error.find("Circular prerequisite dependency:") != string::npos && edges == originalEdges,
          "self-cycle rejected without replacing the previous graph");
    cout << "Failed checks: " << failures << '\n';
    return failures ? 1 : 0;
}
'''
    replacements = {
        'SOURCE': base/'ProjectTwo.cpp', 'UNKNOWN': tmp/'unknown.csv',
        'MALFORMED': tmp/'malformed.csv', 'MISSINGFILE': tmp/'missing.csv',
        'FORWARD': tmp/'forward_shared.csv', 'DUPLICATE': tmp/'duplicate_edge.csv',
        'REPLACEMENT': tmp/'replacement.csv', 'ORIGINAL': original/'CS 300 ABCU_Advising_Program_Input.csv',
        'SELF': tmp/'self_cycle.csv',
    }
    import re
    source = re.sub(r'\b('+'|'.join(replacements)+r')\b', lambda m: q(str(replacements[m.group()])), source)
    test = tmp/'second_pass.cpp'
    test.write_text(source)
    run(['clang++', '--version'])
    compile_result = run(['clang++', '-std=c++17', '-Wall', '-Wextra', '-Wpedantic', str(test), '-o', str(tmp/'tests')])
    result = run([str(tmp/'tests')]) if compile_result.returncode == 0 else compile_result
    digest = hashlib.sha256((original/'ProjectTwo.cpp').read_bytes()).hexdigest()
    log.append('Original SHA256: '+digest)
    assert digest == 'ca5cd7f9ec1661ee024be1b7893a797210b75b544e7bd72e4d3d14a886fcb8d6'
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    report = base/'docs'/('catalog_'+stamp+'.txt')
    report.write_text('\n'.join(log)+'\n')
    print('\n'.join(log))
    print('Report:', report)
    raise SystemExit(result.returncode)
