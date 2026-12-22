/* Only called inside the guest after closing the XDP link. No sockets. */
unsigned key = 0, policy[] = {2, 0, 0};
int policy_fd = bpf_object__find_map_fd_by_name(obj, "xdp_policy");
CHECK(policy_fd >= 0 && !bpf_map_update_elem(policy_fd, &key, policy, BPF_ANY));
unsigned char frame[64] = {
    [12]=8, [14]=0x45, [17]=40, [22]=64, [23]=6,
    [26]=192, [27]=0, [28]=2, [29]=25,
    [30]=192, [31]=0, [32]=2, [33]=1,
    [34]=0x80, [36]=0x20, [46]=0x50, [47]=2
};
const unsigned char sequence[] = {1,2,3,4,5,6,7,7,8,1,1,1};
for (unsigned i=0; i<sizeof(sequence); ++i) {
    if (i==11) CHECK(sleep(31)==0);
    frame[29] = i==10 ? 26 : 25;
    frame[37] = sequence[i];
    struct bpf_test_run_opts test = {
        .sz=sizeof(test), .data_in=frame, .data_size_in=sizeof(frame), .repeat=1
    };
    CHECK(!bpf_prog_test_run_opts(prog, &test));
    printf("PORT-CHECK %u %u %u %u\n", i, frame[29], frame[37], test.retval);
    CHECK(test.retval == ((i==8 || i==9) ? XDP_DROP : XDP_PASS));
}
puts("PORT-CHECK recovered");
