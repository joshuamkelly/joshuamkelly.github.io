#ifndef CS499_COURSE_PLANNING_HPP
#define CS499_COURSE_PLANNING_HPP

// Course planning functions: include after the existing Course and trim definitions.
// These functions operate on a structurally validated catalog.
#include <cstddef>
#include <algorithm>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

struct DfsFrame {
    std::string courseId;
    std::size_t nextNeighbor = 0;
};

enum class VisitState { Unvisited, Active, Finished };

// Expected O(V + E) time, O(V) auxiliary storage for bounded IDs.
// Hash collisions and variable-length string operations can increase time.
// Input: validated vertices and prerequisite -> dependent edges.
// Success: complete prerequisite-first order, empty cycle and error.
// Failure: empty order, complete closed cycle path, explanatory error.
inline bool buildTopologicalOrder(
    const std::unordered_map<std::string, std::vector<std::string>>& dependents,
    const std::vector<std::string>& courseOrder,
    std::vector<std::string>& topologicalOrder,
    std::vector<std::string>& cycle,
    std::string& error) {
    topologicalOrder.clear();
    cycle.clear();
    error.clear();

    std::unordered_map<std::string, VisitState> states;
    states.reserve(courseOrder.size());
    for (const auto& id : courseOrder) {
        states.emplace(id, VisitState::Unvisited);
    }

    std::vector<DfsFrame> stack;
    stack.reserve(courseOrder.size());
    topologicalOrder.reserve(courseOrder.size());

    for (const auto& root : courseOrder) {
        if (states.at(root) != VisitState::Unvisited) {
            continue;
        }
        states.at(root) = VisitState::Active;
        stack.push_back({root, 0});

        while (!stack.empty()) {
            DfsFrame& frame = stack.back();
            const auto& neighbors = dependents.at(frame.courseId);

            if (frame.nextNeighbor == neighbors.size()) {
                states.at(frame.courseId) = VisitState::Finished;
                topologicalOrder.push_back(frame.courseId);
                stack.pop_back();
                continue;
            }

            // Advance the frame before pushing another frame.
            const std::string& neighbor = neighbors[frame.nextNeighbor++];
            VisitState& state = states.at(neighbor);
            if (state == VisitState::Finished) {
                continue;
            }
            if (state == VisitState::Active) {
                bool inCycle = false;
                for (const auto& active : stack) {
                    if (active.courseId == neighbor) {
                        inCycle = true;
                    }
                    if (inCycle) {
                        cycle.push_back(active.courseId);
                    }
                }
                cycle.push_back(neighbor);
                error = "Circular prerequisite dependency: ";
                for (std::size_t i = 0; i < cycle.size(); ++i) {
                    if (i != 0) {
                        error += " -> ";
                    }
                    error += cycle[i];
                }
                topologicalOrder.clear();
                return false;
            }
            state = VisitState::Active;
            stack.push_back({neighbor, 0});
        }
    }

    std::reverse(topologicalOrder.begin(), topologicalOrder.end());
    return true;
}

// Expected O(Bc + K + Ec) time and O(K) structural auxiliary space; see COMPLEXITY.md.
// Blank input means none. Other input is comma-separated, trimmed, case-sensitive
// IDs. Reject empty fields, unknown IDs, or missing completed prerequisites.
// Deduplicate repeated IDs. On failure, leave completed unchanged.
inline bool parseCompletedCourses(
    const std::string& input,
    const std::unordered_map<std::string, Course>& courses,
    std::unordered_set<std::string>& completed,
    std::string& error) {
    error.clear();
    std::unordered_set<std::string> candidate;
    std::vector<std::string> inputOrder;

    if (!trim(input).empty()) {
        std::size_t start = 0;
        while (true) {
            const auto comma = input.find(',', start);
            const std::string id = trim(input.substr(start,
                comma == std::string::npos ? std::string::npos : comma - start));
            if (id.empty()) {
                error = "Empty completed-course ID.";
                return false;
            }
            if (courses.find(id) == courses.end()) {
                error = "Unknown completed course '" + id + "'.";
                return false;
            }
            if (candidate.insert(id).second) {
                inputOrder.push_back(id);
            }
            if (comma == std::string::npos) {
                break;
            }
            start = comma + 1;
        }
    }

    for (const auto& id : inputOrder) {
        for (const auto& prerequisite : courses.at(id).prerequisites) {
            if (candidate.find(prerequisite) == candidate.end()) {
                error = "Completed course '" + id +
                        "' is missing completed prerequisite '" + prerequisite + "'.";
                return false;
            }
        }
    }
    completed.swap(candidate);
    return true;
}

// Expected O(V + E) time; result stores at most V identifiers.
// Preconditions: structurally valid catalog and validated completed set.
// Return unfinished courses whose direct prerequisites are all completed,
// preserving courseOrder. Do not mark recommended courses as completed.
inline std::vector<std::string> findAvailableCourses(
    const std::unordered_map<std::string, Course>& courses,
    const std::vector<std::string>& courseOrder,
    const std::unordered_set<std::string>& completed) {
    std::vector<std::string> available;
    for (const auto& id : courseOrder) {
        if (completed.find(id) != completed.end()) {
            continue;
        }
        bool eligible = true;
        for (const auto& prerequisite : courses.at(id).prerequisites) {
            if (completed.find(prerequisite) == completed.end()) {
                eligible = false;
                break;
            }
        }
        if (eligible) {
            available.push_back(id);
        }
    }
    return available;
}

// Expected O(V) filtering time; result stores at most V identifiers.
// Preconditions: valid full-catalog topological order and completed set.
// Keep the supplied order, excluding completed IDs.
inline std::vector<std::string> buildRemainingSequence(
    const std::vector<std::string>& topologicalOrder,
    const std::unordered_set<std::string>& completed) {
    std::vector<std::string> remaining;
    for (const auto& id : topologicalOrder) {
        if (completed.find(id) == completed.end()) {
            remaining.push_back(id);
        }
    }
    return remaining;
}

// Expected O(V + Vt + Et) here; building the supplied full order costs O(V + E).
// Closure and stack require O(Vt) structural space, plus the output plan.
// Preconditions: acyclic catalog, valid full topological order and completed set.
// Reject an unknown target with an empty plan and explanatory error.
// Traverse prerequisite lists backward using a stack and visited set, then
// filter the full topological order to the closure, excluding completed IDs.
// A completed target succeeds with an empty plan and empty error.
inline bool buildTargetPlan(
    const std::string& target,
    const std::unordered_map<std::string, Course>& courses,
    const std::vector<std::string>& topologicalOrder,
    const std::unordered_set<std::string>& completed,
    std::vector<std::string>& plan,
    std::string& error) {
    plan.clear();
    error.clear();
    if (courses.find(target) == courses.end()) {
        error = "Unknown target course '" + target + "'.";
        return false;
    }
    if (completed.find(target) != completed.end()) {
        return true;
    }

    std::unordered_set<std::string> required;
    std::vector<std::string> stack;
    required.insert(target);
    stack.push_back(target);
    while (!stack.empty()) {
        const std::string id = stack.back();
        stack.pop_back();
        for (const auto& prerequisite : courses.at(id).prerequisites) {
            if (required.insert(prerequisite).second) {
                stack.push_back(prerequisite);
            }
        }
    }
    for (const auto& id : topologicalOrder) {
        if (required.find(id) != required.end() &&
            completed.find(id) == completed.end()) {
            plan.push_back(id);
        }
    }
    return true;
}

#endif
