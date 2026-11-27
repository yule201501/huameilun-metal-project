"""Seed / verify a temporary marker around restarting the isolated local stack."""
from pathlib import Path
import importlib.util,json,sys,uuid,base64,urllib.request
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
state=ROOT/'runtime/persistence-marker.json'
credentials=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
token=api.login(credentials['username'],credentials['password'])
def upload():
    boundary='hml-'+uuid.uuid4().hex
    image=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')
    body=f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="a.png"\r\nContent-Type: image/png\r\n\r\n'.encode()+image+f'\r\n--{boundary}--\r\n'.encode()
    result=api.request('/cms/media','POST',body,token,'multipart/form-data; boundary='+boundary)
    assert result['code']==200
    return result['data']['url']
if sys.argv[1]=='seed':
    assert not state.exists(),'Existing verification marker needs checking first'
    slug='persist-'+uuid.uuid4().hex
    first,second=upload(),upload()
    assert first!=second
    content={'kind':'product','locale':'en','slug':slug,'category':'outdoor-kitchens','title':slug,'summary':'Temporary QA marker','body':'Temporary QA marker','cover':first,'status':'draft','publishedAt':'2026-01-01 08:00:00'}
    assert api.request('/cms/contents','POST',content,token)['code']==200
    cid=api.request('/cms/contents?kind=product&locale=en&search='+slug,token=token)['data']['rows'][0]['id']
    def listed(): return api.request('/public/contents?kind=product&locale=en&search='+slug)['data']['total']
    assert listed()==0
    content['cover']=second;content['status']='published'
    assert api.request('/cms/contents/'+str(cid),'PUT',content,token)['code']==200
    assert listed()==1
    assert api.request('/public/contents/product/en/'+slug)['data']['cover']==second
    content['status']='draft';api.request('/cms/contents/'+str(cid),'PUT',content,token)
    assert listed()==0
    content['status']='published';api.request('/cms/contents/'+str(cid),'PUT',content,token)
    request_id=str(uuid.uuid4())
    lead={'requestId':request_id,'locale':'en','name':'Persistence QA','email':'persistence-qa@example.invalid','company':'','product':'','message':'Temporary marker for restart verification.','consent':True,'website':''}
    assert api.request('/public/inquiries','POST',lead)['code']==200
    state.write_text(json.dumps({'slug':slug,'id':cid,'cover':second,'requestId':request_id}),encoding='utf-8')
    print('PASS draft/published/withdrawn list visibility and replacement cover. Marker ready for restart.')
elif sys.argv[1]=='verify':
    marker=json.loads(state.read_text())
    assert api.request('/public/contents/product/en/'+marker['slug'])['data']['cover']==marker['cover']
    image=urllib.request.urlopen(api.BASE+marker['cover']).read()
    assert image.startswith(b'\x89PNG')
    assert api.mysql("SELECT COUNT(*) FROM cms_inquiry WHERE request_id='"+marker['requestId']+"';").strip()=='1'
    api.request('/cms/contents/'+str(marker['id']),'DELETE',token=token)
    assert api.request('/public/contents?kind=product&locale=en&search='+marker['slug'])['data']['total']==0
    api.mysql("DELETE FROM cms_inquiry WHERE request_id='"+marker['requestId']+"';")
    state.unlink()
    (ROOT/'runtime/persistence-checks.json').write_text(json.dumps({'passed':True,'checks':['draft list hidden','published list visible','withdrawn list hidden','cover replacement persisted','content after restart','media after restart','inquiry after restart','deleted list hidden']}),encoding='utf-8')
    print('PASS content, media and inquiry survive restart; marker removed and deleted list empty.')
api.request('/logout','POST',{},token)
