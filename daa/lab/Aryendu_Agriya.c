#include <stdlib.h>
#include <stdio.h>

#define HEAP_MAX 200005

typedef struct {
    int data[HEAP_MAX];
    int size;
} MinHeap;

typedef struct{int s,f,r;} meet;
typedef struct{int val; int ind; meet ev;} swep;

void heap_init(MinHeap *h) { h->size = 0; }
static void swap_int(int *a, int *b) {int t = *a; *a=*b; *b=t;}

static void sift_up(MinHeap *h, int i) {
    while(i>0){
        int p = (i-1)/2;
        if( h->data[p] > h->data[i]) {swap_int(&h->data[p], &h->data[i]); i = p; }
        else break;
    }
}
static void sift_down(MinHeap *h, int i) {
    int n = h->size, s = i;
    if (2*i+1 < n && h->data[2*i+1] < h->data[s]) s = 2*i+1;
    if (2*i+2 < n && h->data[2*i+2] < h->data[s]) s = 2*i+2;
    if(s!=i) {swap_int(&h->data[i], &h->data[s]); sift_down(h,s); }
}
void heap_insert(MinHeap *h, int v) {
    h->data[h->size++] = v;
    sift_up(h, h->size - 1);
}
int heap_extract_min(MinHeap *h) {
    int mn = h->data[0];
    h->data[0] = h->data[--h->size];
    if(h->size)sift_down(h,0);
    return mn;
}
int heap_peek(MinHeap *h) { return h->data[0]; }
/* Build from array in O(n) */
void heap_build(MinHeap *h, int *a, int n) {
    h->size = n;
    for(int i=0; i<n; i++) h->data[i] = a[i];
    for(int i=n/2 -1; i>=0; i--) sift_down(h,i);
}
static int meet_cmp(const void*a, const void*b){return ((meet*)a)->s - ((meet*)b)->s; }
static int int_cmp(const void*a, const void*b){ return ((int*)a) - ((int*)b);}

static int part(int *a, int l, int r){
    int pv = a[r], i =l-1;
    for (int j=1; j<r; j++) if(a[j]<= pv) swap_int(&a[++i], &a[j]);
    swap_int(&a[i+1], &a[r]);
    return i+1;
}

void quick_sort( int *a, int l, int r) {
    if (l >= r) return;
    int p = part(a, l ,r);
    quick_sort(a,l,p-1);
    quick_sort(a, p+1, r);
}

int min_halls(meet *meets, int n) {
    qsort(meets, n, sizeof(meet), meet_cmp);
    MinHeap pq; heap_init(&pq);
    for (int i=0; i<n; i++){
        if(pq.size>0&&heap_peek(&pq)<=meets[i].s) heap_extract_min(&pq);
        heap_insert(&pq, meets[i].f);
    }
    return pq.size; 
}

int main(){
    int n;
    meet* meets1;
    meet* meets2; 
    meets1 = (meet *) malloc(sizeof(meet)*n);
    meets2 = (meet *) malloc(sizeof(meet)*n);

    //Read n and the initialise duplicate lists. We are maintaining a second list to output meetings in the right order

    int k = min_halls(meets1, n);

    int halls[k];
    swep* sweep[2*n];

    for(int i=0; i<n;i++){
        sweep[i]->val = meets2[i].s;
        sweep[i]->ev = meets2[i];
        
        sweep[i+1]->val = meets2[i+1].f;
        sweep[i+1]->ev = meets2[i+1];
    }

    qsort(sweep, 2*n, sizeof(int), int_cmp); // sort the sweep array in increasing order of val for each swep

    for(int i=0; i < 2*n; i++){
        if(sweep[i]->val == sweep[i]->ev.s){
            int index = 0;
            for(int i=0; i <k; i++){
                if(halls[i]==0){
                    index = i;
                    break;
                }
            }
            sweep[i]->ev.r = index + 1;
        }
        else if(sweep[i]->val == sweep[i]->ev.f){
            halls[sweep[i]->ind - 1] = 0;
        }
    }

    printf("%d\n",k);
    for(int i=0; i<n; i++){
        printf("%d", meets2[i].r);
    }
    return 0;
}