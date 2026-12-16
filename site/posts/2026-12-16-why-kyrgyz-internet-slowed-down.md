---
title: "Why did the internet slow down in Kyrgyzstan?"
date: 2026-12-16
summary: The country's international links fill up every evening, and almost all of them now sit behind one state company. Routing data, latency probes and 2,772 speed tests show how it happened.
tags: [kyrgyzstan, networking]
image: /assets/img/kyrgyz-internet-hero.png
image_alt: 'Many thin lines from a cluster of network nodes on the left squeeze into one narrow pipe in the middle and fan out to a globe on the right. Two other pipes, above and below, are grey and cut off.'
---

> **TLDR:** Kyrgyzstan's internet is slow because its international links run out of capacity in the evening. The median evening download is 9.0 Mbps, against 16.6 Mbps the rest of the day. The state monopoly turned this into a national problem: 95% of the address space of seven major operators is now reached through one company, Elcat, up from 12% in July 2025. The routing change of Nov 30, which many took for the cause, affected only Elcat's own addresses. Elcat should publish the load on its international links and buy more capacity.

At the end of November people in Kyrgyzstan started complaining that the internet had become slow. [Time.kg reported on Nov 29](https://time.kg/todaynews/obschestvo/380132-kyrgyzstancy-zhalujutsja-na-rezkoe-snizhenie-skorosti-interneta.html) that the complaints covered several providers. Local sites loaded normally, while tests against foreign servers sometimes dropped to 0.3 to 0.4 Mbps.

Ten days earlier, on Nov 19, the Cabinet [gave the state company Elcat](https://economist.kg/vlast/2026/11/20/elkat-stal-edinstvennym-operatorom-mezhdunarodnogo-internet-trafika-v-kyrgyzstane/) an exclusive, indefinite right to supply and carry international internet traffic. Elcat says [it checked its network and its external channels and found no faults](https://24.kg/article/zhaloby-na-skorost-interneta-v-elkat-rasskazali-kak-peredaetsya-trafik).

*This is my personal analysis of public data, not my employer's position.*

I checked three public sources:

- [RIPEstat](https://stat.ripe.net/), which records how networks around the world reach Kyrgyz networks.
- [RIPE Atlas](https://atlas.ripe.net/), small probes inside Kyrgyz networks that ping servers abroad every few minutes.
- [M-Lab](https://www.measurementlab.net/), which publishes every run of the speed test built into Google Search. I used 2,772 download tests from 1,469 addresses in Kyrgyzstan, Nov 2 to Dec 14. Most ran against servers in Srinagar and Lahore, so they measure the international path.

## International links fill up in the evening

The median download is 9.0 Mbps between 19:00 and 01:00 Bishkek time and 16.6 Mbps during the rest of the day. The gap shows up on both of the servers that handled most tests.

<figure class="kgnet" id="kg-speed"></figure>

Off-peak speeds held up through the whole period. Evening speeds fell from 9.9 Mbps to 7.1 and then 5.5 Mbps, and recovered to 11.8 Mbps after Dec 7. The share of evening tests below 2 Mbps rose from 20% to 31% and went back to 21%.

A connection that is fine in the morning and slow at 21:00 has a full link somewhere on the way. Local sites stay fast, so that link is on the international side.

The probes caught it weeks before the complaints. From Nov 2 to Nov 18 the ping from Elcat's own network to one of the internet's root DNS servers rose almost every evening, on about half of them from 90 ms to around 150 ms or more. Probes in AKNET, Megaline and Skynet, which all sit behind Elcat, saw the same.

## Almost everyone now goes through one gateway

The monopoly is older than the November resolution. A presidential decree had already made Elcat the only international operator [from Aug 15, 2025 to Aug 14, 2026](https://24.kg/article/dastan-bekeshev-prizval-grazhdan-ne-nadeyatsya-na-vozvrashenie-bystrogo-interneta). The address ranges that operators announce to the world show what it did:

<figure class="kgnet" id="kg-sankey"></figure>

In July 2025 operators reached 81% of this address space over their own foreign links. Today that figure is zero. Elcat went from 12% to 95%, and the remaining 5% goes through IPNET, a small Bishkek wholesaler that serves O! and Saima.

AKNET and Megaline gave up their own links in the autumn of 2025 and Kyrgyztelecom in July 2026. Beeline was the last. On Nov 30 only 6% of its address space was reached through Elcat, and by Dec 4 all of it was. That same day Elcat [told reporters](https://24.kg/article/zhaloby-na-skorost-interneta-v-elkat-rasskazali-kak-peredaetsya-trafik) that Beeline still received all its foreign traffic over its own channels. In the same interview Elcat's technical director said traffic in its network had tripled since September 2025.

An operator that buys from several carriers can move traffic when one link fills up. Kyrgyz operators have lost that option. They all depend on how much capacity Elcat buys, and when it falls short, the whole country slows down at once.

## The Nov 30 switch is not the cause

Between 10:00 and 12:00 UTC on Nov 30 Elcat's own address ranges stopped being reachable through Uzbektelecom, which had carried 78% of the routes to them. Nearly everything moved to TNS-Plus, a Kazakh carrier.

<figure class="kgnet" id="kg-routes"></figure>

Two facts clear it. Complaints were in the news on Nov 29, a day before the switch. The switch also touched only Elcat's own ranges: routes to the operators behind it stayed the same that day. Kyrgyztelecom was still reached mostly through Uzbektelecom, at 80%, and Megaline through TNS-Plus, at 95%.

Elcat still owes the public an explanation. On Dec 4 it said [nothing had changed in its infrastructure](https://24.kg/article/zhaloby-na-skorost-interneta-v-elkat-rasskazali-kak-peredaetsya-trafik), four days after the routes to its own ranges moved to another carrier.

## The suspects, ranked

| Suspect | Verdict | Why |
|---|---|---|
| International links that fill up in the evening | Main cause | Evenings run at about half the daytime speed while local sites load normally |
| Moving everyone to one gateway | Made it national | Operators lost their own foreign links while Elcat's traffic tripled |
| IPNET's links | Separate problem for O! and Saima | The probe at the KG-IX exchange, which mostly uses IPNET, saw evening ping spikes on Nov 25 and 27 and Dec 9 to 12, and IPNET lost two foreign suppliers on Dec 9 and 10 |
| The operators' own networks | Not the cause | A local fault would slow down local sites too |
| The Nov 30 switch | Not the cause | It came after the first complaints and touched only Elcat's own ranges |
| Deliberate throttling | No sign of it | Speeds recover every night, which is how congestion behaves |

Member of parliament Dastan Bekeshev [said](https://24.kg/article/dastan-bekeshev-prizval-grazhdan-ne-nadeyatsya-na-vozvrashenie-bystrogo-interneta) the state can now slow down and control the internet when it needs to. The monopoly does give it that power, but ordinary congestion explains the past weeks.

Elcat points to [Ookla's ranking](https://economist.kg/technology/2026/12/01/elkat-snizhenie-skorosti-interneta/), where fixed broadband rose from 83.9 to 89.68 Mbps in a year. Those figures end in October, before the complaints. Ookla also picks a nearby server by default, and a test against a server in Bishkek says nothing about the international links.

## What Elcat should do

Publish hourly load graphs for every international link since Nov 15. A full link shows up as a flat line at its limit every evening, and the graphs would show exactly which ones need upgrading. The regulator has been [told to monitor](https://economist.kg/vlast/2026/11/20/elkat-stal-edinstvennym-operatorom-mezhdunarodnogo-internet-trafika-v-kyrgyzstane/) how the resolution is carried out, so it should demand them.

Then buy more capacity and spread it over more carriers. The Cabinet's resolution [already recommends](https://economist.kg/vlast/2026/11/20/elkat-stal-edinstvennym-operatorom-mezhdunarodnogo-internet-trafika-v-kyrgyzstane/) that Elcat spend its income first on things like international capacity and alternative routes. A company with an exclusive right to the country's internet owes it enough bandwidth for the evening.

If you are in Kyrgyzstan, run the [M-Lab test](https://speed.measurementlab.net/) at noon and again at 21:00. The results are public.

<style>
.kgnet{--c0:#257de0;--c1:#d9622b;--c2:#00a383;--off:#7a818c;position:relative;margin:1.75rem 0;padding:1rem 1rem .8rem;background:var(--surface);border:1px solid var(--line);border-radius:10px;font-family:var(--sans)}
.kgnet h4{margin:0 0 .4rem;font-size:1rem;line-height:1.35;color:var(--text)}
.kgnet .lg{display:flex;flex-wrap:wrap;gap:.3rem 1rem;font-size:.85rem;color:var(--muted);margin-bottom:.4rem}
.kgnet .lg i{display:inline-block;width:.7rem;height:.7rem;border-radius:50%;margin-right:.35rem;background:var(--k)}
.kgnet svg{display:block;width:100%;overflow:visible}
.kgnet svg text{font:12px var(--sans);fill:var(--muted)}
.kgnet svg text.v{fill:var(--text);font-weight:600}
.kgnet figcaption,.kgnet details{font-size:.82rem;line-height:1.45;color:var(--muted);margin-top:.5rem}
.kgnet details>div{max-height:18rem;overflow:auto}
.kgnet summary{cursor:pointer}
.kgnet .sub{font-size:.85rem;font-weight:600;color:var(--text);margin:.7rem 0 .3rem}
.kgnet svg .hl{paint-order:stroke;stroke:var(--surface);stroke-width:3.5px;stroke-linejoin:round;fill:var(--text)}
.kgnet svg .f{opacity:.38}.kgnet svg .f:hover{opacity:.7}
.kgnet .tip{position:absolute;pointer-events:none;display:none;background:var(--bg);color:var(--text);border:1px solid var(--line);border-radius:6px;padding:.35rem .55rem;font-size:.82rem;line-height:1.4;white-space:nowrap;z-index:2}
</style>

<script>
(function(){
const T={"dec": ".", "win": ["Nov 2–22", "Nov 23–30", "Nov 30 – Dec 7", "Dec 7–14"], "t1": "Median download speed by period, Mbps", "ev": "Evening (19:00–01:00)", "off": "Rest of the day", "n1": "M-Lab tests from Kyrgyzstan, one value per address. Bars show the 95% uncertainty range.", "t2": "Share of visible routes to Elcat’s own IPv4 ranges by carrier, %", "s": ["Uzbektelecom", "TNS-Plus", "RETN"], "n2": "RIPEstat, IPv4 routes seen by RIPE monitors. Smaller carriers are left out, so the lines don’t add up to 100%.", "m": ["Nov", "Dec"], "fmt": "{m} {d}", "e": ["Resolution", "Switch"], "tb": "Show the numbers", "per": "Period", "tests": "addresses", "date": "Date (UTC)", "rng": "range", "t3": "How seven operators’ address ranges reach the world", "n3": "Width is the IPv4 address space each operator announces, following the routes RIPE monitors see. Both diagrams cover the same 205,568 addresses.", "w": ["Before: July 1, 2025", "After: Dec 14, 2026"], "o": ["Kyrgyztelecom", "Megaline", "Saima", "AKNET", "MEGA", "Beeline", "O!"], "g": ["Elcat", "IPNET", "Own links"], "c": ["TNS-Plus", "Uzbektelecom", "RETN", "Transtelecom", "Other"], "fr": "From", "to": "To", "sh": "Share of addresses, %"},B=[["2026-11-01T08:00",84.7,10.7,0.4],["2026-11-02T08:00",84.8,10.7,0.4],["2026-11-03T08:00",85.0,10.4,0.4],["2026-11-04T08:00",76.5,19.0,0.4],["2026-11-05T08:00",77.2,18.2,0.4],["2026-11-06T08:00",76.8,18.7,0.4],["2026-11-07T08:00",76.9,18.9,0.0],["2026-11-08T08:00",77.0,18.5,0.4],["2026-11-09T08:00",77.0,18.4,0.4],["2026-11-10T08:00",77.4,18.0,0.4],["2026-11-11T08:00",77.0,18.4,0.4],["2026-11-12T08:00",78.7,16.7,0.4],["2026-11-13T08:00",78.1,17.3,0.4],["2026-11-14T08:00",78.1,17.3,0.4],["2026-11-15T08:00",77.6,17.8,0.4],["2026-11-16T08:00",78.6,16.8,0.4],["2026-11-17T08:00",77.2,18.1,0.4],["2026-11-18T08:00",77.1,18.3,0.3],["2026-11-19T08:00",76.2,19.3,0.3],["2026-11-20T08:00",76.8,18.6,0.3],["2026-11-21T08:00",76.9,18.5,0.3],["2026-11-22T08:00",77.9,17.5,0.3],["2026-11-23T08:00",75.6,19.9,0.3],["2026-11-24T08:00",76.1,19.4,0.5],["2026-11-25T08:00",75.9,19.4,0.5],["2026-11-26T08:00",77.7,17.8,0.3],["2026-11-27T08:00",75.6,18.7,1.6],["2026-11-28T08:00",77.3,18.1,0.3],["2026-11-29T08:00",77.3,18.1,0.3],["2026-11-30T08:00",77.8,17.9,0.0],["2026-11-30T10:00",77.5,18.2,0.0],["2026-11-30T12:00",2.1,93.2,0.0],["2026-12-01T08:00",0.3,94.7,0.0],["2026-12-02T08:00",0.0,95.0,0.0],["2026-12-03T08:00",0.3,92.4,2.6],["2026-12-04T08:00",0.3,92.4,2.6],["2026-12-05T08:00",0.3,92.4,2.6],["2026-12-06T08:00",0.3,92.7,2.6],["2026-12-07T08:00",0.3,92.4,2.6],["2026-12-07T16:00",0.3,62.9,32.5],["2026-12-08T08:00",0.3,40.7,49.2],["2026-12-08T16:00",3.4,47.9,43.6],["2026-12-09T08:00",3.4,47.6,39.5],["2026-12-09T16:00",3.1,62.0,30.6],["2026-12-10T08:00",3.1,62.0,30.6],["2026-12-11T00:00",3.0,61.7,31.0],["2026-12-11T08:00",55.0,19.8,21.5],["2026-12-11T16:00",61.4,14.3,20.7],["2026-12-12T08:00",59.5,15.3,21.4],["2026-12-13T08:00",59.6,15.5,21.2],["2026-12-14T08:00",59.4,15.6,21.2],["2026-12-15T08:00",60.5,15.0,20.7]],K=[[[[0,0,10.04],[0,2,30.31],[1,2,36.36],[2,0,1.59],[2,1,5.63],[3,2,6.48],[4,2,5.48],[5,2,2.24],[6,0,0.87],[6,1,1.0]],[[0,0,5.92],[0,3,4.28],[0,4,2.27],[1,2,0.66],[1,3,2.06],[1,4,3.91],[2,0,68.55],[2,2,12.33]]],[[[0,0,40.35],[1,0,36.36],[2,0,2.64],[2,1,4.58],[3,0,6.48],[4,0,5.48],[5,0,2.24],[6,0,1.26],[6,1,0.61]],[[0,0,56.32],[0,1,32.76],[0,2,0.7],[0,4,5.03],[1,2,2.1],[1,3,3.07]]]],S=[[0,1,9.9,8.2,11.9,318],[0,0,14.3,12.0,16.7,400],[0,1,7.1,3.9,9.3,144],[0,0,19.5,13.2,23.4,186],[0,1,5.5,4.0,9.1,110],[0,0,20.8,17.2,25.6,161],[0,1,11.8,9.2,16.7,113],[0,0,17.9,13.4,21.4,182]];
const $=i=>document.getElementById(i),N=v=>v.toFixed(1).replace('.',T.dec),day=d=>T.fmt.replace('{m}',T.m[d.getUTCMonth()-10]).replace('{d}',d.getUTCDate());
const key=a=>'<div class="lg">'+a.map(x=>`<span><i style="--k:${x[1]}"></i>${x[0]}</span>`).join('')+'</div>';
const shell=(el,title,lg,note,tbl)=>{el.innerHTML=`<h4>${title}</h4>${key(lg)}<div class="plot"></div><div class="tip"></div><figcaption>${note}</figcaption><details><summary>${T.tb}</summary><div>${tbl}</div></details>`};
const table=(h,r)=>`<table><thead><tr>${h.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${r.map(q=>`<tr>${q.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
const tip=(el,x,y,h)=>{const t=el.querySelector('.tip');if(!h){t.style.display='none';return}t.innerHTML=h;t.style.display='block';const b=el.getBoundingClientRect();t.style.left=Math.max(4,Math.min(x-b.left+12,b.width-t.offsetWidth-4))+'px';t.style.top=(y-b.top+14)+'px'};
const C=['var(--c0)','var(--c1)','var(--c2)'];
const a=$('kg-speed'),r=$('kg-routes');
const cell=q=>`${N(q[2])} (${N(q[3])}–${N(q[4])}), ${q[5]} ${T.tests}`;
shell(a,T.t1,[[T.ev,C[0]],[T.off,'var(--off)']],T.n1,table([T.per,T.ev,T.off],T.win.map((w,i)=>[w,cell(S[2*i]),cell(S[2*i+1])])));
shell(r,T.t2,T.s.map((s,i)=>[s,C[i]]),T.n2,table([T.date,...T.s],B.map(q=>[day(new Date(q[0]+'Z'))+' '+q[0].slice(11),N(q[1]),N(q[2]),N(q[3])])));
const z=$('kg-sankey');
shell(z,T.t3,T.g.map((g,i)=>[g,C[[0,2,1][i]]]),T.n3,[0,1].map(d=>`<div class="sub">${T.w[d]}</div>`+table([T.fr,T.to,T.sh],[...K[d][0].map(q=>[T.o[q[0]],T.g[q[1]],N(q[2])]),...K[d][1].map(q=>[T.g[q[0]],T.c[q[1]],N(q[2])])])).join(''));
function sankey(){
 const p=z.querySelector('.plot'),w=p.clientWidth,H=215,G=17,nw=9,X=[0,(w-nw)/2,w-nw],col=[0,2,1].map(i=>C[i]),up=c=>c==1&&w<480;
 p.innerHTML=[0,1].map(d=>{const [a,b]=K[d],cols=[T.o,T.g,T.c].map((n,c)=>{const L=n.map((t,i)=>({t,i,v:(c==2?b.filter(q=>q[1]==i):a.filter(q=>q[c?1:0]==i)).reduce((s,q)=>s+q[2],0),a:0,b:0})).filter(q=>q.v>.04);return L});
  const h=H+G*7,sc=H/100;cols.forEach(L=>{let y=(h-H-G*(L.length-1))/2+3;L.forEach(q=>{q.y=y;y+=q.v*sc+G})});
  const at=(c,i)=>cols[c].find(q=>q.i==i);let s='';
  [[a,0],[b,1]].forEach(([E,c])=>E.forEach(q=>{const A=at(c,q[0]),B2=at(c+1,q[1]),t=q[2]*sc,y0=A.y+A.b+t/2,y1=B2.y+B2.a+t/2,x0=X[c]+nw,x1=X[c+1],m=(x0+x1)/2;A.b+=t;B2.a+=t;s+=`<path class="f" fill="none" stroke="${col[c?q[0]:q[1]]}" stroke-width="${Math.max(1,t)}" d="M${x0} ${y0}C${m} ${y0} ${m} ${y1} ${x1} ${y1}" data-t="${A.t} → ${B2.t}: <b>${N(q[2])}%</b>"/>`}));
  cols.forEach((L,c)=>L.forEach(q=>{const H2=Math.max(1.5,q.v*sc),y=q.y+H2/2+4;s+=`<rect x="${X[c]}" y="${q.y}" width="${nw}" height="${H2}" rx="2" fill="${c==1?col[q.i]:'var(--off)'}"/><text class="hl" x="${up(c)?X[c]+nw/2:c==2?X[c]-5:X[c]+nw+5}" y="${up(c)?q.y-4:y}" text-anchor="${up(c)?'middle':c==2?'end':'start'}">${q.t}${c?' '+Math.round(q.v)+'%':''}</text>`}));
  return `<div class="sub">${T.w[d]}</div><svg height="${h+6}" viewBox="0 0 ${w} ${h+6}" role="img" aria-label="${T.t3}. ${T.w[d]}">${s}</svg>`}).join('');
 p.querySelectorAll('.f').forEach(f=>{f.onpointermove=e=>tip(z,e.clientX,e.clientY,f.dataset.t);f.onpointerleave=()=>tip(z)});
}
function speed(){
 const p=a.querySelector('.plot'),w=p.clientWidth,H=44,L=w<480?96:120,R=12,top=4,h=top+H*4+24,x=v=>L+v/30*(w-L-R);let s='';
 [0,10,20,30].forEach(v=>s+=`<line x1="${x(v)}" x2="${x(v)}" y1="${top}" y2="${top+H*4}" stroke="var(--line)"/><text x="${x(v)}" y="${h-6}" text-anchor="middle">${v}</text>`);
 T.win.forEach((n,i)=>{s+=`<text x="0" y="${top+H*i+26}">${n}</text>`;[0,1].forEach(k=>{const q=S[2*i+k],y=top+H*i+(k?31:13),c=k?'var(--off)':C[0];
  s+=`<g data-i="${2*i+k}"><rect x="${x(q[3])-6}" y="${y-9}" width="${x(q[4])-x(q[3])+12}" height="18" fill="transparent"/><line x1="${x(q[3])}" x2="${x(q[4])}" y1="${y}" y2="${y}" stroke="${c}" stroke-width="2" stroke-linecap="round" opacity=".55"/><circle cx="${x(q[2])}" cy="${y}" r="5.5" fill="${c}" stroke="var(--surface)" stroke-width="2"/><text class="v" x="${x(q[4])+7}" y="${y+4}">${N(q[2])}</text></g>`})});
 p.innerHTML=`<svg height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${T.t1}">${s}</svg>`;
 p.querySelectorAll('g').forEach(g=>{const q=S[g.dataset.i],f=e=>tip(a,e.clientX,e.clientY,`${T.win[g.dataset.i>>1]}, ${q[1]?T.ev:T.off}<br><b>${N(q[2])}</b> (${T.rng} ${N(q[3])}–${N(q[4])})`);g.onpointermove=f;g.onpointerleave=()=>tip(a)});
}
function routes(){
 const p=r.querySelector('.plot'),w=p.clientWidth,h=270,L=30,R=8,top=24,bot=h-24,t=B.map(q=>+new Date(q[0]+'Z')),x=v=>L+(v-t[0])/(t[t.length-1]-t[0])*(w-L-R),y=v=>bot-v/100*(bot-top);let s='';
 [0,25,50,75,100].forEach(v=>s+=`<line x1="${L}" x2="${w-R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${L-6}" y="${y(v)+4}" text-anchor="end">${v}</text>`);
 (w<480?['2026-11-01','2026-11-15','2026-12-01','2026-12-14']:['2026-11-01','2026-11-08','2026-11-15','2026-11-22','2026-12-01','2026-12-07','2026-12-14']).forEach((d,i,A)=>{const v=Math.max(t[0],+new Date(d+'T08:00Z'));s+=`<text x="${x(v)}" y="${h-6}" text-anchor="${i?i==A.length-1?'end':'middle':'start'}">${day(new Date(d+'T08:00Z'))}</text>`});
 [['2026-11-19T08:00',T.e[0]],['2026-11-30T11:00',T.e[1]]].forEach((m,i)=>{const X=x(+new Date(m[0]+'Z'));s+=`<line x1="${X}" x2="${X}" y1="${top-6}" y2="${bot}" stroke="var(--muted)" stroke-width="1.5" stroke-dasharray="6 4"/><text x="${X}" y="12" text-anchor="${i?'start':'end'}" dx="${i?-4:4}">${m[1]}</text>`});
 [0,1,2].forEach(k=>s+=`<path fill="none" stroke="${C[k]}" stroke-width="2" stroke-linejoin="round" d="M${B.map((q,i)=>x(t[i]).toFixed(1)+' '+y(q[k+1]).toFixed(1)).join('L')}"/>`);
 p.innerHTML=`<svg height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${T.t2}">${s}<line class="x" y1="${top}" y2="${bot}" stroke="var(--muted)" visibility="hidden"/></svg>`;
 const v=p.firstChild,l=v.querySelector('.x');v.onpointermove=e=>{const X=e.clientX-v.getBoundingClientRect().left;let i=0;t.forEach((q,j)=>{if(Math.abs(x(q)-X)<Math.abs(x(t[i])-X))i=j});l.setAttribute('x1',x(t[i]));l.setAttribute('x2',x(t[i]));l.setAttribute('visibility','visible');tip(r,e.clientX,e.clientY,`${day(new Date(t[i]))}, ${B[i][0].slice(11)} UTC<br>`+T.s.map((n,k)=>`${n}: <b>${N(B[i][k+1])}%</b>`).join('<br>'))};
 v.onpointerleave=()=>{l.setAttribute('visibility','hidden');tip(r)};
}
let last=0;const go=()=>{const w=a.clientWidth;if(w&&w!==last){last=w;sankey();speed();routes()}};go();addEventListener('resize',go);
})();
</script>
