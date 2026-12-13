// Deterministic property checks independent of a particular topological order.
#define main adviser_main
#include "../ProjectTwo.cpp"
#undef main
#include <cassert>
#include <random>

using IDs = vector<string>;
using Catalog = unordered_map<string, Course>;
using Graph = unordered_map<string, IDs>;
using Completed = unordered_set<string>;

void checkPlan(const IDs& plan, const Catalog& courses, const Completed& completed,
               const Completed& expected) {
    assert(plan.size() == expected.size());
    unordered_map<string, size_t> position;
    for (size_t i = 0; i < plan.size(); ++i) {
        assert(position.emplace(plan[i], i).second);
        assert(expected.count(plan[i]) == 1 && completed.count(plan[i]) == 0);
    }
    for (const auto& id : plan) {
        for (const auto& p : courses.at(id).prerequisites) {
            assert(completed.count(p) || (position.count(p) && position.at(p) < position.at(id)));
        }
    }
}

int main() {
    mt19937 random(499);
    for (int trial = 0; trial < 100; ++trial) {
        size_t n = 1 + random() % 80;
        Catalog courses;
        Graph graph;
        IDs roots;
        for (size_t i = 0; i < n; ++i) {
            string id = "C" + to_string(i);
            roots.push_back(id);
            courses.emplace(id, Course{id, "Synthetic course", {}});
            graph.emplace(id, IDs{});
        }
        for (size_t i = 0; i < n; ++i) {
            for (size_t j = i + 1; j < n; ++j) {
                if (random() % 9 == 0) {
                    graph.at(roots[i]).push_back(roots[j]);
                    courses.at(roots[j]).prerequisites.push_back(roots[i]);
                }
            }
        }
        shuffle(roots.begin(), roots.end(), random);
        IDs order, cycle;
        string error;
        assert(buildTopologicalOrder(graph, roots, order, cycle, error));
        assert(error.empty() && cycle.empty());
        checkPlan(order, courses, {}, Completed(roots.begin(), roots.end()));
        IDs again;
        assert(buildTopologicalOrder(graph, roots, again, cycle, error) && again == order);
        size_t count = random() % (n + 1);
        string input;
        Completed expectedCompleted;
        for (size_t i = 0; i < count; ++i) {
            if (i) input += ",";
            input += order[i];
            expectedCompleted.insert(order[i]);
        }
        Completed completed;
        assert(parseCompletedCourses(input, courses, completed, error));
        assert(completed == expectedCompleted);
        IDs expectedAvailable;
        for (const auto& id : roots) {
            if (completed.count(id)) continue;
            size_t satisfied = 0;
            for (const auto& p : courses.at(id).prerequisites) satisfied += completed.count(p);
            if (satisfied == courses.at(id).prerequisites.size()) expectedAvailable.push_back(id);
        }
        assert(findAvailableCourses(courses, roots, completed) == expectedAvailable);
        Completed remainingSet;
        for (const auto& id : roots) if (!completed.count(id)) remainingSet.insert(id);
        checkPlan(buildRemainingSequence(order, completed), courses, completed, remainingSet);
        // Independent fixed-point closure oracle; does not reproduce the stack traversal.
        for (const auto& target : roots) {
            Completed closure{target};
            bool changed;
            do {
                changed = false;
                for (const auto& entry : courses) {
                    if (!closure.count(entry.first)) continue;
                    for (const auto& p : entry.second.prerequisites) {
                        changed = closure.insert(p).second || changed;
                    }
                }
            } while (changed);
            for (const auto& id : completed) closure.erase(id);
            IDs plan;
            assert(buildTargetPlan(target, courses, order, completed, plan, error));
            assert(error.empty());
            checkPlan(plan, courses, completed, closure);
        }
        // Add a self-cycle in a possibly disconnected root and validate its witness.
        graph.at(roots.back()).push_back(roots.back());
        assert(!buildTopologicalOrder(graph, roots, order, cycle, error));
        assert(order.empty() && !error.empty() && cycle.size() >= 2 && cycle.front() == cycle.back());
        for (size_t i = 1; i < cycle.size(); ++i) {
            const auto& next = graph.at(cycle[i - 1]);
            assert(find(next.begin(), next.end(), cycle[i]) != next.end());
        }
    }
    IDs order{"stale"}, cycle{"stale"};
    string error = "stale";
    assert(buildTopologicalOrder({}, {}, order, cycle, error));
    assert(order.empty() && cycle.empty() && error.empty());
    cout << "100 seeded DAG scenarios and empty graph passed; every target checked.\n";
}
