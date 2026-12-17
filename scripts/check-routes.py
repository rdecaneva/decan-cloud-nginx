"""Check ingress or public DNS routes; --trusted requires valid public certificates."""
import argparse,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
mode=p.add_mutually_exclusive_group()
mode.add_argument('--address',help='Connect directly to an ingress IP (default: 127.0.0.1)')
mode.add_argument('--public',action='store_true',help='Use public DNS to check the WAF/CDN route')
p.add_argument('--trusted',action='store_true',help='Require a trusted HTTPS certificate')
a=p.parse_args()
address=a.address or '127.0.0.1'
for item in json.loads((Path(__file__).resolve().parents[1]/'config/routes.json').read_text()):
    host=item['domain']
    for scheme,port,expected in [('http',80,['308']),('https',443,['200','401'] if item['name']=='stats' else ['200','302'] if item['name']=='sso' else ['200'])]:
        cmd=['curl','--noproxy','*','-sS','--retry','5','--retry-all-errors','--retry-delay','1','--max-time','15','--resolve',f'{host}:{port}:{address}','-o','/dev/null','-w','%{http_code}',f'{scheme}://{host}/']
        if a.public:
            resolve_index=cmd.index('--resolve')
            del cmd[resolve_index:resolve_index+2]
        if not a.trusted: cmd.insert(1,'-k')
        r=subprocess.run(cmd,capture_output=True,text=True)
        print(f'{scheme}://{host}: {r.stdout}',flush=True)
        if r.returncode or r.stdout not in expected: raise SystemExit(r.stderr or 'Unexpected HTTP status')
