"""Validated viewer configuration."""
from dataclasses import dataclass
from pathlib import Path
import argparse,os,tomllib

@dataclass(frozen=True)
class Config:
    root: Path | None
    dsdd: Path
    state_dir: Path | None
    interval: int
    port: int

def load(argv=None,environ=None):
    env=os.environ if environ is None else environ;parser=argparse.ArgumentParser(prog='dsdd-visual');parser.add_argument('--root',type=Path);parser.add_argument('--dsdd',type=Path);parser.add_argument('--state-dir',type=Path);parser.add_argument('--interval',type=int);parser.add_argument('--port',type=int);args=parser.parse_args(argv)
    if 'DSDD_VISUAL_HOST' in env:raise ValueError('host is not configurable')
    location=Path(env.get('XDG_CONFIG_HOME',str(Path.home()/'.config')))/'dsdd-visual/config.toml'
    try:
        with location.open('rb') as f:data=tomllib.load(f)
    except FileNotFoundError:data={}
    if not isinstance(data,dict) or set(data)-{'root','dsdd','state_dir','interval','port'}:raise ValueError('unknown configuration key')
    def pick(attr,envname,default=None):
        value=getattr(args,attr)
        return value if value is not None else env.get(envname,data.get(attr,default))
    try:interval=int(pick('interval','DSDD_VISUAL_INTERVAL',10));port=int(pick('port','DSDD_VISUAL_PORT',8765))
    except (TypeError,ValueError) as exc:raise ValueError('interval and port must be integers') from exc
    if not 1<=interval<=3600 or not 0<=port<=65535:raise ValueError('interval or port out of range')
    raw=pick('dsdd','DSDD_ROOT');root=pick('root','DSDD_VISUAL_ROOT');state=pick('state_dir','DSDD_STATE_DIR')
    if not raw:raise FileNotFoundError('DSDD harness not specified: use --dsdd, DSDD_ROOT or config.toml')
    return Config(Path(root).expanduser().resolve() if root else None,Path(raw).expanduser().resolve(),Path(state).expanduser().resolve() if state else None,interval,port)
