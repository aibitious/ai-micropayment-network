"""Run only on disposable loopback test instance with a blank DB and mocked CVE source."""
import json
import httpx
import jsonschema
from agent404.contracts import arguments, NAMES

def verify():
    c=httpx.Client(base_url='http://127.0.0.1:8080',headers={'Accept':'application/json, text/event-stream','x-real-ip':'8.8.8.8','x-404-internal-test':'test-only'})
    def rpc(method,params,id=1):
        msg={'jsonrpc':'2.0','method':method,'params':params}
        if id: msg['id']=id
        r=c.post('/mcp/',json=msg)
        assert r.is_success,(r.status_code,r.text[:300])
        if 'mcp-session-id' in r.headers: c.headers['mcp-session-id']=r.headers['mcp-session-id']
        if not id: return
        body=r.json() if r.text.startswith('{') else json.loads(next(l[6:] for l in r.text.splitlines() if l.startswith('data: ')))
        assert 'result' in body,body
        return body['result']
    init=rpc('initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'lab-test','version':'1'}})
    c.headers['MCP-Protocol-Version']=init['protocolVersion']
    rpc('notifications/initialized',{},None)
    tools={t['name']:t for t in rpc('tools/list',{})['tools']}
    examples=c.get('/v1/examples').json()
    assert len(examples)==32
    for i,(slug,name) in enumerate(NAMES.items(),2):
        sample=examples[name]
        schema=tools[name]['inputSchema']
        assert sample==arguments(slug)==schema['examples'][0]
        jsonschema.validate(sample,schema)
        result=rpc('tools/call',{'name':name,'arguments':sample},i)
        assert not result.get('isError'),(name,result)
        data=result.get('structuredContent') or json.loads(result['content'][0]['text'])
        assert data['status'] in ('ok','issues','verified','not_verified'),(name,data)
    def metrics():
        return c.get('/v1/lab/metrics',headers={'Authorization':'Bearer test-only'}).json()['mcp_v2']['tools']
    assert metrics()==[],metrics()
    del c.headers['x-404-internal-test']
    rpc('tools/call',{'name':'retry_schedule','arguments':arguments('retry_schedule')},70)
    stats=metrics()
    assert len(stats)==1 and stats[0]['networks']==1,stats
    print('MCP HTTP 32/32, schemas, signed exclusion and network tracking passed')

if __name__=='__main__': verify()
