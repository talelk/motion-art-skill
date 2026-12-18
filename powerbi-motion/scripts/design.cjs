// Shared implementation for the offline lab and dependency-free Node CLI.
'use strict';
const roles=['Canvas','Card','Ink','Muted','Line','Accent','Secondary','Good','Warning','Bad'];
const modes=['Light','Dark'];
function luminance(hex){
  const rgb=hex.slice(1).match(/../g).map(s=>parseInt(s,16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
  return rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722;
}
function contrast(a,b){
  const x=luminance(a),y=luminance(b);
  return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);
}
function validate(t){
  if(!t || typeof t.name!=='string'||!t.name.trim()||t.name.length>64||!['Segoe UI','Arial','Georgia'].includes(t.font))throw Error('Check name and font.');
  for(const [key,min,max] of [['width',800,4000],['height',500,3000],['columns',2,24],['margin',0,150],['gap',0,64],['radius',0,32]]){
    const value=t.grid?.[key];
    if(!Number.isInteger(value)||value<min||value>max)throw Error('Invalid grid '+key);
  }
  if(t.grid.width-2*t.grid.margin-(t.grid.columns-1)*t.grid.gap<=0)throw Error('Grid has no space left.');
  if(!Number.isInteger(t.duration)||t.duration<0||t.duration>2000)throw Error('Use 0–2000 ms.');
  const warnings=[];
  for(const m of modes){
    const c=t[m];
    for(const role of roles)if(!/^#[a-f0-9]{6}$/i.test(c?.[role]))throw Error('Expected a hex value for '+m+' '+role);
    for(const role of ['Ink','Muted','Accent','Secondary','Good','Bad','Warning']){
      const ratio=contrast(c[role],c.Card);
      if(ratio<4.5)warnings.push(m+' '+role+' on Card is '+ratio.toFixed(2)+':1. Use a stronger color for small text.');
    }
  }
  return warnings;
}
function theme(t,mode){
  validate(t);
  const c=t[mode],fg=c.Ink;
  const text=(fontSize,fontFace,color=fg)=>({fontSize,fontFace,color});
  const fill=color=>({color:{solid:{color}},transparency:0});
  return {name:t.name+' / '+mode,dataColors:[c.Accent,c.Secondary,c.Good,c.Warning,c.Muted,c.Bad],
    background:c.Card,foreground:fg,tableAccent:c.Accent,good:c.Good,neutral:c.Warning,bad:c.Bad,
    firstLevelElements:fg,secondLevelElements:c.Muted,thirdLevelElements:c.Line,
    textClasses:{title:text(14,t.font),header:text(12,'Segoe UI'),label:text(11,'Segoe UI',fg),callout:text(28,'Segoe UI')},
    visualStyles:{page:{'*':{background:[fill(c.Canvas)]}},'*':{'*':{background:[{show:true,...fill(c.Card)}]}}}};
}
function dax(t,initialMode='Light'){
  validate(t);
  const lines=[
    '// Create one disconnected calculated table. Use its Mode column in a single-select slicer.',
    'Design = DATATABLE ( "Mode", STRING, { { "Light" }, { "Dark" } } )',
    '// Create each formula below as a separate measure. Rename Design if needed.',
    'UI Mode = SELECTEDVALUE ( \'Design\'[Mode], "'+initialMode+'" )',
    ...roles.map(k=>'UI '+k+' = IF ( [UI Mode] = "Dark", "'+t.Dark[k]+'", "'+t.Light[k]+'" )'),
    '// Supply [Completion] as a fraction. To test first, use Completion = 0.865',
    '// Set the following measure to Image URL. Bind it to an image visual.',
    'UI Progress =\n'+[
      'VAR __n = [Completion]',
      'VAR __p = MAX ( 0, MIN ( 1, COALESCE ( __n, 0 ) ) )',
      'VAR __value = IF ( ISBLANK ( __n ), "—", FORMAT ( __n, "0.0%", "en-US" ) )',
      'VAR __w = FORMAT ( __p * 304, "0.00", "en-US" )',
      'VAR __svg =',
      '    "<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 344 124\' width=\'344\' height=\'124\' font-family=\'Segoe UI,Arial,sans-serif\'>" &',
      '    "<rect width=\'344\' height=\'124\' rx=\''+t.grid.radius+'\' fill=\'" & [UI Card] & "\'/>" &',
      '    "<text x=\'20\' y=\'29\' font-size=\'15\' font-weight=\'bold\' fill=\'" & [UI Muted] & "\'>PROGRESS</text>" &',
      '    "<text x=\'18\' y=\'78\' font-size=\'36\' font-weight=\'bold\' fill=\'" & [UI Ink] & "\'>" & __value & "</text>" &',
      '    "<rect x=\'20\' y=\'98\' width=\'304\' height=\'8\' rx=\'4\' fill=\'" & [UI Line] & "\'/>" &',
      '    "<rect x=\'20\' y=\'98\' width=\'" & __w & "\' height=\'8\' rx=\'4\' fill=\'" & [UI Accent] & "\'>" &',
      ...(t.duration?['    "<animate attributeName=\'width\' from=\'0\' to=\'" & __w & "\' dur=\''+t.duration+'ms\' fill=\'freeze\'/>" &']:[]),
      '    "</rect></svg>"',
      'RETURN "data:image/svg+xml;utf8," & SUBSTITUTE ( SUBSTITUTE ( __svg, "%", "%25" ), "#", "%23" )'
    ].join('\n')
  ];
  return lines.join('\n\n')+'\n';
}
function layout(t){
  validate(t);
  const {width,height,margin,gap,columns}=t.grid;
  const unit=(width-2*margin+gap)/columns;
  return {width,height,margin,gap,columns:Array.from({length:columns},(_,i)=>{
    const x=Math.round(margin+i*unit);
    return {x,width:Math.round(margin+(i+1)*unit)-gap-x};
  })};
}
if(typeof module!=='undefined' && module.exports && typeof process!=='undefined' && process.versions?.node){
  module.exports={validate,theme,dax,layout};
  if(require.main===module){
    const fs=require('node:fs'),p=require('node:path');
    const [src,dest,index='0']=process.argv.slice(2);
    if(!src||!dest)throw Error('Usage: node scripts/design.cjs tokens.json new-output-directory [zero-based-index]');
    const input=JSON.parse(fs.readFileSync(src,'utf8')),t=Array.isArray(input)?input[Number(index)]:input;
    const warnings=validate(t);
    if(warnings.length)throw Error(warnings.join('\n'));
    const outputs={'tokens.json':t,'grid.json':layout(t),'UI.dax':dax(t)};
    for(const m of modes)outputs[m+'.theme.json']=theme(t,m);
    fs.mkdirSync(dest);
    for(const [name,data] of Object.entries(outputs))fs.writeFileSync(p.join(dest,name),typeof data==='string'?data:JSON.stringify(data,null,2)+'\n',{flag:'wx'});
    console.log('Created '+t.name+' in '+dest);
  }
}
