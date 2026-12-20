#include <arpa/inet.h>
#include <netinet/ip.h>
#include <netinet/tcp.h>
#include <netinet/in.h>
#include <stdint.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

int main(void) {
    int fd = socket(AF_INET, SOCK_RAW, IPPROTO_TCP);
    if (fd < 0) return 2;
    int one = 1;
    setsockopt(fd, IPPROTO_IP, IP_HDRINCL, &one, sizeof(one));
    for (int i = 0; i < 128; ++i) {
        unsigned char packet[sizeof(struct ip) + sizeof(struct tcphdr)] = {0};
        struct ip *ip = (struct ip *)packet;
        struct tcphdr *tcp = (struct tcphdr *)(packet + sizeof(*ip));
        ip->ip_v=4; ip->ip_hl=5; ip->ip_ttl=64; ip->ip_p=IPPROTO_TCP;
        ip->ip_len=htons(sizeof(packet)); ip->ip_src.s_addr=inet_addr("192.168.249.3");
        ip->ip_dst.s_addr=inet_addr("192.168.249.1");
        tcp->source=htons(40000+i); tcp->dest=htons(30000+(i%32)); tcp->seq=htonl(i+1);
        tcp->doff=5; tcp->syn=1; tcp->window=htons(65535);
        struct sockaddr_in dst={0}; dst.sin_family=AF_INET; dst.sin_addr.s_addr=ip->ip_dst.s_addr;
        if (sendto(fd, packet, sizeof(packet), 0, (struct sockaddr *)&dst, sizeof(dst)) < 0) return 3;
    }
    write(1, "SYN_SCAN 128\n", 13);
    close(fd); return 0;
}
