"""Personal App Factory prototype. No credentials required for offline tests."""
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, HTTPRedirectHandler, build_opener

LABEL = 'factory-approved'
MARKER = '<!-- APP_FACTORY_REQUEST_V1 -->'
LOCK = '<!-- APP_FACTORY_LOCK_V1 '
RESULT = '<!-- APP_FACTORY_RESULT_V1 '
FIELDS = {'schema_version', 'repo_name', 'app_name', 'description', 'visibility', 'decision'}

class FactoryError(Exception):
    pass

def require(condition, message):
    if not condition:
        raise FactoryError(message)

def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, 'Duplicate JSON keys.')
        result[k] = v
    return result

def parse(body):
    require(isinstance(body, str) and len(body) <= 16000, 'Invalid issue body.')
    pattern = re.escape(MARKER) + r'\s*~~~json\s*\n(.*?)\n~~~'
    blocks = re.findall(pattern, body, re.S)
    require(len(blocks) == 1 and body.count(MARKER) == 1, 'Exactly one request block required.')
    try:
        d = json.loads(blocks[0], object_pairs_hook=unique)
    except (ValueError, TypeError):
        raise FactoryError('Invalid JSON.') from None
    require(isinstance(d, dict), 'Invalid schema.')
    public = d.get('visibility') == 'public'
    require(set(d) == FIELDS | ({'public_repo_ack'} if public else set()), 'Unexpected or missing fields.')
    require(type(d['schema_version']) is int and d['schema_version'] == 1, 'Unsupported schema.')
    require(d['decision'] == 'adopted' and d['visibility'] in ('private', 'public'), 'Adoption and visibility required.')
    require(not public or d['public_repo_ack'] is True, 'Explicit public acknowledgement required.')
    slug = d['repo_name']
    require(isinstance(slug, str) and re.fullmatch(r'[a-z][a-z0-9-]{2,48}[a-z0-9]', slug) and slug not in {'app-factory','app-factory-basic','app-factory-template','session-deck','replace-this-slug'}, 'Invalid or reserved repo name.')
    for key, limit in [('app_name',80),('description',200)]:
        val = d[key]
        require(isinstance(val,str) and 1 <= len(val.strip()) <= limit and not any(ord(c)<32 or ord(c)==127 for c in val), 'Invalid name or description.')
    return d

def validate_factory(repo, repository, actor):
    require(isinstance(repo,dict), 'Invalid factory metadata.')
    owner = repo.get('owner', {})
    login = owner.get('login', '')
    require(owner.get('type') == 'User' and repo.get('private') is True, 'Only private personal factories are supported.')
    require(isinstance(login,str) and re.fullmatch(r'[A-Za-z0-9-]+',login), 'Invalid owner.')
    require(repo.get('full_name') == repository and repository.split('/')[0].lower() == login.lower(), 'Factory mismatch.')
    require(actor == login, 'Only the owner may dispatch.')
    require(repo.get('default_branch') == 'main', 'Default branch must be main.')
    return login

def validate_issue(issue, owner, n):
    require(isinstance(issue,dict) and issue.get('number') == n and type(issue.get('id')) is int and isinstance(issue.get('title'),str), 'Issue identity mismatch.')
    require(issue.get('user',{}).get('login') == owner, 'Only the owner may file.')
    require(issue.get('state') == 'open' and 'pull_request' not in issue, 'Open issue required.')
    require(any(x.get('name') == LABEL for x in issue.get('labels',[])), 'Preparation label required.')
    return parse(issue.get('body'))

def approval_digest(repository, n, snapshot):
    # Include the full visible title/body; never emit untrusted issue text to workflow logs.
    return hashlib.sha256(json.dumps(['dispatch-v2',repository,n,snapshot['id'],snapshot['title'],snapshot['body']],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

class NoRedirect(HTTPRedirectHandler):
    """Do not forward authentication on redirected API requests."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def api(token, method, path, payload=None):
    require(bool(token), 'Required credential missing.')
    req = Request('https://api.github.com'+path, method=method,
        headers={'Authorization':'Bearer '+token, 'Accept':'application/vnd.github+json', 'X-GitHub-Api-Version':'2026-03-10','User-Agent':'personal-app-factory','Content-Type':'application/json'},
        data=None if payload is None else json.dumps(payload).encode())
    try:
        with build_opener(NoRedirect()).open(req, timeout=20) as res:
            return res.status, json.load(res)
    except HTTPError as e:
        if e.code == 404 and method == 'GET':
            return 404, None
        raise FactoryError(f'GitHub API rejected {method}: HTTP {e.code}.') from None
    except (URLError, TimeoutError, ValueError):
        raise FactoryError('GitHub response not confirmed; inspect before retrying.') from None

def verify_live(token, path, snapshot, owner):
    status, live = api(token,'GET',path)
    require(status == 200 and isinstance(live,dict) and all(live.get(k) == snapshot.get(k) for k in ('id','number','title','body')) and live.get('user',{}).get('login') == owner and live.get('state') == 'open' and 'pull_request' not in live and any(x.get('name') == LABEL for x in live.get('labels',[])), 'Issue changed or approval withdrawn. 未送信。申請内容と承認を再確認してください。')

def create_from_snapshot(repository, owner, n, snapshot, issue_token, creator_token, *, allow_public=False):
    data = validate_issue(snapshot,owner,n)
    require(data['visibility'] == 'private' or allow_public is True, 'Public creation is disabled. Owner must explicitly enable it.')
    require(data['repo_name'].lower() != repository.split('/')[1].lower(), 'Cannot create factory itself.')
    require(bool(issue_token) and bool(creator_token), 'Required credential missing.')
    p = f'/repos/{repository}/issues/{n}'
    verify_live(issue_token,p,snapshot,owner)
    status, me = api(creator_token,'GET','/user')
    require(status == 200 and me.get('login','').lower() == owner.lower(), 'Creator token belongs to another account.')
    digest = approval_digest(repository,n,snapshot)
    lock = LOCK+digest+' -->'
    cp = p+'/comments?per_page=100'
    status, comments = api(issue_token,'GET',cp)
    require(status == 200 and isinstance(comments,list) and len(comments)<98, '未送信。承認・結果の記録枠が不足しているか、コメントを確認できません。履歴と作成先を確認してください。')
    # A previous attempt, even if unsuccessful, blocks automatic replay. Manual verification is required.
    require(not any(isinstance(c,dict) and c.get('user',{}).get('login') == 'github-actions[bot]' and any(marker in (c.get('body') or '') for marker in (LOCK, RESULT)) for c in comments), 'Prior approval attempt exists; inspect manually. No automatic replay.')
    dest = f"/repos/{owner}/{data['repo_name']}"
    status, _ = api(creator_token,'GET',dest)
    require(status == 404, 'Destination already exists or is not safely available.')
    status, _ = api(issue_token,'POST',p+'/comments',{'body':lock+'\nApproval frozen. Do not retry without manual inspection.'})
    require(status == 201, 'Approval record not saved.')
    status, comments = api(issue_token,'GET',cp)
    require(status == 200 and isinstance(comments,list) and len(comments)<100 and [c.get('body','').split('\n')[0] for c in comments if c.get('user',{}).get('login')=='github-actions[bot]' and LOCK in (c.get('body') or '')] == [lock], '未送信。承認記録を確認できません。再実行せず履歴を確認してください。')
    verify_live(issue_token,p,snapshot,owner)
    status, live_factory = api(issue_token, 'GET', f'/repos/{repository}')
    require(status == 200, 'Factory metadata unavailable.')
    validate_factory(live_factory,repository,owner)
    # Check approval once more after the factory readback, as close to POST as possible.
    verify_live(issue_token,p,snapshot,owner)
    private = data['visibility']=='private'
    try:
        status, created = api(creator_token,'POST','/user/repos',{'name':data['repo_name'],'description':data['description'],'private':private,'auto_init':True,'has_issues':True,'has_wiki':False,'has_projects':False})
        def matches(obj):
            return isinstance(obj,dict) and obj.get('full_name','').lower()==f"{owner}/{data['repo_name']}".lower() and obj.get('private') is private and type(obj.get('id')) is int
        require(status == 201 and matches(created), 'Creation response not confirmed; inspect manually.')
        status, confirmed = api(creator_token,'GET',dest)
        require(status == 200 and matches(confirmed) and confirmed['id']==created['id'], 'Destination readback not confirmed; inspect manually.')
    except (FactoryError, AttributeError, TypeError, KeyError) as exc:
        raise FactoryError('成否不明。再実行せず、所有者と公開範囲を確認してください。 ' + (str(exc) if isinstance(exc,FactoryError) else '')) from None
    try:
        status, _ = api(issue_token,'POST',p+'/comments',{'body':RESULT+digest+' -->\nRepository ID: '+str(confirmed['id'])+'\nRepository created and read back. Visibility: '+data['visibility']+'. Initialize separately.'})
        require(status == 201, 'Creation confirmed but result record failed; inspect manually.')
        status, comments = api(issue_token,'GET',cp)
        require(status == 200 and isinstance(comments,list) and len(comments)<100 and any(c.get('user',{}).get('login')=='github-actions[bot]' and (c.get('body') or '').split('\n')[0] == RESULT+digest+' -->' for c in comments), 'Creation confirmed but result readback failed; inspect manually.')
    except (FactoryError, AttributeError, TypeError, KeyError) as exc:
        raise FactoryError('作成済み。記録を確認できません。再作成せず、本人の非公開台帳に記録してください。 ' + (str(exc) if isinstance(exc,FactoryError) else '')) from None
    return data['visibility']

def dispatch(event, repository, actor, issue_token, creator_token=None, *, enabled=False, isolated=False, allow_public=False):
    owner = validate_factory(event.get('repository',{}),repository,actor)
    require(event.get('sender',{}).get('login') == owner, 'Only the owner may dispatch.')
    inputs = event.get('inputs',{})
    mode = inputs.get('mode')
    require(mode in ('prepare','create'), 'Invalid dispatch mode.')
    raw_n = inputs.get('issue_number','')
    require(isinstance(raw_n,str) and re.fullmatch(r'[1-9][0-9]{0,9}',raw_n), 'Invalid issue number.')
    n = int(raw_n)
    if mode == 'create':
        require(enabled is True and isolated is True, 'Factory disabled or owner-only control boundary not attested.')
        require(inputs.get('confirm_create') == 'true', 'Explicit create confirmation required.')
        require(isinstance(inputs.get('digest'),str) and re.fullmatch(r'[a-f0-9]{64}',inputs['digest']), 'Review digest required.')
    status, live_factory = api(issue_token,'GET',f'/repos/{repository}')
    require(status == 200, 'Factory metadata unavailable.')
    validate_factory(live_factory,repository,actor)
    status, snapshot = api(issue_token,'GET',f'/repos/{repository}/issues/{n}')
    require(status == 200, 'Issue not available.')
    data = validate_issue(snapshot,owner,n)
    require(data['repo_name'].lower() != repository.split('/')[1].lower(), 'Cannot create factory itself.')
    require(data['visibility'] == 'private' or allow_public is True, 'Public creation is disabled.')
    digest = approval_digest(repository,n,snapshot)
    if mode == 'prepare':
        # Only GET requests and validated fields. No creator credential needed.
        return {'mode':'prepare','issue_number':n,'repo_name':data['repo_name'],'visibility':data['visibility'],'digest':digest}
    require(inputs.get('repo_name') == data['repo_name'] and inputs.get('visibility') == data['visibility'] and inputs['digest'] == digest, 'Approval inputs do not match the current issue.')
    return {'mode':'create','visibility':create_from_snapshot(repository,owner,n,snapshot,issue_token,creator_token,allow_public=allow_public)}

def main():
    try:
        require(os.environ.get('GITHUB_EVENT_NAME') == 'workflow_dispatch','Manual dispatch required; legacy label events cannot create.')
        require(os.environ.get('GITHUB_REF') == 'refs/heads/main','Run from main only.')
        require(os.environ.get('GITHUB_RUN_ATTEMPT') == '1','Reruns cannot create repositories.')
        require(os.environ.get('GITHUB_TRIGGERING_ACTOR') == os.environ.get('GITHUB_REPOSITORY_OWNER'), 'Only the original owner may trigger.')
        event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
        result=dispatch(event,os.environ['GITHUB_REPOSITORY'],os.environ['GITHUB_ACTOR'],os.environ.get('APP_FACTORY_ISSUE_TOKEN',''),os.environ.get('APP_FACTORY_REPO_CREATOR',''),enabled=os.environ.get('FACTORY_ENABLED')=='true',isolated=os.environ.get('FACTORY_CONTROL_ISOLATED')=='true',allow_public=os.environ.get('FACTORY_ALLOW_PUBLIC')=='true')
        print(json.dumps(result,ensure_ascii=True))
        if result['mode']=='prepare':
            summary=os.environ.get('GITHUB_STEP_SUMMARY')
            if summary:
                with open(summary,'a',encoding='utf-8') as out:
                    out.write('## Reviewed request (read-only)\n\n')
                    for key in ('issue_number','repo_name','visibility','digest'):
                        out.write('- '+key+': `'+str(result[key])+'`\n')
                    out.write('\nReview the actual issue in GitHub. Copy these fields into a NEW create run only after owner approval.\n')
        return 0
    except FactoryError as e:
        print('App Factory: '+str(e),file=sys.stderr)
        return 2
    except Exception:
        print('App Factory: unexpected failure; inspect before retrying.',file=sys.stderr)
        return 2

if __name__=='__main__':
    sys.exit(main())
