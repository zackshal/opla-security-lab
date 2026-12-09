// Fixed-duration, unpinned BPF link on the isolated guest adapter only.
#include <bpf/bpf.h>
#include <bpf/libbpf.h>
#include <linux/if_link.h>
#include <net/if.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#include <time.h>

#define CHECK(test) do { if (!(test)) { fprintf(stderr, "Check failed: %s\n", #test); exit(1); } } while (0)
static void counters(int fd, const char *phase, unsigned id) {
    int count = libbpf_num_possible_cpus();
    CHECK(count > 0 && count <= 4096);
    uint64_t *v = calloc(count, sizeof(*v));
    CHECK(v);
    unsigned long long sum[7] = {0};
    for (unsigned k=0; k<7; ++k) {
        CHECK(bpf_map_lookup_elem(fd, &k, v) == 0);
        for (int i=0; i<count; ++i) sum[k] += v[i];
    }
    free(v);
    struct timespec ts;
    CHECK(clock_gettime(CLOCK_REALTIME,&ts)==0);
    printf("{\"phase\":\"%s\",\"id\":%u,\"utc\":%ld.%09ld,\"stats\":[",phase,id,ts.tv_sec,ts.tv_nsec);
    for (int i=0;i<7;i++) printf("%s%llu", i ? "," : "", sum[i]);
    puts("]}");
    fflush(stdout);
}
static void empty(int idx) {
    struct bpf_xdp_query_opts opts = {.sz=sizeof(opts)};
    CHECK(bpf_xdp_query(idx,0,&opts)==0);
    CHECK(!opts.prog_id && !opts.drv_prog_id && !opts.skb_prog_id && !opts.hw_prog_id);
}
int main(int argc, char **argv) {
    struct stat expected, actual;
    CHECK(argc==2 && !stat("/run/netns/opla-measure",&expected) && !stat("/proc/self/ns/net",&actual));
    CHECK(expected.st_ino==actual.st_ino && expected.st_dev==actual.st_dev);
    int idx=if_nametoindex("enp5s0");
    CHECK(idx>0 && !if_nametoindex("ens1"));
    FILE *f=fopen("/sys/class/net/enp5s0/address","r");
    char mac[32];
    CHECK(f && fgets(mac,sizeof(mac),f) && !strcmp(mac,"52:54:00:6f:70:01\n"));
    fclose(f);
    empty(idx);
    struct bpf_object *obj=bpf_object__open_file(argv[1],NULL);
    CHECK(obj && !libbpf_get_error(obj) && !bpf_object__load(obj));
    struct bpf_program *p=bpf_object__find_program_by_name(obj,"xdp_ddos_protect");
    struct bpf_map *m=bpf_object__find_map_by_name(obj,"xdp_stats");
    CHECK(p && m && bpf_map__type(m)==BPF_MAP_TYPE_PERCPU_ARRAY &&
          bpf_map__value_size(m)==8 && bpf_map__key_size(m)==4 && bpf_map__max_entries(m)==7);
    int prog=bpf_program__fd(p), map=bpf_map__fd(m);
    struct bpf_prog_info info={0};
    unsigned size=sizeof(info);
    CHECK(!bpf_prog_get_info_by_fd(prog,&info,&size));
    struct bpf_link_create_opts opts={.sz=sizeof(opts),.flags=XDP_FLAGS_SKB_MODE};
    int link=bpf_link_create(prog,idx,BPF_XDP,&opts);
    if (link<0) { perror("BPF link"); return 1; }
    unsigned id=0;
    CHECK(!bpf_xdp_query_id(idx,XDP_FLAGS_SKB_MODE,&id) && id==info.id && id);
    counters(map,"before",id);
    sleep(45);
    CHECK(!bpf_xdp_query_id(idx,XDP_FLAGS_SKB_MODE,&id) && id==info.id);
    counters(map,"after",id);
    CHECK(close(link)==0);
    bpf_object__close(obj);
    empty(idx);
    puts("{\"phase\":\"detached\"}");
    return 0;
}
