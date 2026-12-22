/* Execute the actual parser and limiter with deterministic maps and clock.
 * This checks packet behavior, not kernel verifier compatibility. */
#include <linux/bpf.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
struct test_ctx { unsigned long data; unsigned long data_end; };
#define xdp_md test_ctx
#include "../xdp/xdp_ddos_protect.c"
static struct state_slot slots[MAX_SOURCES];
static int missing_slot;
static __u64 counters[7], clock_ns;
static struct scan_policy policy;
void *bpf_map_lookup_elem(void *map,const void *key) {
    if (map==&xdp_stats) return &counters[*(const __u32 *)key];
    if (map==&xdp_policy) return &policy;
    if (map==&syn_windows) return missing_slot ? NULL : &slots[*(const __u32 *)key & (MAX_SOURCES - 1)];
    return NULL;
}
long bpf_map_update_elem(void *map,const void *key,const void *value,unsigned long long flags) {
    (void)map;(void)key;(void)value;(void)flags; return 0;
}
unsigned long long bpf_ktime_get_ns(void) { return clock_ns; }
void bpf_spin_lock(struct bpf_spin_lock *lock) { (void)lock; }
void bpf_spin_unlock(struct bpf_spin_lock *lock) { (void)lock; }
static unsigned char frame[256];
static struct test_ctx ctx;
static struct iphdr *ip;
static struct tcphdr *tcp;
static void reset(void) {
    memset(frame,0,sizeof(frame)); memset(slots,0,sizeof(slots));
    memset(counters,0,sizeof(counters));missing_slot=0;clock_ns=1;
    memset(&policy,0,sizeof(policy));
    struct ethhdr *eth=(void *)frame;eth->h_proto=bpf_htons(ETH_P_IP);
    ip=(void *)(eth+1);ip->version=4;ip->ihl=5;ip->protocol=6;ip->tot_len=bpf_htons(40);
    ip->saddr=bpf_htonl(0x64400002);
    tcp=(void *)(ip+1);tcp->syn=1;tcp->doff=5;
    ctx.data=(unsigned long)frame;ctx.data_end=ctx.data+54;
}
int main(void) {
    reset();
    ((struct ethhdr *)frame)->h_proto=bpf_htons(ETH_P_8021AD);
    ctx.data_end=ctx.data+17;
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ctx.data_end=ctx.data+33;
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ip->version=5;
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ip->tot_len=bpf_htons(39);
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();tcp->doff=6;
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();missing_slot=1;
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    assert(counters[0]==1 && counters[1]==0 && counters[2]==0);
    puts("PASS: incomplete VLAN and IPv4, version, short total, TCP overrun, missing state");
    reset();
    for (int i=0;i<100;i++) assert(xdp_ddos_protect(&ctx)==XDP_PASS);
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    assert(counters[0]==101 && counters[1]==100 && counters[2]==1);
    clock_ns+=WINDOW_NS;
    assert(xdp_ddos_protect(&ctx)==XDP_PASS && slots[2].state.count==1);
    for (int i=1;i<100;i++) assert(xdp_ddos_protect(&ctx)==XDP_PASS);
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();tcp->ack=1;assert(xdp_ddos_protect(&ctx)==XDP_PASS && counters[0]==0);
    reset();assert(xdp_ddos_protect(&ctx)==XDP_PASS);ip->saddr=bpf_htonl(0x64401002);
    assert(xdp_ddos_protect(&ctx)==XDP_PASS && slots[2].state.count==1);
    assert(slots[2].source==ip->saddr);
    reset();
    for (int i=0;i<THRESHOLD;i++) assert(xdp_ddos_protect(&ctx)==XDP_PASS);
    ip->saddr=bpf_htonl(0x64400003);
    assert(xdp_ddos_protect(&ctx)==XDP_PASS);
    ip->saddr=bpf_htonl(0x64400002);
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ctx.data_end-=1;assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ip->tot_len=bpf_htons(65535);assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ip->tot_len=bpf_htons(41);assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ip->ihl=4;assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ip->frag_off=bpf_htons(1);assert(xdp_ddos_protect(&ctx)==XDP_DROP && counters[4]==1);
    reset();ip->frag_off=bpf_htons(0x2000);assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();tcp->doff=4;assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    reset();ip->ihl=6;ip->tot_len=bpf_htons(44);ctx.data_end+=4;
    memmove((char *)ip+24,tcp,20);tcp=(void *)((char *)ip+24);
    assert(xdp_ddos_protect(&ctx)==XDP_PASS && counters[0]==1);
    reset();
    memmove(frame+18,frame+14,40);
    ((struct ethhdr *)frame)->h_proto=bpf_htons(ETH_P_8021Q);
    struct vlan_header *tag=(void *)(frame+14);tag->proto=bpf_htons(ETH_P_IP);
    ctx.data_end+=4;assert(xdp_ddos_protect(&ctx)==XDP_PASS && counters[0]==1);
    reset();((struct ethhdr *)frame)->h_proto=bpf_htons(ETH_P_IPV6);
    assert(xdp_ddos_protect(&ctx)==XDP_PASS && counters[0]==0);
    puts("PASS: threshold, window boundary, ACK, map capacity, truncation, IHL, TCP length, fragments, VLAN, IPv6 scope");
    reset();policy.mode=1;
    for (int i=1;i<=16;i++) { tcp->dest=bpf_htons(i); assert(xdp_ddos_protect(&ctx)==XDP_PASS); }
    assert(counters[5]==1 && counters[6]==0);
    reset();policy.mode=2;
    for (int i=0;i<50;i++) { tcp->dest=bpf_htons(80); assert(xdp_ddos_protect(&ctx)==XDP_PASS); }
    assert(counters[5]==0);
    reset();policy.mode=2;
    for (int i=1;i<8;i++) { tcp->dest=bpf_htons(i); assert(xdp_ddos_protect(&ctx)==XDP_PASS); }
    tcp->dest=bpf_htons(8);assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    assert(counters[5]==1 && counters[6]==1 && counters[2]==1);
    tcp->dest=bpf_htons(80);assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    tcp->ack=1;assert(xdp_ddos_protect(&ctx)==XDP_PASS);tcp->ack=0;
    clock_ns+=SCAN_BLOCK_NS-1;assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    clock_ns++;assert(xdp_ddos_protect(&ctx)==XDP_PASS);
    assert(slots[2].state.port_count==1 && slots[2].state.blocked_until_ns==0);
    reset();policy.mode=2;ip->saddr=bpf_htonl(0x64400001);policy.trusted[0]=ip->saddr;
    for (int i=1;i<=16;i++) { tcp->dest=bpf_htons(i); assert(xdp_ddos_protect(&ctx)==XDP_PASS); }
    assert(counters[5]==0 && counters[6]==0);
    for (int i=16;i<THRESHOLD;i++) assert(xdp_ddos_protect(&ctx)==XDP_PASS);
    assert(xdp_ddos_protect(&ctx)==XDP_DROP);
    assert(counters[2]==1 && counters[6]==0);
    puts("PASS: trusted source remains subject to rate limit");
    reset();policy.mode=1;
    for (int i=1;i<=7;i++) { tcp->dest=bpf_htons(i); assert(xdp_ddos_protect(&ctx)==XDP_PASS); }
    clock_ns+=SCAN_WINDOW_NS;tcp->dest=bpf_htons(8);
    assert(xdp_ddos_protect(&ctx)==XDP_PASS && counters[5]==0 && slots[2].state.port_count==1);
    puts("PASS: XDP scan observe/block, retransmits, eighth port, TTL boundary, ACK bypass, trusted source, fixed window");
}
