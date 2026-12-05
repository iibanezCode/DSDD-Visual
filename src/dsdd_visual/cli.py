"""Launch the loopback viewer; exit only when no single product can be identified."""
import json,shutil,signal,sys,threading
from pathlib import Path
from .config import load
from .cycle import Cycle
from .server import Server

DISCOVERY_MESSAGES=('Cannot discover a DSDD product','Multiple products match')
def scope_failure(result,config=None):
    """True when no single product can be identified (A2); any later failure keeps the service alive (A3)."""
    if result is None:return False
    if config is not None and config.root is not None and not (Path(config.root)/'product.yaml').is_file():return True
    return result.code=='harness-failed' and any(m in (result.stdout or '') for m in DISCOVERY_MESSAGES)

def main(argv=None):
    try:config=load(argv)
    except FileNotFoundError as exc:print(str(exc),file=sys.stderr);return 6
    except (ValueError,OSError) as exc:print(f'Configuración inválida: {exc}',file=sys.stderr);return 2
    if not (config.dsdd/'scripts/workflow.py').is_file():print(f'Harness no encontrado: {config.dsdd}',file=sys.stderr);return 6
    if not shutil.which('uv'):print('No se encontró uv',file=sys.stderr);return 6
    try:pin=json.loads((Path(__file__).resolve().parents[2]/'compat/dsdd.json').read_text())['sha']
    except (OSError,ValueError,KeyError):pin=None
    cycle=Cycle(config,pin=pin)
    try:server=Server(config.port,cycle)
    except OSError as exc:print(f'Puerto no disponible: {exc}',file=sys.stderr);return 8
    def shutdown(signum,frame):
        cycle.stop_event.set();cycle.wake.set();threading.Thread(target=server.shutdown,daemon=True).start()
    signal.signal(signal.SIGINT,shutdown);signal.signal(signal.SIGTERM,shutdown)
    try:
        if not cycle.run_once():
            info=json.loads(cycle.current());print(info['report']['markdown'],file=sys.stderr)
            if scope_failure(cycle.last_result,config):
                last=info['status']['last_cycle'];code=last['exit_code'];kind=last['error_code'];return code if code in (2,3,4,5) else 5 if kind in ('cycle-timeout','visor-timeout') else 6 if kind=='runner-unavailable' else 7
            print('El primer ciclo falló pero el producto está identificado: el servicio sigue y reintenta con espera.',file=sys.stderr)
        print(f'http://127.0.0.1:{server.server_address[1]}/',flush=True);cycle.start();server.serve_forever(poll_interval=.2);return 0
    finally:cycle.stop();server.server_close()
if __name__=='__main__':sys.exit(main())
