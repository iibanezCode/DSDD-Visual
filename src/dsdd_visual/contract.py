"""Minimal acceptance checks before merging producer output."""
class ContractError(ValueError):
    def __init__(self,code,message):super().__init__(message);self.code=code

def require(condition,message):
    if not condition:raise ContractError('contract-invalid',message)

def validate(value):
    require(isinstance(value,dict),'snapshot must be an object')
    schema=value.get('schema');require(isinstance(schema,dict) and schema.get('name')=='dsdd.snapshot','invalid schema name')
    if schema.get('version') != 0:raise ContractError('schema-unsupported',f"unsupported schema version: {schema.get('version')!r}")
    for key in ('product','harness','components','consistency'):require(isinstance(value.get(key),dict),f'{key} must be an object')
    for key in ('generated_at','duration_ms'):require(key in value,f'{key} missing')
    product=value['product'];require(all(isinstance(product.get(k),str) for k in ('root','name','docs_repo')),'invalid product identity')
    cons=value['consistency'];require(all(k in cons for k in ('checked','stable','attempts','attempt_ms','changed')),'invalid consistency')
    require(cons['checked'] is True and type(cons['stable']) is bool and type(cons['attempts']) is int and isinstance(cons['attempt_ms'],list) and isinstance(cons['changed'],list),'invalid consistency types')
    for name in ('product','proposals','tasks','sprints','plans','findings','operations','drafts'):
        comp=value['components'].get(name);require(isinstance(comp,dict) and comp.get('status') in ('ok','error','not-implemented') and isinstance(comp.get('errors'),list),f'invalid component {name}')
    for name,key in (('proposals','id'),('tasks','key'),('findings','id'),('operations','id'),('opening','ref')):
        require(name in value and (value[name] is None or isinstance(value[name],list)),f'invalid collection {name}')
        seen=set()
        for item in value[name] or []:
            require(isinstance(item,dict) and isinstance(item.get(key),str),f'invalid {name} identity')
            if item[key] in seen:raise ContractError('contract-duplicate-key',f'duplicate {name} {item[key]}')
            seen.add(item[key])
            if name in ('proposals','tasks','opening'):require(item.get('status') in ('ok','error'),f'invalid {name} status')
            if name=='proposals':
                require(item.get('findings_status') in ('ok','error'),'invalid findings status')
                if 'sprints' in item:require(item['sprints'] is None or isinstance(item['sprints'],list),'invalid sprints')
            if name=='tasks':
                require(isinstance(item.get('proposal'),str),'invalid task proposal')
                require(item.get('plan_status') in ('ok','none','error'),'invalid plan status')
                for field in ('blockers','operations','phase_findings'):require(field in item and (item[field] is None or isinstance(item[field],list)),f'invalid task {field}')
                for field,kind in (('blockers',dict),('operations',str),('phase_findings',str)):
                    require(all(isinstance(x,kind) for x in item[field] or ()),f'invalid task {field} element')
                for field in ('action','phases'):require(field in item and (item[field] is None or isinstance(item[field],dict)),f'invalid task {field}')
                for field in ('blockers_incomplete','action_unknown'):require(type(item.get(field)) is bool,f'invalid task {field}')
    if value['proposals'] is not None:
        known={x['id'] for x in value['proposals']}
        require(all(x['proposal'] in known for x in (value['tasks'] or [])),'task references unknown proposal')
    return value
