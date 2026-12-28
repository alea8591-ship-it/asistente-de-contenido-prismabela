const K=0;
const ops=[]; const d=describe_page(); if(!d) return ops; const PG=d.page_id;
for(const e of d.elements) ops.push(remove({locator_id: PG+"-"+e.id.split("-").pop()}));
ops.push(set_background({page_id:PG,color:"#fffaf4"}));
const X=(g)=>g-1080*K; const vis=(g,w)=>g+w>1080*K && g<1080*(K+1);
const GL="YACgETiWKS8,0", PL="#4a2a4f", FU="#d6338f";
// rayo de luz que entra al prisma
ops.push(add_shape({page_id:PG,top:0,left:X(0),width:3240,height:1350,path:"M0,852 L312,698 L312,706 L0,866 Z",view_box_width:3240,view_box_height:1350,color:"#c9b8cc",opacity:0.8}));
// abanico arcoiris
const cols=["#ff8fc8","#ffb27a","#ffe066","#7fe0b5","#7cc4ff","#b79bff"];
for(let i=0;i<6;i++){const y1=60+i*210,y2=60+(i+1)*210;
 ops.push(add_shape({page_id:PG,top:0,left:X(0),width:3240,height:1350,path:`M412,${694+i*4} L3240,${y1} L3240,${y2} L412,${698+i*4} Z`,view_box_width:3240,view_box_height:1350,color:cols[i],opacity:0.32}));}
// prisma
if(K===0) ops.push(add_shape({page_id:PG,top:590,left:250,width:220,height:220,path:"M110,0 L220,200 L0,200 Z",view_box_width:220,view_box_height:220,color:"#e6d8f2",opacity:0.95}));
const imgs=[["MAHd6wacEpM",620,420,420,584,210,"Pulseras de Miyuki rojo y dorado en la muñeca"],["MAHd65UiX54",1150,330,520,520,40,"Pulseras de Miyuki rojo, dorado y turquesa en un cojín"],["MAHd61Yfwqo",1760,560,520,400,40,"Detalle del tejido en Miyuki rojo, turquesa y dorado"],["MAHd64kdxSw",2330,640,400,400,200,"Pulseras de Miyuki rojo y dorado en la muñeca"],["MAHd6w4GVyc",2780,420,380,528,190,"Detalle del nudo dorado de una pulsera de Miyuki roja"]];
for(const [m,g,t,w,h,r,a] of imgs) if(vis(g,w)) ops.push(add_image({page_id:PG,media_id:m,top:t,left:X(g),width:w,height:h,corner_rounding:r,alt_text:a}));
const STAR="M50,0 C54,36 64,46 100,50 C64,54 54,64 50,100 C46,64 36,54 0,50 C36,46 46,36 50,0 Z";
for(const [g,t,s,c] of [[960,330,60,FU],[1010,410,32,"#ffb27a"],[2060,140,56,"#7cc4ff"],[3120,300,60,FU],[3170,380,30,"#ffe066"]]) if(vis(g,s)) ops.push(add_shape({page_id:PG,top:t,left:X(g),width:s,height:s,path:STAR,view_box_width:100,view_box_height:100,color:c}));
if(K===0){ops.push(add_image({page_id:PG,media_id:"MAHPjF0VpW0",top:60,left:60,width:110,height:110}));
 ops.push(add_text({page_id:PG,text:"Cada pulsera",top:200,left:70,width:880,font_size:56,color:PL,font_ref:GL}));
 ops.push(add_text({page_id:PG,text:"ATRAPA LA LUZ",top:270,left:70,width:880,font_size:92,font_weight:"bold",color:FU,font_ref:GL,letter_spacing:0.02}));}
if(K===1){ops.push(add_text({page_id:PG,text:"Miyuki que brilla",top:100,left:70,width:900,font_size:52,color:PL,font_ref:GL}));
 ops.push(add_text({page_id:PG,text:"CON TODOS SUS COLORES",top:170,left:70,width:900,font_size:62,font_weight:"bold",color:FU,font_ref:GL}));}
if(K===2){ops.push(add_text({page_id:PG,text:"Tejidas a mano,",top:1080,left:60,width:960,font_size:52,color:PL,font_ref:GL}));
 ops.push(add_text({page_id:PG,text:"UNA POR UNA.",top:1150,left:60,width:960,font_size:84,font_weight:"bold",color:FU,font_ref:GL,letter_spacing:0.02}));}
return ops;
