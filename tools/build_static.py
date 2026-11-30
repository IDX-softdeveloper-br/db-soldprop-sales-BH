#!/usr/bin/env python3
"""Gera os arquivos de dados estáticos do Valor Imóveis BH. Biblioteca padrão do Python 3.
Entrada: banco SQLite reconstruído com o pacote de dados do projeto.
Exemplo: python3 tools/build_static.py --database /caminho/valorimoveisbh.sqlite --out .
"""
import argparse,collections,datetime,hashlib,json,math,pathlib,re,sqlite3
ROOT=pathlib.Path(__file__).resolve().parent

def canon(k):
 import unicodedata
 k=re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',k).lower())
 return {'enderecocompleto':'endereco','zonausoitbi':'zonauso','dataquitacaotransacao':'dataquitacao'}.get(k,k)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--database',type=pathlib.Path,required=True);ap.add_argument('--out',type=pathlib.Path,default=ROOT.parent);a=ap.parse_args()
 if not a.database.is_file():ap.error('Banco SQLite não encontrado.')
 out=a.out.resolve();data=out/'dados';data.mkdir(parents=True,exist_ok=True)
 db=sqlite3.connect('file:'+str(a.database.resolve())+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
 dictionary=json.loads((ROOT/'dicionario.json').read_text());reference=json.loads((ROOT/'referencia-geografica.json').read_text())
 oldfiles=[]
 if (data/'manifest.json').exists():oldfiles=json.loads((data/'manifest.json').read_text()).get('files',[])
 meta=db.execute('SELECT COUNT(*) n,MIN(date_sort) first,MAX(date_sort) last FROM transactions t JOIN sources s ON s.active_version=t.version').fetchone()
 bairros=[r[0] for r in db.execute('SELECT DISTINCT neighborhood FROM transactions t JOIN sources s ON s.active_version=t.version ORDER BY neighborhood')];types=[r[0] for r in db.execute('SELECT DISTINCT type FROM transactions t JOIN sources s ON s.active_version=t.version ORDER BY type')]
 regions=[r[0] for r in db.execute("SELECT DISTINCT COALESCE(NULLIF(c.regional,''),'Regional não informada') r FROM coordinates c WHERE c.status='found' ORDER BY r")]
 bidx={v:i for i,v in enumerate(bairros)};tidx={v:i for i,v in enumerate(types)};ridx={v:i for i,v in enumerate(regions)}
 allm={};allg={};years={};schemas=[];schemaidx={};fieldkeys=[];months=[];files=[];checksums={};counter=0;located=0
 def add(bag,key,values):
  if key in bag:
   dest=bag[key]
   for i,v in enumerate(values):dest[i]+=v
  else:bag[key]=list(values)
 def arrays(bag):return [list(k)+v for k,v in sorted(bag.items())]
 def save(name,obj):
  payload=json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();sha=hashlib.sha256(payload).hexdigest();rel='dados/'+name+'-'+sha[:12]+'.json';(out/rel).write_bytes(payload);files.append(rel);checksums[rel]={'bytes':len(payload),'sha256':sha};return rel
 def summary(name,m,g,daily=False):return save(name,{'daily':daily,'m':arrays(m),'g':arrays(g)})
 current=None;rows=[];mm={};mg={};dm={};dg={};annualrows=[];annualblocks={};annualmonths=[];annualfiles=[];periods={}
 def flush():
  if not rows:return
  entry={'month':current,'count':len(rows),'minId':rows[0][0],'maxId':rows[-1][0],'minDate':min(r[3] for r in rows),'maxDate':max(r[3] for r in rows),'offset':len(annualrows)}
  annualrows.extend(rows);annualmonths.append(entry);months.append(entry)
  annualblocks['mes-'+current]={'daily':False,'m':arrays(mm),'g':arrays(mg)}
  annualblocks['dias-'+current]={'daily':True,'m':arrays(dm),'g':arrays(dg)}
 def flush_year():
  if not annualrows:return
  year=current[:4];bags=years.get(year,{'m':{},'g':{}})
  annualblocks['ano']={'daily':False,'m':arrays(bags['m']),'g':arrays(bags['g'])}
  rowfile=save('vendas-'+year,annualrows);sumfile=save('resumos-'+year,annualblocks)
  annualfiles.append({'year':year,'count':len(annualrows),'rows':rowfile,'summary':sumfile})
  if year!='0000':periods[year]=sumfile+'#ano'
  for entry in annualmonths:
   entry.update(rows=rowfile,summary=sumfile+'#mes-'+entry['month'],daily=sumfile+'#dias-'+entry['month'])
 query="SELECT t.*,c.lat,c.lng,c.status,c.regional FROM transactions t JOIN sources s ON s.active_version=t.version LEFT JOIN coordinates c ON c.key=t.address_key ORDER BY t.date_sort DESC,t.version,t.position"
 for row in db.execute(query):
  date=row['date_sort'] or '';validdate=bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',date));month=date[:7] if validdate else '0000-00';day=int(date.replace('-','')) if validdate else 0
  if current!=month:
   flush()
   if current is not None and current[:4]!=month[:4]:
    flush_year();annualrows=[];annualblocks={};annualmonths=[]
   current=month;rows=[];mm={};mg={};dm={};dg={}
  raw=json.loads(row['raw']);columns=tuple(raw)
  if columns not in schemaidx:
   sid=len(schemas);schemaidx[columns]=sid;keys=[canon(k) for k in columns];schemas.append({'columns':list(columns),'keys':keys})
   for key in keys:
    if key not in fieldkeys and key!='id':fieldkeys.append(key)
  sid=schemaidx[columns];bid=bidx[row['neighborhood']];typ=tidx[row['type']];v=row['value'];area=row['area'];value=v if v and v>0 else 0;valid=1 if value>0 else 0;validm2=1 if value>0 and area and area>0 else 0;m2=value/area if validm2 else 0
  metrics=[1,value,valid,m2,validm2];key=(typ,bid);add(allm,key,metrics);add(mm,key,metrics);add(dm,(day,typ,bid),metrics)
  year=str(row['year']) if row['year'] else 'unknown';yb=years.setdefault(year,{'m':{},'g':{}});add(yb['m'],key,metrics)
  lat=row['lat'];lng=row['lng'];found=row['status']=='found' and lat is not None and lng is not None and -20.15<=lat<=-19.7 and -44.15<=lng<=-43.8
  region=(row['regional'] or 'Regional não informada') if found else None;ri=ridx[region] if found else -1
  if found:
   located+=1;gv=[1,value,lat,lng];gkey=(typ,bid,ri);add(allg,gkey,gv);add(mg,gkey,gv);add(dg,(day,typ,bid,ri),gv);add(yb['g'],gkey,gv)
  rows.append([counter,sid,[raw[k] for k in columns],day,v,area,bid,typ,lat if found else None,lng if found else None,ri]);counter+=1
  if counter%100000==0:print('Registros preparados:',counter,flush=True)
 flush();flush_year()
 periods={'all':summary('resumo-todos',allm,allg),**periods}
 fingerprint=hashlib.sha256(json.dumps(checksums,sort_keys=True).encode()).hexdigest()[:16]
 manifest={'format':2,'project':'valorimoveisbh-static','version':fingerprint,'generatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'firstDate':meta['first'],'lastDate':meta['last'],'count':counter,'located':located,'bairros':bairros,'types':types,'regions':regions,'schemas':schemas,'fieldKeys':fieldkeys,'dictionary':dictionary,'periods':periods,'months':months,'years':annualfiles,'files':files,'checksums':checksums,'sources':[dict(r) for r in db.execute('SELECT name,updated FROM sources WHERE active_version IS NOT NULL ORDER BY name')],'reference':reference,'coverageNote':'Não foram fornecidos registros de junho de 2024. Regionais conforme referência preservada; pode diferir da divisão administrativa atual.'}
 assert counter==meta['n']==sum(v[0] for v in allm.values());assert located==sum(v[0] for v in allg.values())
 (data/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':')))
 # Remove apenas antigos arquivos gerados listados no manifesto anterior.
 for rel in oldfiles:
  p=(out/rel).resolve()
  if rel not in files and p.parent==data.resolve() and p.suffix=='.json':p.unlink(missing_ok=True)
 print(json.dumps({'count':counter,'located':located,'months':len(months),'years':len(annualfiles),'files':len(files),'maxFileBytes':max(v['bytes'] for v in checksums.values()),'version':fingerprint},ensure_ascii=False));db.close()
if __name__=='__main__':main()
