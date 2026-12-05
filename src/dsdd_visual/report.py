"""Bounded copyable diagnostic reports."""
import html,os,re,sys,subprocess
from . import __version__
from pathlib import Path

def clean(text,limit=8192):
    value=''.join(c for c in str(text) if c in '\n\t' or ord(c)>=32 and ord(c)!=127)
    return value if len(value)<=limit else value[:limit]+'\n[recortado]'

def fence(text):
    text=clean(text);longest=max((len(x) for x in re.findall(r'`+',text)),default=0);marker='`'*max(3,longest+1);return marker+'\n'+text+'\n'+marker

def report(config,result,cwd=None):
    cwd=Path(cwd or Path.cwd());candidates=[]
    try:children=list(cwd.iterdir())
    except OSError:children=[]
    for path in [cwd/'product.yaml',*(p/'product.yaml' for p in children if p.is_dir())]:
        if path.is_file():candidates.append(str(path))
    def version(command):
        try:return subprocess.run(command,capture_output=True,text=True,timeout=2,env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'}).stdout.strip() or 'desconocido'
        except (OSError,subprocess.TimeoutExpired):return 'desconocido'
    harness_version=version(['git','-C',str(config.dsdd),'rev-parse','HEAD']);uv_version=version(['uv','--version'])
    payload='\n'.join(['# Diagnóstico de DSDD Visual','Se intentó leer una instantánea en modo de solo lectura.',f'- Carpeta: {html.escape(str(cwd))}',f'- Raíz solicitada: {html.escape(str(config.root))}',f'- Harness: {html.escape(str(config.dsdd))}',f'- Estado: {html.escape(str(config.state_dir))}',f'- Visor: {__version__}',f'- Python: {sys.version.split()[0]}',f'- Commit del harness: {harness_version}',f'- uv: {uv_version}',f'- DSDD_ROOT: {html.escape(os.environ.get("DSDD_ROOT", "no definida"))}',f'- Candidatos locales: {html.escape(", ".join(candidates) or "ninguno")}',f'- Código: {result.code}; salida: {result.exit_code}','## Comando',fence(' '.join(map(str,result.command))),'## Salida',fence(result.stdout),'## Error',fence(result.stderr),'Comprueba la ruta del harness, el producto y la configuración antes de volver a intentarlo.'])
    return {'kind':result.code,'markdown':clean(payload,30000)}
