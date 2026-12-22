from baseline import verify_layer as baseline, require


def verify_layer(layer, tag, lines, events):
    if layer == 'ips':
        extra = {}
        ordinary = []
        for event in events:
            sid = event.get('alert', {}).get('signature_id')
            if sid not in (9001201, 9001202):
                ordinary.append(event)
                continue
            require(event['alert']['action'] == 'blocked' and
                    event['src_ip'] == '192.168.249.2' and
                    event['dest_ip'] == '192.168.249.1' and event['dest_port'] == 8080,
                    'unexpected flow')
            require(sid not in extra, 'duplicate alert')
            method, uri = {9001201: ('GET', '/opla/../index.html'),
                           9001202: ('CONNECT', '192.168.249.1:8080')}[sid]
            require(event['http']['http_method'] == method and event['http']['url'] == uri,
                    'IPS request mismatch')
            extra[sid] = event['flow_id']
        require(len(set(extra.values())) == 2, 'missing IPS flows')
        for method in ('GET', 'CONNECT'):
            require(lines[1].count('NO-REPLY '+method) == 1, 'client response')
        return dict(baseline(layer, tag, lines, ordinary), blocked=extra)
    result = baseline(layer, tag, lines, events)
    times = {}
    for uri in ('/header', '/body'):
        event, = [e for e in events if e['src'] == '192.168.249.2' and e['uri'] == uri]
        require(event['status'] == 408 and 9.5 <= event['request_time'] <= 11.5, uri)
        times[uri] = event['request_time']
    large, = [e for e in events if e['src'] == '192.168.249.2' and e['uri'] == '/large']
    require(any('timed out' in line and 'while sending response' in line and
                'GET /large ' in line for line in lines[0]), 'send timeout')
    require(9.5 <= large['request_time'] <= 12.5, 'send duration')
    times['/large'] = large['request_time']
    return dict(result, timeouts=times)
