// CS 499 Milestone Three: enhanced CS 300 Course Adviser.
// Hash-based catalog, validated prerequisite graph, and dependency-aware planning.
// Original coursework is preserved separately. See README.md and docs/COMPLEXITY.md.
#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <algorithm>
#include <unordered_map>
#include <unordered_set>
#include <utility>

using namespace std;

struct Course {
    string courseNumber;
    string courseName;
    vector<string> prerequisites;
};

// Trim field boundaries while preserving internal whitespace and identifier case.
// O(n) time and O(n) result storage for a string of length n.
string trim(const string& text) {
    const string whitespace = " \t\r\n\f\v";
    size_t first = text.find_first_not_of(whitespace);

    if (first == string::npos) {
        return "";
    }

    size_t last = text.find_last_not_of(whitespace);
    return text.substr(first, last - first + 1);
}

#include "course_planning.hpp"

// Parse and validate a candidate before replacing the active catalog.
// Edges run from prerequisite to dependent; input order determines adjacency order.
// Graph construction: O(V + E) expected time and structural space for bounded IDs.
// Hash collisions can increase time to O(V * (V + E)); string costs also apply.
// Cycles are rejected before committing the candidate catalog.
bool loadValidatedCourses(
    const string& fileName,
    unordered_map<string, Course>& courses,
    unordered_map<string, vector<string>>& dependents,
    vector<string>& courseOrder,
    string& error,
    vector<string>& warnings) {

    error.clear();
    warnings.clear();

    unordered_map<string, Course> temporaryCourses;
    unordered_map<string, vector<string>> temporaryDependents;
    vector<string> temporaryCourseOrder;

    ifstream file(fileName);

    if (!file.is_open()) {
        error = "Unable to open file: " + fileName;
        return false;
    }

    string line;
    size_t lineNumber = 0;

    while (getline(file, line)) {
        ++lineNumber;

        string prefix = "Line " + to_string(lineNumber) + ": ";

        if (trim(line).empty()) {
            continue;
        }

        if (line.find('"') != string::npos) {
            error = prefix + "Quoted CSV fields are unsupported.";
            return false;
        }

        vector<string> fields;
        size_t start = 0;

        while (true) {
            size_t comma = line.find(',', start);

            if (comma == string::npos) {
                fields.push_back(trim(line.substr(start)));
                break;
            }

            fields.push_back(trim(line.substr(start, comma - start)));
            start = comma + 1;
        }

        if (fields.size() < 2) {
            error = prefix + "Expected a course ID and name.";
            return false;
        }

        if (fields[0].empty()) {
            error = prefix + "Missing course ID.";
            return false;
        }

        if (fields[1].empty()) {
            error = prefix + "Missing course name.";
            return false;
        }

        const string& id = fields[0];

        if (temporaryCourses.find(id) != temporaryCourses.end()) {
            error = prefix + "Duplicate course ID '" + id + "'.";
            return false;
        }

        // Ignore empty trailing prerequisite fields.
        while (fields.size() > 2 && fields.back().empty()) {
            fields.pop_back();
        }

        Course course;
        course.courseNumber = id;
        course.courseName = fields[1];

        unordered_set<string> seenPrerequisites;

        for (size_t i = 2; i < fields.size(); ++i) {
            const string& prerequisite = fields[i];

            if (prerequisite.empty()) {
                error = prefix + "Empty intermediate prerequisite.";
                return false;
            }

            if (!seenPrerequisites.insert(prerequisite).second) {
                warnings.push_back(
                    "Warning, line " + to_string(lineNumber) +
                    ": Repeated prerequisite '" + prerequisite +
                    "' ignored."
                );
                continue;
            }

            course.prerequisites.push_back(prerequisite);
        }

        temporaryCourses.emplace(id, std::move(course));
        temporaryCourseOrder.push_back(id);
    }

    if (file.bad() || (file.fail() && !file.eof())) {
        error = "An error occurred while reading the file.";
        return false;
    }

    if (temporaryCourses.empty()) {
        error = "The file contains no course records.";
        return false;
    }

    if (temporaryCourses.size() != temporaryCourseOrder.size()) {
        error = "Temporary catalog consistency check failed.";
        return false;
    }

    // Initialize an adjacency list for every course.
    for (const string& id : temporaryCourseOrder) {
        temporaryDependents.emplace(id, vector<string>{});
    }

    // Validate prerequisites and construct directed edges.
    for (const string& id : temporaryCourseOrder) {
        const Course& course = temporaryCourses.at(id);

        for (const string& prerequisite : course.prerequisites) {
            if (temporaryCourses.find(prerequisite) ==
                temporaryCourses.end()) {

                error = "Course '" + id +
                        "' references unknown prerequisite '" +
                        prerequisite + "'.";
                return false;
            }

            temporaryDependents.at(prerequisite).push_back(id);
        }
    }

    vector<string> candidateOrder;
    vector<string> cycle;
    if (!buildTopologicalOrder(temporaryDependents, temporaryCourseOrder,
                               candidateOrder, cycle, error)) {
        return false;
    }

    // Replace the active catalog only after validation succeeds.
    courses.swap(temporaryCourses);
    dependents.swap(temporaryDependents);
    courseOrder.swap(temporaryCourseOrder);

    error.clear();
    return true;
}

void printCourse(const Course& course) {
    cout << course.courseNumber << ", " << course.courseName << endl;
    if (!course.prerequisites.empty()) {
        cout << "Prerequisites: ";
        for (size_t i = 0; i < course.prerequisites.size(); ++i) {
            cout << course.prerequisites[i];
            if (i != course.prerequisites.size() - 1) {
                cout << ", ";
            }
        }
        cout << endl;
    } else {
        cout << "Prerequisites: None" << endl;
    }
}

// Sort a separate identifier list so graph traversal retains input-file order.
// O(V log V) comparisons plus expected O(V) map retrievals; O(V) ID storage.
// Variable-length string operations and pathological hash collisions add costs.
void printCourseList(const unordered_map<string, Course>& courses) {
    vector<string> identifiers;
    identifiers.reserve(courses.size());
    for (const auto& entry : courses) {
        identifiers.push_back(entry.first);
    }
    sort(identifiers.begin(), identifiers.end());
    for (const string& id : identifiers) {
        const Course& course = courses.at(id);
        cout << course.courseNumber << ", " << course.courseName << endl;
    }
}

// Display validated IDs as a dependency sequence, not a semester schedule.
void printSequence(const string& heading, const vector<string>& ids,
                   const unordered_map<string, Course>& courses) {
    cout << heading << '\n';
    if (ids.empty()) {
        cout << "None.\n";
    }
    for (const string& id : ids) {
        const Course& course = courses.at(id);
        cout << id << ", " << course.courseName << '\n';
    }
}

int main() {
    // One authoritative collection of course records. Lookup is O(1) average
    // and O(V) worst case for bounded-length identifiers.
    unordered_map<string, Course> courses;
    // Prerequisite -> dependent IDs; O(V + E) structural graph storage.
    unordered_map<string, vector<string>> dependents;
    // Preserve input-file order independently of alphabetical display.
    vector<string> courseOrder;
    bool dataLoaded = false;

    while (true) {
        cout << "\nMenu:\n";
        cout << "1. Load Data Structure\n";
        cout << "2. Print Course List\n";
        cout << "3. Print Course\n";
        cout << "4. Available Courses and Remaining Sequence\n";
        cout << "5. Target Course Plan\n";
        cout << "9. Exit\n";
        cout << "Enter your choice: ";

        // Read complete lines to reject partial numbers and handle EOF cleanly.
        string input;
        if (!getline(cin, input)) {
            break;
        }
        istringstream selection(input);
        int choice;
        string extra;
        if (!(selection >> choice) || (selection >> extra)) {
            cout << "Invalid input. Please enter a number from the menu.\n";
            continue;
        }

        if (choice == 1) {
            string fileName;
            cout << "Enter the name of the input file (e.g., CS 300 ABCU_Advising_Program_Input.csv): ";
            if (!getline(cin, fileName)) {
                break;
            }
            string error;
            vector<string> warnings;
            bool loaded = loadValidatedCourses(fileName, courses, dependents,
                                               courseOrder, error, warnings);
            if (loaded) {
                dataLoaded = true;
                cout << "Courses loaded successfully.\n";
            } else {
                cout << "Load failed: " << error << '\n';
                if (dataLoaded) {
                    cout << "Previous catalog remains available.\n";
                }
            }
            for (const string& warning : warnings) {
                cout << warning << '\n';
            }
        } else if (choice == 2) {
            if (!dataLoaded) {
                cout << "Please load the course data first.\n";
                continue;
            }
            printCourseList(courses);
        } else if (choice == 3) {
            if (!dataLoaded) {
                cout << "Please load the course data first.\n";
                continue;
            }
            string courseNumber;
            cout << "Enter course number: ";
            if (!getline(cin, courseNumber)) {
                break;
            }
            courseNumber = trim(courseNumber);
            auto found = courses.find(courseNumber);
            if (found != courses.end()) {
                printCourse(found->second);
            } else {
                cout << "Course not found.\n";
            }
        } else if (choice == 4 || choice == 5) {
            if (!dataLoaded) {
                cout << "Please load the course data first.\n";
                continue;
            }
            string target;
            if (choice == 5) {
                cout << "Enter target course number: ";
                if (!getline(cin, target)) {
                    break;
                }
                target = trim(target);
            }
            cout << "Completed courses (comma-separated, blank for none): ";
            string completedInput;
            if (!getline(cin, completedInput)) {
                break;
            }
            unordered_set<string> completed;
            string error;
            if (!parseCompletedCourses(completedInput, courses, completed, error)) {
                cout << "Planning failed: " << error << '\n';
                continue;
            }
            vector<string> topologicalOrder;
            vector<string> cycle;
            if (!buildTopologicalOrder(dependents, courseOrder,
                                       topologicalOrder, cycle, error)) {
                cout << "Planning failed: " << error << '\n';
                continue;
            }
            if (choice == 4) {
                printSequence("Available next:",
                              findAvailableCourses(courses, courseOrder, completed), courses);
                printSequence("Remaining prerequisite sequence:",
                              buildRemainingSequence(topologicalOrder, completed), courses);
            } else {
                vector<string> plan;
                if (!buildTargetPlan(target, courses, topologicalOrder, completed, plan, error)) {
                    cout << "Planning failed: " << error << '\n';
                    continue;
                }
                printSequence("Target prerequisite sequence:", plan, courses);
            }
        } else if (choice == 9) {
            cout << "Exiting program.\n";
            break;
        } else {
            cout << "Invalid option. Try again.\n";
        }
    }
    return 0;
}
