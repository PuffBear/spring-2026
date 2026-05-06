/*
 * Area of Union of Rectangles
 * Uses sweep line + segment tree approach
 * Input: first line = n (number of rectangles)
 *        next n lines = x1 y1 x2 y2 for each rectangle
 * Output: total area covered by the union
 */

#include <iostream>
#include <fstream>
#include <vector>
#include <algorithm>
using namespace std;

// event for the sweep line - each rectangle edge becomes an event
struct Event {
    int x, y1, y2, type; // type: +1 = left edge, -1 = right edge
};

// sorts events left to right; at the same x, additions come before removals
// so the area strip is counted before any edges are closed
bool cmpEvents(const Event &a, const Event &b) {
    if (a.x != b.x) return a.x < b.x;
    return a.type > b.type; // additions before removals at same x
}

// segment tree arrays (global so we dont worry about passing them around)
int cnt[800005];    // how many rects fully cover this segment
int active[800005]; // total active y-length in this node
vector<int> ys;     // compressed y values

// recomputes active[node] (covered y-length) after cnt changes:
//   - if this node is fully covered, the whole interval [ys[lo], ys[hi]] is active
//   - if it's a leaf with no coverage, nothing is active
//   - otherwise, merge the covered lengths from both children
void pushUp(int node, int lo, int hi) {
    if (cnt[node] > 0) {
        active[node] = ys[hi] - ys[lo];
    } else if (lo + 1 == hi) {
        active[node] = 0; // leaf with no coverage
    } else {
        active[node] = active[2*node] + active[2*node+1];
    }
}

// adds val (+1 or -1) to every segment tree node covering [l, r)
// val=+1 when a rectangle's left edge is swept, val=-1 for the right edge
// after modifying cnt, calls pushUp to keep active[] up to date
void update(int node, int lo, int hi, int l, int r, int val) {
    if (r <= lo || hi <= l) return;
    if (l <= lo && hi <= r) {
        cnt[node] += val;
    } else {
        int mid = (lo + hi) / 2;
        update(2*node, lo, mid, l, r, val);
        update(2*node+1, mid, hi, l, r, val);
    }
    pushUp(node, lo, hi);
}

int main(int argc, char* argv[]) {
    // open input file (default: input.txt)
    string filename = (argc > 1) ? argv[1] : "input.txt";
    ifstream fin(filename);
    if (!fin) {
        cerr << "Could not open file: " << filename << endl;
        return 1;
    }
    istream &in = fin;

    int n;
    in >> n;

    vector<Event> events;
    
    for (int i = 0; i < n; i++) {
        int x1, y1, x2, y2;
        in >> x1 >> y1 >> x2 >> y2;
        // make sure coords are in order
        if (x1 > x2) swap(x1, x2);
        if (y1 > y2) swap(y1, y2);

        events.push_back({x1, y1, y2, 1});
        events.push_back({x2, y1, y2, -1});
        ys.push_back(y1);
        ys.push_back(y2);
    }

    // compress y coordinates
    sort(ys.begin(), ys.end());
    ys.erase(unique(ys.begin(), ys.end()), ys.end());
    int m = ys.size(); // number of distinct y values

    sort(events.begin(), events.end(), cmpEvents);

    // init segment tree arrays to 0
    fill(cnt, cnt + 4*m, 0);
    fill(active, active + 4*m, 0);

    long long area = 0;
    int prevX = events[0].x;

    for (int i = 0; i < (int)events.size(); i++) {
        // accumulate area from the strip between prevX and current x
        int dx = events[i].x - prevX;
        area += (long long)dx * active[1]; // active[1] = root of seg tree

        // find compressed indices for this event's y range
        int li = lower_bound(ys.begin(), ys.end(), events[i].y1) - ys.begin();
        int ri = lower_bound(ys.begin(), ys.end(), events[i].y2) - ys.begin();
        update(1, 0, m - 1, li, ri, events[i].type);

        prevX = events[i].x;
    }

    cout << area << endl;
    return 0;
}