#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <algorithm>

using namespace std;

struct Course {
    string courseNumber;
    string courseName;
    vector<string> prerequisites;
};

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

void loadCourses(const string& fileName, vector<Course>& courseList) {
    ifstream file(fileName);
    string line;

    while (getline(file, line)) {
        stringstream ss(line);
        string item;
        vector<string> tokens;

        while (getline(ss, item, ',')) {
            tokens.push_back(item);
        }

        if (tokens.size() < 2) {
            continue;
        }

        Course course;
        course.courseNumber = tokens[0];
        course.courseName = tokens[1];

        for (size_t i = 2; i < tokens.size(); ++i) {
            course.prerequisites.push_back(tokens[i]);
        }

        courseList.push_back(course);
    }

    file.close();
}

void printCourseList(const vector<Course>& courseList) {
    for (const auto& course : courseList) {
        cout << course.courseNumber << ", " << course.courseName << endl;
    }
}

Course* findCourse(vector<Course>& courseList, const string& courseNumber) {
    for (auto& course : courseList) {
        if (course.courseNumber == courseNumber) {
            return &course;
        }
    }
    return nullptr;
}

int main() {
    vector<Course> courseList;
    bool dataLoaded = false;
    int choice;

    while (true) {
        cout << "\nMenu:\n";
        cout << "1. Load Data Structure\n";
        cout << "2. Print Course List\n";
        cout << "3. Print Course\n";
        cout << "9. Exit\n";
        cout << "Enter your choice: ";
        cin >> choice;

        if (cin.fail()) {
            cin.clear();
            cin.ignore(1000, '\n');
            cout << "Invalid input. Please enter a number from the menu.\n";
            continue;
        }

        if (choice == 1) {
            string fileName;
            cout << "Enter the name of the input file (e.g., CS 300 ABCU_Advising_Program_Input.csv): ";
            cin.ignore();
            getline(cin, fileName);

            courseList.clear();
            loadCourses(fileName, courseList);
            sort(courseList.begin(), courseList.end(),
                 [](const Course& a, const Course& b) {
                     return a.courseNumber < b.courseNumber;
                 });

            dataLoaded = true;
            cout << "Courses loaded successfully.\n";

        } else if (choice == 2) {
            if (!dataLoaded) {
                cout << "Please load the course data first.\n";
                continue;
            }
            printCourseList(courseList);

        } else if (choice == 3) {
            if (!dataLoaded) {
                cout << "Please load the course data first.\n";
                continue;
            }
            string courseNumber;
            cout << "Enter course number: ";
            cin >> courseNumber;
            Course* course = findCourse(courseList, courseNumber);
            if (course) {
                printCourse(*course);
            } else {
                cout << "Course not found.\n";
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
