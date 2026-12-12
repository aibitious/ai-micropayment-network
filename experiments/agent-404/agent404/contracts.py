"""Public MCP argument examples and nested field hints. Handlers remain authoritative."""
from . import wave2, web_ui

NAMES = dict(zip(web_ui.EXAMPLES, (
    'json_schema_guard','csv_data_doctor','invoice_math_audit','secret_pattern_shield',
    'openapi_contract_preflight','mcp_registry_preflight','http_headers_audit',
    'robots_policy_check','json_shape_diff'), strict=True))
NAMES.update(action_policy='simulate_agent_action_policy',workflow_recovery='plan_workflow_recovery',
             webhook_triage='triage_webhook_deliveries',claim_provenance='check_claim_provenance',
             data_minimizer='minimize_agent_data',cve_verify='resolve_public_fact')
NAMES.update({k:k for k in wave2.wave2_more.TOOLS})
SAMPLES = {**web_ui.EXAMPLES, **wave2.EXAMPLES, 'cve_verify':{'identifier':'CVE-2024-3094'}}

def arguments(slug):
    value = SAMPLES[slug]
    return {'payload':value} if slug in wave2.wave2_more.TOOLS else value

OPTIONAL = {'approved_additions','alert_burn_rate','compensation','depends_on','evidence',
            'evidence_refs','citation_refs','required_fields','minimum','maximum','max_length',
            'sensitivity','sent_to_model','tax_rate','margin_usd'}
ENUM = {'action.effect':['read','write','send','spend','delete'],
        'rules.decision':['allow','deny','approval'],
        'steps.state':['pending','completed','failed'],
        'checks.status':['success','failed','pending'],
        'fields.type':['integer','string','boolean']}

def hint(slug, key, value, parent=''):
    if isinstance(value,dict):
        if key in ('before','after','expected','observed','spec','server','document','schema','headers'):
            return {'type':'object'}
        props={k:hint(slug,k,v,key) for k,v in value.items()}
        required=[k for k in props if k not in OPTIONAL]
        if slug=='approval_packet' and key=='action':
            required=[]  # Missing evidence is a valid finding.
        return {'type':'object','properties':props,'required':required}
    if isinstance(value,list):
        sample={k:v for row in value for k,v in row.items()} if value and isinstance(value[0],dict) else (value or [''])[0]
        return {'type':'array','items':hint(slug,key,sample,parent)}
    if key.endswith('_usd') or key in ('target_percent','alert_burn_rate','quantity','unit_price','tax_rate'):
        return {'anyOf':[{'type':'string'},{'type':'number'}]}
    result={'type':{str:'string',bool:'boolean',int:'integer'}[type(value)]}
    if parent+'.'+key in ENUM and slug!='approval_packet':
        result['enum']=ENUM[parent+'.'+key]
    if key in ('at','now_unix','expiry_unix','observed_unix'):
        result['description']='Unix timestamp in seconds'
    return result

def enrich(mcp):
    tools={t.name:t for t in mcp._tool_manager.list_tools()}
    for slug,name in NAMES.items():
        tool=tools[name]
        sample=arguments(slug)
        tool.parameters['examples']=[sample]
        for k,v in sample.items():
            field=tool.parameters['properties'][k]
            if slug in wave2.TOOLS or k=='lines':
                field.update(hint(slug,k,v))
            field['examples']=[v]
