"""Integration checks against the isolated, local huameilun-dev database only."""
from pathlib import Path
import json, urllib.request, urllib.error, subprocess, uuid, base64

ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8081'
COMPOSE=['docker','compose','--env-file',str(ROOT/'.env.local'),'-f',str(ROOT/'deploy/compose.dev.yml')]
checks=[]
def check(label,condition):
    assert condition,label
    checks.append(label); print('PASS',label)
def request(path,method='GET',data=None,token=None,content_type='application/json'):
    headers={'Content-Type':content_type}
    if token: headers['Authorization']='Bearer '+token
    body=data if isinstance(data,bytes) else json.dumps(data,ensure_ascii=False).encode() if data is not None else None
    try: response=urllib.request.urlopen(urllib.request.Request(BASE+path,data=body,method=method,headers=headers),timeout=25)
    except urllib.error.HTTPError as e: response=e
    return json.loads(response.read())
def mysql(sql):
    return subprocess.run(COMPOSE+['exec','-T','mysql','sh','-c','MYSQL_PWD="$MYSQL_PASSWORD" mysql -N -uhuameilun huameilun'],input=sql,encoding='utf-8',check=True,capture_output=True).stdout
def login(username,password):
    captcha=request('/captchaImage')
    answer=subprocess.run(COMPOSE+['exec','-T','redis','sh','-c','REDISCLI_AUTH="$HML_REDIS_PASSWORD" redis-cli --raw GET "$1"','sh','captcha_codes:'+captcha['uuid']],check=True,capture_output=True,encoding='utf-8').stdout.strip()
    result=request('/login','POST',{'username':username,'password':password,'uuid':captcha['uuid'],'code':str(json.loads(answer))})
    assert result['code']==200, 'Local login failed: '+str(result.get('msg'))
    return result['token']
def main():
    credentials=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
    token=login(credentials['username'],credentials['password'])
    check('generated admin password + enabled captcha login',bool(token))
    check('public Chinese product families',request('/public/contents?kind=product&locale=zh-CN')['data']['total']==len(request('/public/categories')['data']))
    check('family filter is applied before pagination',request('/public/contents?kind=product&locale=en&family=home')['data']['total']==sum(c['family']=='home' for c in request('/public/categories')['data']))
    check('anonymous cannot read inquiries',request('/cms/inquiries')['code']==401)
    check('anonymous cannot edit content',request('/cms/contents','POST',{})['code']==401)
    check('unsupported locale rejected',request('/public/contents?kind=product&locale=fr')['code']!=200)
    check('negative pagination rejected',request('/public/contents?kind=product&locale=en&page=-1')['code']!=200)
    check('public has no inquiry listing',request('/public/inquiries')['code']!=200)
    image=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')
    boundary='hml-'+uuid.uuid4().hex
    def upload(payload,filename):
        body=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: image/png\r\n\r\n'.encode()+payload+f'\r\n--{boundary}--\r\n'.encode())
        return request('/cms/media','POST',body,token,'multipart/form-data; boundary='+boundary)
    media=upload(image,'test.png')
    check('image upload has explicit data.url',media['code']==200 and media['data']['url'].startswith('/profile/cms/'))
    check('disguised non-image rejected',upload(b'<script>invalid</script>','fake.png')['code']!=200)
    slug='qa-'+uuid.uuid4().hex
    try:
        for kind in ['product','news','case']:
            content={'kind':kind,'locale':'zh-CN','slug':slug,'category':'outdoor-kitchens' if kind=='product' else None,'title':'QA temporary content','summary':'QA summary','body':'QA body','cover':media['data']['url'],'status':'draft','publishedAt':'2026-01-01 10:00:00'}
            check(kind+' draft creation',request('/cms/contents','POST',content,token)['code']==200)
            rows=request(f'/cms/contents?kind={kind}&locale=zh-CN&search=QA%20temporary',token=token)['data']['rows']
            cid=next(row['id'] for row in rows if row['slug']==slug)
            path=f'/public/contents/{kind}/zh-CN/{slug}'
            check(kind+' draft detail private',request(path)['code']==404)
            check(kind+' saved cover reopened',request('/cms/contents/'+str(cid),token=token)['data']['cover']==media['data']['url'])
            content['status']='published'
            request('/cms/contents/'+str(cid),'PUT',content,token)
            check(kind+' publish visible',request(path)['data']['title']==content['title'])
            check(kind+' locale isolation',request(f'/public/contents/{kind}/en/{slug}')['code']==404)
            content['title']='QA updated title'; content['publishedAt']='2099-01-01 10:00:00'
            request('/cms/contents/'+str(cid),'PUT',content,token)
            check(kind+' future publication private',request(path)['code']==404)
            content['publishedAt']='2026-01-01 10:00:00'; content['cover']=''; content['status']='draft'
            request('/cms/contents/'+str(cid),'PUT',content,token)
            check(kind+' withdrawn detail private',request(path)['code']==404)
            check(kind+' edited title and removed cover persist',request('/cms/contents/'+str(cid),token=token)['data']['title']=='QA updated title' and request('/cms/contents/'+str(cid),token=token)['data']['cover']=='')
            request('/cms/contents/'+str(cid),'DELETE',token=token)
            check(kind+' deleted detail unavailable',request(path)['code']==404)
        reqid=str(uuid.uuid4())
        inquiry={'requestId':reqid,'locale':'en','name':'QA Test','email':'qa@example.invalid','company':'Local integration test','product':'Outdoor kitchen','message':'Testing local enquiry persistence only.','consent':True,'website':''}
        check('inquiry saved',request('/public/inquiries','POST',inquiry)['code']==200)
        check('same inquiry retry is idempotent',request('/public/inquiries','POST',inquiry)['data']['receipt']==reqid)
        inquiry['message']='Different content with same request key.'
        check('idempotency key payload mismatch rejected',request('/public/inquiries','POST',inquiry)['code']==409)
        inquiry['requestId']=str(uuid.uuid4()); inquiry['consent']=False
        check('consent required on server',request('/public/inquiries','POST',inquiry)['code']!=200)
        inquiry['consent']=True; inquiry['website']='spam'
        check('honeypot rejected',request('/public/inquiries','POST',inquiry)['code']!=200)
        saved=request('/cms/inquiries',token=token)['data']['rows']
        lead=next(row for row in saved if row['email']=='qa@example.invalid')
        check('staff can read saved inquiry',lead['name']=='QA Test')
        request('/cms/inquiries/'+str(lead['id']),'PUT',{'status':'contacted','note':'QA internal note'},token)
        check('follow-up persists',any(row['id']==lead['id'] and row['note']=='QA internal note' for row in request('/cms/inquiries?status=contacted',token=token)['data']['rows']))
        # Build a no-permission account only in the isolated test database; remove in finally.
        mysql("INSERT INTO sys_user(user_id,dept_id,user_name,nick_name,user_type,password,status,del_flag) SELECT 999999,103,'qa_restricted','QA Restricted','00',password,'0','0' FROM sys_user WHERE user_id=1;")
        restricted=login('qa_restricted',credentials['password'])
        check('authenticated but unprivileged staff denied inquiries',request('/cms/inquiries',token=restricted)['code']==403)
        check('authenticated but unprivileged staff denied edits',request('/cms/contents','POST',content,restricted)['code']==403)
        request('/logout','POST',{},restricted)
        check('nonexistent update rejected',request('/cms/inquiries/999999999','PUT',{'status':'closed','note':''},token)['code']==404)
    finally:
        mysql(f"DELETE FROM cms_content WHERE slug='{slug}'; DELETE FROM cms_inquiry WHERE email='qa@example.invalid'; DELETE FROM sys_user WHERE user_id=999999 AND user_name='qa_restricted';")
        request('/logout','POST',{},token)
    report={'passed':len(checks),'checks':checks}
    (ROOT/'runtime/api-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{len(checks)} integration checks passed.')
if __name__=='__main__': main()
