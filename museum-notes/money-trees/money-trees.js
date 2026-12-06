(() => {
 'use strict';
 const {works,photos}=JSON.parse(document.getElementById('mt-data').textContent);
 const left=document.getElementById('compare-left'),right=document.getElementById('compare-right');
 right.value='tokyo';left.value='princeton';
 const grid=document.getElementById('compare-pictures');
 function render(){
  grid.replaceChildren();
  [left.value,right.value].forEach(id=>{
   const w=works.find(x=>x.id===id),p=photos[w.main];
   const figure=document.createElement('figure');figure.className='mt-photo';
   const link=document.createElement('a');link.href=p.original_url;link.className='mt-compare-photo';link.setAttribute('aria-label','放大：'+w.museum+'摇钱树');
   const box=document.createElement('span');box.className='image-box';box.style.setProperty('--ratio',p.width/p.height);box.style.setProperty('--native-width',p.width+'px');
   const img=document.createElement('img');img.src=p.variants[1].url;img.srcset=p.variants.map(v=>v.url+' '+v.width+'w').join(', ');img.sizes='(max-width:650px) 42vw, 400px';img.width=p.width;img.height=p.height;img.alt=w.museum+'摇钱树全景';img.loading='lazy';
   box.append(img);link.append(box);figure.append(link);
   const caption=document.createElement('figcaption'),a=document.createElement('a');a.href='#'+id;a.textContent=w.museum+' · '+w.accession+' →';caption.append(a,document.createElement('br'),document.createTextNode(w.date+'｜Merton摄'));figure.append(caption);grid.append(figure);
   // Reuse the established viewer and its close/zoom/focus behavior.
   link.addEventListener('click',event=>{if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;event.preventDefault();document.querySelector('#photo-'+w.main+' .photo-open').click();document.getElementById('painting-lightbox').addEventListener('close',()=>link.focus(),{once:true});});
  });
 }
 left.addEventListener('change',render);right.addEventListener('change',render);document.querySelector('.mt-compare-controls').hidden=false;render();
 function reveal(){const id=decodeURIComponent(location.hash.slice(1));const el=document.getElementById(id);if(!el)return;let details=el.closest('details');if(details)details.open=true;if(id.startsWith('label-'))el.scrollIntoView({block:'start'});}
 addEventListener('hashchange',reveal);reveal();
})();
