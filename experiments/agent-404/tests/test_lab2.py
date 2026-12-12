import pytest
from agent404.lab import run_lab, LabInputError
from agent404.store import Store

def test_batch():
    sample={'robots_txt':'User-agent: *\nDisallow: /internal\n','paths':['/','/internal/item','/']}
    d=run_lab('robots_check',sample)['details']
    assert [r['allowed'] for r in d['results']]==[True,False,True]
    assert d['checked']==3 and d['blocked']==1
    for extra in ({'path':'/'},{'paths':[]},{'paths':['/']*101},{'paths':['https://example.org']}):
        with pytest.raises(LabInputError):
            run_lab('robots_check',{**sample,**extra})

def test_filter_and_return(tmp_path):
    s=Store(str(tmp_path/'lab.db'))
    def record(identity,internal=False):
        s.wave2_event('retry_schedule',identity,'launch','ok','mcp',internal)
    record('net:1')
    with s.connection() as db: db.execute('UPDATE wave2_events SET at=at-86400')
    record('net:1')
    record('net:2',True)
    record('historical')
    record('unknown')
    assert s.mcp_summary()['tools']==[dict(tool='retry_schedule',calls=3,completed=3,
        invalid=0,networks=1,returning_networks=1,unattributed=1)]
