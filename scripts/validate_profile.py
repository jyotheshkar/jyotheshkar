#!/usr/bin/env python3
"""Validate self-contained profile artwork, source totals and private-data boundaries."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import base64
import hashlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
SOURCE_KEYS={'languages','libraries','cloud','aiml','agentic'}
DISPLAY_KEYS={'technology','cloud','aiml','agentic'}
CHART_FILES={'skills-programming.svg':'technology','skills-cloud.svg':'cloud',
             'skills-aiml.svg':'aiml','skills-agentic.svg':'agentic'}
PREFERRED_LIBRARIES=['NumPy','pandas','scikit-learn','PyTorch','TensorFlow',
                     'React','Next.js','FastAPI']
AWS_SERVICES={'Amazon S3','Amazon Bedrock','API Gateway','AWS IAM','AWS Lambda',
              'DynamoDB','Amazon Cognito','Amazon SQS','CloudWatch','Step Functions',
              'Amazon ECR','Amazon ECS','AWS AppConfig','AWS CloudTrail','AWS Fargate',
              'AWS KMS','Bedrock AgentCore','CloudFront','Amazon EventBridge',
              'Amazon VPC','AWS CodeBuild','OpenSearch Serverless'}


def display_charts(charts):
    """Independently derive the merged technology display from raw evidence."""
    language_values={}
    for item in charts['languages']['items']:
        label='Java' if item['label']=='JSP' else item['label']
        language_values[label]=language_values.get(label,0)+item['value']
    items=[{'label':label,'value':value} for label,value in language_values.items()]
    libraries={item['label']:item for item in charts['libraries']['items']}
    items += [libraries[label] for label in PREFERRED_LIBRARIES if label in libraries]
    remainder=sum(item['value'] for item in charts['libraries']['items']
                  if item['label'] not in PREFERRED_LIBRARIES)
    if remainder:
        items.append({'label':'Others','value':remainder})
    aws_items=[item for item in charts['cloud']['items'] if item['label'] in AWS_SERVICES]
    other_cloud=sum(item['value'] for item in charts['cloud']['items']
                    if item['label'] not in AWS_SERVICES)
    if other_cloud:
        aws_items=aws_items+[{'label':'Others','value':other_cloud}]
    return {'technology':{'key':'technology','items':items},
            'cloud':{'key':'cloud','items':aws_items},
            **{key:charts[key] for key in ('aiml','agentic')}}


def main():
    errors=[]
    documents={}
    for path in (ROOT/'assets').rglob('*.svg'):
        name=path.relative_to(ROOT).as_posix()
        try:
            svg=ET.fromstring(path.read_text(encoding='utf-8'))
            documents[path.name]=svg
            box=[float(v) for v in svg.get('viewBox','').replace(',',' ').split()]
            if len(box)!=4 or box[2]<=0 or box[3]<=0:
                raise ValueError('Invalid viewBox')
            ids=[e.get('id') for e in svg.iter() if e.get('id')]
            if len(ids)!=len(set(ids)):
                errors.append(name+': duplicate IDs')
            for e in svg.iter():
                if e.tag.split('}')[-1] in ('script','foreignObject','iframe'):
                    errors.append(name+': active embedded content')
                for key,value in e.attrib.items():
                    if key.lower().startswith('on') or (key.split('}')[-1]=='href' and re.match(r'\s*(javascript:|https?://)',value,re.I)):
                        errors.append(name+': external/active resource')
                    refs=re.findall(r'url\(#([^)]+)\)',value)
                    if key.split('}')[-1]=='href' and value.startswith('#'):
                        refs.append(value[1:])
                    for ref in refs:
                        if ref not in ids:
                            errors.append(name+': unresolved local reference '+ref)
        except (ET.ParseError,OSError,ValueError) as error:
            errors.append(name+': '+type(error).__name__)
    if not documents:
        errors.append('No SVG documents found')
    for filename in ('profile.svg', 'profile-mobile.svg'):
        doc=documents.get(filename)
        if doc is None:
            errors.append(filename+': TradeOps preview missing')
            continue
        sources=[e.get('href','') for e in doc.iter() if e.get('id')=='master']
        if len(sources)!=1 or not sources[0].startswith('data:image/png;base64,'):
            errors.append(filename+': expected one self-contained poster')
        else:
            original=base64.b64decode(sources[0].split(',',1)[1], validate=True)
            if hashlib.sha256(original).hexdigest()!='3c376894a814fc794f6193aecd2ab28fd6e8dd4c91824c22fb83915f3183bf25':
                errors.append(filename+': unexpected poster')
        if not all(s in ''.join(doc.itertext()) for s in ('TradeOps AI','@keyframes','prefers-reduced-motion')):
            errors.append(filename+': missing TradeOps motion or reduced-motion mode')

    for name in ('expertise.svg','expertise-mobile.svg'):
        doc=documents.get(name)
        areas=[] if doc is None else [e.get('data-area') for e in doc.iter() if e.get('data-area')]
        if areas!=['AI / ML Engineering','Agentic AI Engineering']:
            errors.append(name+': expected the two engineering areas in reading order')

        if doc is not None:
            png = ROOT / 'assets' / Path(name).with_suffix('.png')
            data = png.read_bytes() if png.is_file() else b''
            size = tuple(int.from_bytes(data[i:i+4], 'big') for i in (16, 20))
            if not data.startswith(b'\x89PNG\r\n\x1a\n') or size != tuple(2 * int(doc.get(k)) for k in ('width', 'height')):
                errors.append(png.name + ': missing or invalid high-resolution preview')
            digest = hashlib.sha256((ROOT / 'assets' / name).read_text(encoding='utf-8').encode()).hexdigest()
            if digest.encode() not in data:
                errors.append(png.name + ': refresh with node scripts/build_expertise.mjs --png')

    # The older, standalone evidence charts have their own source and privacy checks.
    metrics=json.loads((ROOT/'config/skill-evidence.json').read_text(encoding='utf-8'))
    charts={chart['key']:chart for chart in metrics['charts']}
    if set(charts)!=SOURCE_KEYS or len(metrics['charts'])!=len(SOURCE_KEYS):
        errors.append('Skill evidence must have exactly the five source categories')
    public=metrics['public_snapshot']['sources']
    private=metrics['private_snapshot']['sources']
    sources=public+private
    source_ids={source['source_id'] for source in sources}
    if len(source_ids)!=len(sources):
        errors.append('Evidence sources are counted twice')
    # Private aggregate shapes deliberately have no fields capable of publishing raw evidence.
    for source in private:
        if set(source)!={'source_id','visibility','skills'} or source['visibility']!='private' or not re.fullmatch(r'[0-9a-f]{16}',source['source_id']):
            errors.append('Private source has an unexpected field or identifier')
        if set(source['skills'])!=SOURCE_KEYS:
            errors.append('Private source has an unexpected skills group')
        for skills in source['skills'].values():
            if any(proof!={'kind':'verified source'} for proof in skills.values()):
                errors.append('Private source contains more than an aggregate skill')
    for source in public:
        if set(source['skills'])!=SOURCE_KEYS:
            errors.append('Public source has an unexpected skills group')
        if source['skills']['agentic'] and not (re.search(r'agentic[-_ ]core',source['repo'],re.I) or source['repo'].endswith('/linkedin-agent-development-lab')):
            errors.append('Agentic evidence includes an unrelated repository')
    for key,chart in charts.items():
        expected={}
        for source in sources:
            for label in source['skills'][key]:
                expected.setdefault(label,set()).add(source['source_id'])
        if {i['label'] for i in chart['items']}!=set(expected):
            errors.append(key+': chart categories do not match source partitions')
        for item in chart['items']:
            ids={e['source_id'] for e in item['evidence']}
            if item['value']!=len(item['evidence']) or item['value']!=len(ids) or ids!=expected.get(item['label'],set()):
                errors.append(key+': incorrect evidence count')
            for proof in item['evidence']:
                if proof['visibility']=='private' and set(proof)!={'source_id','visibility'}:
                    errors.append('Private chart evidence has a disallowed field')

    rendered_charts=display_charts(charts)
    canonical={}
    for filename,key in CHART_FILES.items():
        doc=documents.get(filename)
        if doc is None:
            errors.append(filename+': missing skill section')
            continue
        groups=[e for e in doc.iter() if e.get('data-skill-section')]
        if len(groups)!=1 or groups[0].get('data-skill-section')!=key:
            errors.append(filename+': unexpected skill group')
            continue
        canonical[key]=ET.tostring(groups[0]).strip()
    expected_files={**CHART_FILES,'skills.svg':None,'skill-circles.svg':None,'skills-mobile.svg':None}
    # The former libraries asset may be retained as an alias of the merged section.
    if 'skills-libraries.svg' in documents:
        expected_files['skills-libraries.svg']='technology'
    for filename,key in expected_files.items():
        doc=documents.get(filename)
        if doc is None:
            errors.append(filename+': missing skill artwork')
            continue
        groups=[e for e in doc.iter() if e.get('data-skill-section')]
        required={key} if key else DISPLAY_KEYS
        if {e.get('data-skill-section') for e in groups}!=required or len(groups)!=len(required):
            errors.append(filename+': incorrect group coverage')
        if any(e.get('data-skill-circle') or e.get('data-evidence-bar') for e in doc.iter()):
            errors.append(filename+': retired circle UI remains')
        if key is None:
            if len([e for e in doc.iter() if e.get('data-skills-panel')])!=1:
                errors.append(filename+': expected one shared panel')
            positions={e.get('data-position'):e.get('transform') for e in doc.iter() if e.get('data-position')}
            coords={}
            for category,transform in positions.items():
                match=re.fullmatch(r'translate\((\d+) (\d+)\)',transform or '')
                if match:
                    coords[category]=tuple(map(int,match.groups()))
            if set(coords)!=DISPLAY_KEYS:
                errors.append(filename+': missing section positions')
            elif filename=='skills-mobile.svg':
                if len({x for x,y in coords.values()})!=1 or not (coords['technology'][1]<coords['cloud'][1]<coords['aiml'][1]<coords['agentic'][1]):
                    errors.append(filename+': mobile sections must stack in reading order')
            elif not (coords['technology'][0]==coords['aiml'][0]<coords['cloud'][0]==coords['agentic'][0] and coords['technology'][1]==coords['cloud'][1]<coords['aiml'][1]==coords['agentic'][1]):
                errors.append(filename+': expected requested two-by-two arrangement')
        for group in groups:
            group_key=group.get('data-skill-section')
            if ET.tostring(group).strip()!=canonical.get(group_key):
                errors.append(filename+': section diverges from its individual artwork')
            if group_key not in rendered_charts:
                errors.append(filename+': unexpected rendered section '+str(group_key))
                continue
            values={i['label']:i['value'] for i in rendered_charts[group_key]['items']}
            total=sum(values.values())
            if int(group.get('data-total'))!=total:
                errors.append(filename+': incorrect total')
            legends=[e for e in group.iter() if e.get('data-skill-legend')]
            if {e.get('data-skill-legend') for e in legends}!=set(values) or len(legends)!=len(values):
                errors.append(filename+': missing name legend')
            for legend in legends:
                label=legend.get('data-skill-legend')
                percentages=[e.text for e in legend.iter() if e.tag.split('}')[-1]=='tspan' and (e.text or '').endswith('%')]
                if percentages!=[f"{100*values[label]/total:.1f}%"]:
                    errors.append(filename+': incorrect displayed share')
            segments=[e for e in group.iter() if e.get('data-segment')]
            if {e.get('data-segment') for e in segments}!=set(values) or len(segments)!=len(values):
                errors.append(filename+': missing stacked segments')
            offset=0
            for segment in segments:
                value=values[segment.get('data-segment')]
                correct=596*value/total
                if int(segment.get('data-value'))!=value or abs(float(segment.get('width'))-correct)>1e-6 or abs(float(segment.get('x'))-offset)>1e-6:
                    errors.append(filename+': non-proportional stacked segment')
                offset+=correct

    readme=ROOT/'README.md'
    if not readme.exists():
        errors.append('README.md missing')
    else:
        body=readme.read_text(encoding='utf-8')
        refs=re.findall(r'(?:src|href|srcset)=["\x27]([^"\x27]+)["\x27]',body)
        refs+=re.findall(r'\]\(([^\s)]+)\)',body)
        for ref in refs:
            uri=urlsplit(ref)
            if uri.scheme or ref.startswith('#'):
                continue
            local=(ROOT/unquote(uri.path)).resolve()
            if not local.is_relative_to(ROOT) or not local.exists():
                errors.append('README.md: missing or out-of-root reference '+ref)
        if re.search(r'<script|<iframe|\bstyle=|\bonclick=',body,re.I):
            errors.append('README contains unsupported active HTML')
        for ref in ('assets/profile.svg','assets/profile-mobile.svg','assets/career.svg',
                    'assets/career-mobile.svg','assets/expertise.png','assets/expertise-mobile.png',
                    'https://jyotheshkar.github.io/TradeOps-AI/'):
            if ref not in body:
                errors.append('README lacks '+ref)
        if 'LinkedIn Agent Concept Architecture' in body or 'assets/skills.svg' in body:
            errors.append('README still uses superseded profile content')
    if errors:
        print('\n'.join(errors),file=sys.stderr)
        raise SystemExit(1)
    print(f'Validated {len(documents)} SVGs, TradeOps previews, two skill areas, historical charts, private-data boundaries and README references.')


if __name__=='__main__':
    main()
