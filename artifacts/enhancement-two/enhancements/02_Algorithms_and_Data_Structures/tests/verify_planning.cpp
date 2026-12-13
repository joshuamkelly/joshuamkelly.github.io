#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

#define main adviser_main
#include "../ProjectTwo.cpp"
#undef main
using Strings = std::vector<std::string>;
using Set = std::unordered_set<std::string>;
using Graph = std::unordered_map<std::string, Strings>;
using Catalog = std::unordered_map<std::string, Course>;

int main() {
    unsigned checks = 0;
    auto check = [&](bool condition) { assert(condition); ++checks; };
    Graph g{{"A", {"B", "C"}}, {"B", {"D"}}, {"C", {"D"}}, {"D", {}}, {"X", {}}};
    Strings roots{"D", "C", "B", "A", "X"}, order, cycle;
    std::string error;
    check(buildTopologicalOrder(g, roots, order, cycle, error));
    check(cycle.empty() && error.empty() && order.size() == roots.size());
    check(Set(order.begin(), order.end()) == Set(roots.begin(), roots.end()));
    for (const auto& entry : g) for (const auto& dependent : entry.second)
        check(std::find(order.begin(), order.end(), entry.first) < std::find(order.begin(), order.end(), dependent));
    const auto expected = order;
    check(buildTopologicalOrder(g, roots, order, cycle, error) && order == expected);
    Graph cyclic = g; cyclic.at("D").push_back("A");
    check(!buildTopologicalOrder(cyclic, roots, order, cycle, error));
    check(order.empty() && !error.empty() && cycle.size() >= 2 && cycle.front() == cycle.back());
    for (std::size_t i = 1; i < cycle.size(); ++i) {
        const auto& edges = cyclic.at(cycle[i-1]);
        check(std::find(edges.begin(), edges.end(), cycle[i]) != edges.end());
    }
    Graph self{{"A", {}}, {"X", {"X"}}};
    check(!buildTopologicalOrder(self, {"A", "X"}, order, cycle, error) && cycle == Strings({"X", "X"}) && order.empty());
    check(buildTopologicalOrder(g, roots, order, cycle, error) && cycle.empty() && error.empty());
    Catalog courses{{"A", {"A", "A", {}}}, {"B", {"B", "B", {"A"}}}, {"C", {"C", "C", {"A"}}}, {"D", {"D", "D", {"B", "C"}}}, {"X", {"X", "X", {}}}};
    Set completed{"X"};
    check(parseCompletedCourses(" B, A, A ", courses, completed, error) && completed == Set({"A", "B"}) && error.empty());
    for (const auto& bad : {"B", "A,,B", "A,", ",A", "A,Z", "a", "D,A,B"}) {
        check(!parseCompletedCourses(bad, courses, completed, error) && completed == Set({"A", "B"}) && !error.empty());
    }
    check(findAvailableCourses(courses, roots, completed) == Strings({"C", "X"}));
    auto remaining = buildRemainingSequence(order, completed);
    check(Set(remaining.begin(), remaining.end()) == Set({"C", "D", "X"}));
    Strings plan;
    check(buildTargetPlan("D", courses, order, completed, plan, error) && plan == Strings({"C", "D"}));
    check(buildTargetPlan("B", courses, order, completed, plan, error) && plan.empty() && error.empty());
    check(!buildTargetPlan("Z", courses, order, completed, plan, error) && plan.empty() && !error.empty());
    check(parseCompletedCourses(" \t", courses, completed, error) && completed.empty());
    check(findAvailableCourses(courses, roots, completed) == Strings({"A", "X"}));
    check(buildTargetPlan("D", courses, order, completed, plan, error) && plan.size() == 4 && Set(plan.begin(), plan.end()) == Set({"A", "B", "C", "D"}) && plan.front() == "A" && plan.back() == "D");
    check(parseCompletedCourses("D,C,B,A,X", courses, completed, error));
    check(buildRemainingSequence(order, completed).empty() && findAvailableCourses(courses, roots, completed).empty());
    Graph chain;
    Catalog large;
    Strings ids;
    for (int i = 0; i < 10000; ++i) ids.push_back(std::to_string(i));
    for (std::size_t i = 0; i < ids.size(); ++i) {
        chain.emplace(ids[i], i+1 < ids.size() ? Strings{ids[i+1]} : Strings{});
        large.emplace(ids[i], Course{ids[i], ids[i], i ? Strings{ids[i-1]} : Strings{}});
    }
    check(buildTopologicalOrder(chain, ids, order, cycle, error) && order == ids);
    check(buildTargetPlan(ids.back(), large, order, {}, plan, error) && plan == ids);
    chain.at(ids.back()).push_back(ids.front());
    check(!buildTopologicalOrder(chain, ids, order, cycle, error) && order.empty() && cycle.size() == 10001 && cycle.front() == cycle.back());
    std::cout << checks << " standalone assertions passed\n";
}
