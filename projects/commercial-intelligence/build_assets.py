"""Build the versionable Power BI project and inactive n8n workflow from synthetic data."""
import csv
import json
from pathlib import Path
from pipeline import ROOT, run

def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def build():
    run()
    model_tables=[]
    for path in sorted((ROOT/'output').glob('*.csv')):
        with path.open(encoding='utf-8') as f: rows=list(csv.DictReader(f))
        cols=[]; conversions=[]
        for key in rows[0]:
            typ='int64' if key in {'stage_id','sort'} else 'double' if key=='amount' else 'dateTime' if key in {'date','opened','closed','booked_date','held_date'} else 'string'
            cols.append({'name':key,'dataType':typ,'sourceColumn':key,'summarizeBy':'none'})
            mtyp={'int64':'Int64.Type','double':'type number','dateTime':'type date','string':'type text'}[typ]
            conversions.append('{"'+key+'", '+mtyp+'}')
        csv_literal='"'+path.read_text(encoding='utf-8').replace('"','""').replace('\n','#(lf)')+'"'
        expression=['let',f'    Source = Csv.Document(Text.ToBinary({csv_literal}), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    EmptyToNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),','    Typed = Table.TransformColumnTypes(EmptyToNull, {'+', '.join(conversions)+'}, "en-US")','in','    Typed']
        table={'name':path.stem,'columns':cols,'partitions':[{'name':path.stem,'mode':'import','source':{'type':'m','expression':expression}}]}
        model_tables.append(table)
    measures={
      'Contacts':('DISTINCTCOUNT(Contacts[contact_id])','#,0'),
      'Deals':('DISTINCTCOUNT(Deals[deal_id])','#,0'),
      'Won':('CALCULATE([Deals], Deals[outcome] = "won")','#,0'),
      'Lost':('CALCULATE([Deals], Deals[outcome] = "lost")','#,0'),
      'Win Rate':('DIVIDE([Won], [Won] + [Lost])','0.0%'),
      'Open Pipeline':('CALCULATE(SUM(Deals[amount]), Deals[outcome] = "open")','#,0.00'),
      'Contracted Value':('CALCULATE(SUM(Deals[amount]), Deals[outcome] = "won")','#,0.00'),
      'Reached':('CALCULATE(DISTINCTCOUNT(Events[contact_id]), Events[type] = "outreach")','#,0'),
      'Replies':('CALCULATE(DISTINCTCOUNT(Events[contact_id]), Events[type] = "reply")','#,0'),
      'Reply Rate':('DIVIDE([Replies], [Reached])','0.0%'),
      'Meetings Booked':('DISTINCTCOUNT(Meetings[meeting_id])','#,0'),
      'Meetings Held':('CALCULATE(DISTINCTCOUNT(Meetings[meeting_id]), Meetings[state] = "held")','#,0'),
      'Missing Amounts':('COUNTROWS(FILTER(Deals, ISBLANK(Deals[amount])))','#,0'),
      'Missing Owners':('COUNTROWS(FILTER(Deals, ISBLANK(Deals[owner]) || Deals[owner] = ""))','#,0')
    }
    next(t for t in model_tables if t['name']=='Deals')['measures']=[{'name':k,'expression':v,'formatString':fmt} for k,(v,fmt) in measures.items()]
    relationships=[]
    for a,ac,b,bc in [('Contacts','company_id','Companies','company_id'),('Deals','company_id','Companies','company_id'),('Deals','stage_id','Stages','stage_id'),('Events','contact_id','Contacts','contact_id'),('Meetings','contact_id','Contacts','contact_id'),('Events','date','Dates','date')]:
        relationships.append({'name':f'{a}_{b}','fromTable':a,'fromColumn':ac,'toTable':b,'toColumn':bc,'crossFilteringBehavior':'oneDirection','fromCardinality':'many','toCardinality':'one'})
    bi=ROOT/'powerbi'
    write(bi/'CommercialIntelligence.pbip',{'version':'1.0','artifacts':[{'report':{'path':'CommercialIntelligence.Report'}}],'settings':{'enableAutoRecovery':True}})
    write(bi/'CommercialIntelligence.SemanticModel/definition.pbism',{'version':'1.0','settings':{}})
    write(bi/'CommercialIntelligence.SemanticModel/model.bim',{'name':'CommercialIntelligence','compatibilityLevel':1600,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':model_tables,'relationships':relationships,'annotations':[{'name':'SyntheticDataOnly','value':'true'}]}})
    write(bi/'CommercialIntelligence.Report/definition.pbir',{'version':'4.0','datasetReference':{'byPath':{'path':'../CommercialIntelligence.SemanticModel'}}})
    base='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'
    write(bi/'CommercialIntelligence.Report/definition/version.json',{'$schema':base+'versionMetadata/1.0.0/schema.json','version':'2.0.0'})
    write(bi/'CommercialIntelligence.Report/definition/report.json',{'$schema':base+'report/2.0.0/schema.json','themeCollection':{}})
    pages=[('overview','Pipeline e resultados',['Deals','Won','Lost','Win Rate'],'Stages','stage','Deals'),('engagement','Atividades e reuniões',['Reached','Replies','Meetings Booked','Meetings Held'],'Events','channel','Replies'),('quality','Qualidade dos dados',['Missing Amounts','Missing Owners','Contacts','Reply Rate'],'Companies','segment','Deals')]
    write(bi/'CommercialIntelligence.Report/definition/pages/pages.json',{'$schema':base+'pagesMetadata/1.0.0/schema.json','pageOrder':[p[0] for p in pages],'activePageName':'overview'})
    def field(table,name,measure=False):
        return {('Measure' if measure else 'Column'):{'Expression':{'SourceRef':{'Entity':table}},'Property':name}}
    for page,title,cards,table,column,metric in pages:
        folder=bi/'CommercialIntelligence.Report/definition/pages'/page
        write(folder/'page.json',{'$schema':base+'page/2.0.0/schema.json','name':page,'displayName':title+' | FICTÍCIO','displayOption':'FitToPage','height':720,'width':1280})
        for i,metric_name in enumerate(cards):
            name=f'{page}_card_{i}'
            write(folder/'visuals'/name/'visual.json',{'$schema':base+'visualContainer/2.0.0/schema.json','name':name,'position':{'x':32+i*310,'y':40,'z':i,'height':170,'width':290,'tabOrder':i},'visual':{'visualType':'card','query':{'queryState':{'Values':{'projections':[{'field':field('Deals',metric_name,True),'queryRef':'Deals.'+metric_name,'displayName':metric_name}]}}}}})
        name=page+'_bars'
        write(folder/'visuals'/name/'visual.json',{'$schema':base+'visualContainer/2.0.0/schema.json','name':name,'position':{'x':32,'y':250,'z':5,'height':400,'width':1216,'tabOrder':5},'visual':{'visualType':'clusteredBarChart','query':{'queryState':{'Category':{'projections':[{'field':field(table,column),'queryRef':table+'.'+column}]},'Y':{'projections':[{'field':field('Deals',metric,True),'queryRef':'Deals.'+metric}]}}}}})
    # Plain M and DAX are also usable without enabling PBIP preview in Desktop.
    (bi/'measures.dax').write_text('\n\n'.join(k+' = '+v for k,(v,_) in measures.items())+'\n',encoding='utf-8')
    (bi/'ImportCsv.pq').write_text('let\n    Folder = "CHANGE_ME",\n    Source = Csv.Document(File.Contents(Folder & "/Deals.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n    Typed = Table.TransformColumnTypes(Headers, {{"amount", type number}, {"stage_id", Int64.Type}}, "en-US")\nin\n    Typed\n',encoding='utf-8')
    workflow={'name':'Commercial Intelligence — synthetic manual run','active':False,'nodes':[
      {'id':'manual','name':'Run manually','type':'n8n-nodes-base.manualTrigger','typeVersion':1,'position':[240,300],'parameters':{}},
      {'id':'python','name':'Run local Python ETL','type':'n8n-nodes-base.httpRequest','typeVersion':4.2,'position':[480,300],'retryOnFail':True,'maxTries':2,'waitBetweenTries':1000,'parameters':{'method':'POST','url':'http://127.0.0.1:8766/run','sendBody':True,'specifyBody':'json','jsonBody':'{"dataset":"synthetic-v1"}','options':{'timeout':30000}}},
      {'id':'quality','name':'Check safety and report','type':'n8n-nodes-base.code','typeVersion':2,'position':[720,300],'parameters':{'jsCode':'const r = $input.first().json;\nif (!r.ok || r.metrics.synthetic !== true || r.metrics.messages_sent !== 0 || r.metrics.external_requests !== 0 || r.metrics.llm_calls !== 0) throw new Error("Synthetic safety gate failed");\nreturn [{json:{status:"ready",metrics:r.metrics,next_step:"Open the Power BI project; refresh is manual. No messages sent."}}];'}}
    ],'connections':{'Run manually':{'main':[[{'node':'Run local Python ETL','type':'main','index':0}]]},'Run local Python ETL':{'main':[[{'node':'Check safety and report','type':'main','index':0}]]}},'settings':{'executionOrder':'v1'},'pinData':{},'tags':[]}
    write(ROOT/'n8n/commercial-intelligence.json',workflow)
    return {'tables':len(model_tables),'relationships':len(relationships),'measures':len(measures),'pages':len(pages),'visuals':15,'n8n_active':False}

if __name__=='__main__':print(json.dumps(build()))
