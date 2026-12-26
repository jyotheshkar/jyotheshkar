// Two editorial skills panels. No inferred or self-rated proficiency scores.
import {writeFileSync} from 'node:fs';

const blocks=[
  {title:'AI / ML Engineering',accent:'#80bcff',icon:'<path d="M6 33L17 21L27 27L42 9M31 9H42V20M6 9V40H43"/>',
   rows:[
     ['Data and programming','Python, SQL, pandas and SQLite'],
     ['Machine learning','PyTorch, TensorFlow, Keras, LSTM and NLP'],
     ['Model evaluation','RLHF, multimodal evaluation and LLM judges'],
     ['AI safety','Red and blue teaming, adversarial testing,','hallucination and bias assessment'],
   ]},
  {title:'Agentic AI Engineering',accent:'#5bdfbd',icon:'<circle cx="24" cy="8" r="5"/><circle cx="9" cy="37" r="5"/><circle cx="39" cy="37" r="5"/><path d="M21 13L11 32M27 13L37 32M14 37H34M24 14V24"/><circle cx="24" cy="25" r="2"/>',
   rows:[
     ['Orchestration','LangGraph, LangChain and Pydantic'],
     ['Retrieval','RAG, Qdrant, FAISS and FastEmbed'],
     ['Tool use and control','Tool calling, structured outputs and human review'],
     ['APIs and observability','FastAPI, REST APIs and pytest','Portfolio work with LangSmith and Docker'],
   ]},
];
const sans='Arial, Helvetica, sans-serif';
function text(x,y,content,size,colour='#e5edf7',weight=400,mono=false) {
  return '<text x="'+x+'" y="'+y+'" font-family="'+(mono?'Consolas, monospace':sans)+'" font-size="'+size+'" fill="'+colour+'" font-weight="'+weight+'">'+content+'</text>';
}
function panel(block,x,y) {
  const {title,accent,icon,rows}=block;
  let svg='<g data-area="'+title+'" transform="translate('+x+' '+y+')">';
  svg+='<rect width="640" height="575" rx="18" fill="#0e1723" stroke="#33465d" stroke-width="1.7"/>';
  svg+='<g transform="translate(30 29)" stroke="'+accent+'" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-width="3">'+icon+'</g>';
  svg+=text(96,63,title,32,'#f4f8ff',700);
  rows.forEach(([label,first,second],i)=>{
    const top=102+i*107;
    svg+='<path d="M34 '+top+'H606" stroke="#263a4e" stroke-width="1.4"/>';
    svg+=text(34,top+39,label.toUpperCase(),20,accent,600,true);
    svg+=text(34,top+76,first,24);
    if(second)svg+=text(34,top+111,second,24);
  });
  return svg+'</g>';
}
for(const mobile of [false,true]){
  const width=mobile?700:1400,height=mobile?1334:742;
  let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+width+' '+height+'" width="'+width+'" height="'+height+'" role="img" aria-labelledby="skills"><title id="skills">Engineering skills</title>';
  svg+='<defs><pattern id="dots" width="25" height="25" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".7" fill="#3d444d" opacity=".45"/></pattern></defs>';
  svg+='<rect width="100%" height="100%" fill="#0d1117"/><rect width="100%" height="100%" fill="url(#dots)"/>';
  svg+=text(mobile?30:40,47,'TECHNICAL SKILLS',18,'#91a9c3',400,true);
  svg+=text(mobile?30:40,99,'Engineering skills',mobile?38:42,'#f0f6fc',700);
  svg+=panel(blocks[0],mobile?30:40,132)+panel(blocks[1],mobile?30:720,mobile?733:132);
  const name=mobile?'expertise-mobile.svg':'expertise.svg';
  writeFileSync(new URL('../assets/'+name,import.meta.url),svg+'</svg>\n');
}
